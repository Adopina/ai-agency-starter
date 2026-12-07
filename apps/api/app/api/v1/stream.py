import json
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.agents.checkpointer import get_checkpointer
from app.agents.custom_graph import get_graph_executor
from app.core.security import AuthenticatedUser, get_current_user

router = APIRouter()


class RunRequest(BaseModel):
    thread_id: UUID
    message: str = Field(min_length=1, max_length=20_000)


class ResumeRequest(BaseModel):
    thread_id: UUID
    action: Literal["approve", "reject"]
    overrides: dict | None = None


def _scoped_thread_id(user: AuthenticatedUser, client_thread_id: UUID | str) -> str:
    """Namespace a client-generated thread ID to its verified owner and organization."""
    return f"{user.org_id}:{user.user_id}:{client_thread_id}"


def _graph_config(user: AuthenticatedUser, thread_id: str) -> dict:
    return {
        "configurable": {
            "thread_id": thread_id,
            "org_id": user.org_id,
            "user_id": user.user_id,
        },
        "metadata": {"org_id": user.org_id, "user_id": user.user_id},
    }


def _sse(event_name: str, payload: dict) -> str:
    return f"event: {event_name}\ndata: {json.dumps(payload, default=str)}\n\n"


@router.post("/stream")
async def run_agent_stream(
    req: RunRequest,
    user: AuthenticatedUser = Depends(get_current_user),
):
    """Start a workflow in the authenticated user's private checkpoint namespace."""
    thread_id = _scoped_thread_id(user, req.thread_id)
    config = _graph_config(user, thread_id)
    graph = get_graph_executor()
    inputs = {"messages": [{"role": "user", "content": req.message}]}

    async def sse_event_generator():
        try:
            async for event in graph.astream_events(inputs, config, version="v2"):
                if event.get("event") == "on_chat_model_stream":
                    chunk = event.get("data", {}).get("chunk")
                    if chunk is not None and chunk.content:
                        yield _sse("delta", {"content": chunk.content})

            state = await graph.aget_state(config)
            if state.next:
                yield _sse(
                    "interrupt",
                    {
                        "thread_id": str(req.thread_id),
                        "awaits": list(state.next),
                        "draft": state.values.get("draft"),
                    },
                )
            yield _sse("done", {"thread_id": str(req.thread_id)})
        except Exception:
            yield _sse("error", {"error": "The workflow could not be completed."})

    return StreamingResponse(
        sse_event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.post("/resume")
async def resume_agent_flow(
    req: ResumeRequest,
    user: AuthenticatedUser = Depends(get_current_user),
):
    """Resume only a workflow owned by the authenticated user in this organization."""
    thread_id = _scoped_thread_id(user, req.thread_id)
    config = _graph_config(user, thread_id)
    graph = get_graph_executor()

    state = await graph.aget_state(config)
    if not state.values or not state.next:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No pending workflow approval was found.",
        )
    if "approval_gate" not in state.next:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The workflow is not waiting at an approval gate.",
        )

    update = {"decision": "approved"} if req.action == "approve" else {"decision": "rejected"}
    if req.action == "approve":
        update["overrides"] = req.overrides or {}

    await graph.aupdate_state(config, update, as_node="approval_gate")

    async def resume_generator():
        try:
            async for event in graph.astream_events(None, config, version="v2"):
                if event.get("event") == "on_chat_model_stream":
                    chunk = event.get("data", {}).get("chunk")
                    if chunk is not None and chunk.content:
                        yield _sse("delta", {"content": chunk.content})
            final_state = await graph.aget_state(config)
            if final_state.next:
                yield _sse(
                    "interrupt",
                    {
                        "thread_id": str(req.thread_id),
                        "awaits": list(final_state.next),
                        "draft": final_state.values.get("draft") or {},
                    },
                )
            else:
                yield _sse("done", {"thread_id": str(req.thread_id)})
        except Exception:
            yield _sse("error", {"error": "The workflow could not be resumed."})

    return StreamingResponse(
        resume_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.get("/approvals")
async def list_pending_approvals(
    user: AuthenticatedUser = Depends(get_current_user),
):
    """List pending approvals belonging only to the authenticated user."""
    graph = get_graph_executor()
    checkpointer = get_checkpointer()
    prefix = f"{user.org_id}:{user.user_id}:"
    seen_threads: set[str] = set()
    pending: list[dict] = []

    async for checkpoint_tuple in checkpointer.alist(None):
        cfg = checkpoint_tuple.config.get("configurable", {})
        scoped_id = cfg.get("thread_id")
        if not isinstance(scoped_id, str) or not scoped_id.startswith(prefix):
            continue
        if cfg.get("checkpoint_ns", "") != "" or scoped_id in seen_threads:
            continue

        client_thread_id = scoped_id[len(prefix):]
        try:
            client_thread_id = str(UUID(client_thread_id))
        except ValueError:
            continue

        seen_threads.add(scoped_id)
        state = await graph.aget_state(_graph_config(user, scoped_id))
        if state.next and "approval_gate" in state.next:
            pending.append(
                {
                    "thread_id": client_thread_id,
                    "awaits": list(state.next),
                    "draft": state.values.get("draft") or {},
                }
            )

    return {"approvals": pending}
