from functools import lru_cache

from langchain_core.messages import AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from app.agents.checkpointer import get_checkpointer
from app.agents.state import AgentState
from app.core.config import settings


def _has_configured_gemini_key() -> bool:
    key = settings.GEMINI_API_KEY.strip()
    return bool(key) and key != "your-gemini-api-key"


async def plan_node(state: AgentState) -> AgentState:
    """Generate an initial plan or draft before human-in-the-loop review."""
    messages = state.get("messages", [])
    if _has_configured_gemini_key():
        llm = ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL,
            google_api_key=settings.GEMINI_API_KEY,
        )
        response = await llm.ainvoke(messages)
        draft_summary = response.content if isinstance(response.content, str) else str(response.content)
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
