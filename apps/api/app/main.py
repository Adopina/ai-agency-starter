from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.agents.checkpointer import close_checkpointer_pool, open_checkpointer_pool
from app.api.v1.stream import router as stream_router
from app.core.config import settings


@asynccontextmanager
async def lifespan(_app: FastAPI):
    await open_checkpointer_pool()
    try:
        yield
    finally:
        await close_checkpointer_pool()


app = FastAPI(title="AI Agency Starter API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(stream_router, prefix="/api/v1")

@app.get("/health")
async def health_check():
    return {"status": "ok"}