from functools import lru_cache
from typing import Any

from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableConfig
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from app.agents.checkpointer import get_checkpointer
from app.agents.state import AgentState
from app.core.config import settings
from app.tools import get_domain_tools


def _has_configured_gemini_key() -> bool:
    key = settings.GEMINI_API_KEY.strip()
    return bool(key) and key != "your-gemini-api-key"


def get_langfuse_callbacks(org_id: str, thread_id: str | None = None) -> list[Any]:
    """Return optional Langfuse callback handlers when installed and configured."""
    if not (settings.LANGFUSE_PUBLIC_KEY and settings.LANGFUSE_SECRET_KEY):
        return []
    try:
        from langfuse.callback import CallbackHandler  # type: ignore[import-not-found]
    except ImportError:
        return []

    return [
        CallbackHandler(
            public_key=settings.LANGFUSE_PUBLIC_KEY,
            secret_key=settings.LANGFUSE_SECRET_KEY,
            host=settings.LANGFUSE_HOST,
            session_id=thread_id,
            tags=[f"org:{org_id}"],
        )
    ]


async def plan_node(state: AgentState, config: RunnableConfig) -> AgentState:
    """Generate an initial plan or draft before human-in-the-loop review."""
    messages = state.get("messages", [])
    configurable = config.get("configurable", {})
    org_id = str(configurable.get("org_id", "default"))
    thread_id = configurable.get("thread_id")

    if _has_configured_gemini_key():
        llm = ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL,
            google_api_key=settings.GEMINI_API_KEY,
        )
        tools = get_domain_tools(org_id)
        model = llm.bind_tools(tools) if tools else llm
        callbacks = get_langfuse_callbacks(org_id, thread_id=thread_id)
        invoke_config: RunnableConfig = {"callbacks": callbacks} if callbacks else {}
        response = await model.ainvoke(messages, config=invoke_config)
        draft_summary = (
            response.content if isinstance(response.content, str) else str(response.content)
        )
        return {
            "messages": [response],
            "draft": {"proposed_plan": draft_summary, "status": "pending_human_review"},
        }

    last_user_msg = messages[-1].content if messages else ""
    fallback = AIMessage(content=f"Drafted workflow plan for: {last_user_msg}")
    return {
        "messages": [fallback],
        "draft": {"proposed_plan": fallback.content, "status": "pending_human_review"},
    }


async def approval_gate(state: AgentState) -> AgentState:
    """Checkpoint node paused before execution for human approval."""
    return state


async def execute_node(state: AgentState) -> AgentState:
    """Finalize execution after human approval or handle rejection."""
    decision = state.get("decision")
    if decision == "rejected":
        return {"messages": [AIMessage(content="Workflow action was rejected by operator.")]}

    overrides = state.get("overrides") or {}
    return {
        "messages": [
            AIMessage(content=f"Approved workflow executed successfully. Overrides: {overrides}")
        ]
    }


@lru_cache
def get_graph_executor() -> CompiledStateGraph:
    """Build and cache the compiled stateful LangGraph workflow."""
    builder = StateGraph(AgentState)
    builder.add_node("plan", plan_node)
    builder.add_node("approval_gate", approval_gate)
    builder.add_node("execute", execute_node)

    builder.add_edge(START, "plan")
    builder.add_edge("plan", "approval_gate")
    builder.add_edge("approval_gate", "execute")
    builder.add_edge("execute", END)

    return builder.compile(
        checkpointer=get_checkpointer(),
        interrupt_before=["approval_gate"],
    )
