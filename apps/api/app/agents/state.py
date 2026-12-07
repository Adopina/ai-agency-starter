from typing import Annotated, Any
from typing_extensions import TypedDict

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict, total=False):
    """Type-safe state schema shared across LangGraph nodes."""

    messages: Annotated[list[AnyMessage], add_messages]
    draft: dict[str, Any]
    decision: str | None
    overrides: dict[str, Any] | None
