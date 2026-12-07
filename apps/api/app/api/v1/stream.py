import json
import asyncio
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from app.core.security import get_current_organization
from app.agents.checkpointer import get_checkpointer
from app.agents.custom_graph import get_graph_executor

router = APIRouter()

class RunRequest(BaseModel):
    thread_id: str
    message: str

class ResumeRequest(BaseModel):
    thread_id: str
    action: str  # "approve" or "reject"
    overrides: dict | None = None

@router.post("/stream")
async def run_agent_stream(
    req: RunRequest,
    current_org: str = Depends(get_current_organization)
):
    """
    Executes a multi-agent process, streaming logs and 
    pausing at Human-In-The-Loop checkpoints.
    """
    async def sse_event_generator():
        # Setup run graph with checkpointer
        graph = get_graph_executor()
        config = {
            "configurable": {
                "thread_id": req.thread_id,
                "org_id": current_org
            }
        }
        
        # Initial call payload
        inputs = {"messages": [{"role": "user", "content": req.message}]}
        
        try:
            async for event in graph.astream_events(inputs, config, version="v2"):
                # Stream normal outputs & thoughts
                if event["event"] == "on_chat_model_stream":
                    chunk = event["data"]["chunk"]
                    if chunk.content:
                        yield f"event: delta\ndata: {json.dumps({'content': chunk.content})}\n\n"

            # Check for active manual intercepts once the stream pauses or finishes
            state = await graph.aget_state(config)
            if state.next:
                payload = {
                    "thread_id": req.thread_id,
                    "awaits": list(state.next),
                    "draft": state.values.get("draft"),
                }
                yield f"event: interrupt\ndata: {json.dumps(payload)}\n\n"
                        
        except Exception as e:
            yield f"event: error\ndata: {json.dumps({'error': str(e)})}\n\n"

    return StreamingResponse(sse_event_generator(), media_type="text/event-stream")

@router.post("/resume")
async def resume_agent_flow(
    req: ResumeRequest,
    current_org: str = Depends(get_current_organization)
):
    """
    Continues execution of paused workflows once operator clicks approve/reject.
    """
    graph = get_graph_executor()
    config = {
        "configurable": {
            "thread_id": req.thread_id,
            "org_id": current_org
        }
    }
    
    # Check if thread is waiting on input
    state = await graph.aget_state(config)
    if not state.next:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Process is not currently waiting on confirmation."
        )

    # Process client response based on input parameters
    if req.action == "approve":
        # Resolve interrupt with confirm payload and resume
        resume_input = {"decision": "approved", "overrides": req.overrides}
        await graph.aupdate_state(config, resume_input, as_node=state.next[0])
    else:
        # Halt process or route backwards
        resume_input = {"decision": "rejected"}
        await graph.aupdate_state(config, resume_input, as_node=state.next[0])

    # Trigger restart to resume process from checkpoint
    async def resume_generator():
        try:
            async for event in graph.astream_events(None, config, version="v2"):
                if event["event"] == "on_chat_model_stream":
                    chunk = event["data"]["chunk"]
                    if chunk.content:
                        yield f"event: delta\ndata: {json.dumps({'content': chunk.content})}\n\n"
        except Exception as e:
            yield f"event: error\ndata: {json.dumps({'error': str(e)})}\n\n"

    return StreamingResponse(resume_generator(), media_type="text/event-stream")


@router.get("/approvals")
async def list_pending_approvals(
    current_org: str = Depends(get_current_organization),
):
    """List paused LangGraph threads awaiting human approval in this organization."""
    graph = get_graph_executor()
    checkpointer = get_checkpointer()
    seen_threads: set[str] = set()
    pending: list[dict] = []

    async for checkpoint_tuple in checkpointer.alist(None):
        cfg = checkpoint_tuple.config.get("configurable", {})
        thread_id = cfg.get("thread_id")
        checkpoint_ns = cfg.get("checkpoint_ns", "")
        metadata = checkpoint_tuple.metadata or {}

        if not thread_id or checkpoint_ns != "" or thread_id in seen_threads:
            continue
        if metadata.get("org_id") != current_org:
            continue

        seen_threads.add(thread_id)
        state = await graph.aget_state(
            {"configurable": {"thread_id": thread_id, "org_id": current_org}}
        )
        if state.next:
            pending.append(
                {
                    "thread_id": thread_id,
                    "awaits": list(state.next),
                    "draft": state.values.get("draft") or {},
                }
            )

    return {"approvals": pending}