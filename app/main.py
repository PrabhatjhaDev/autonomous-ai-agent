from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .models import TaskRequest, TaskResponse
from .agent.orchestrator import AgentOrchestrator

app = FastAPI(title=settings.app_name, version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

orchestrator = AgentOrchestrator(memory_path=settings.memory_path)


@app.get("/health")
def health():
    return {"status": "ok", "app": settings.app_name}


@app.post("/tasks/run", response_model=TaskResponse)
def run_task(req: TaskRequest):
    try:
        return orchestrator.run(goal=req.goal, max_steps=req.max_steps or settings.max_steps_default)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent execution failed: {e}")


@app.get("/memory")
def get_memory():
    return orchestrator.memory.snapshot()


@app.post("/memory/clear")
def clear_memory():
    orchestrator.memory.clear()
    return {"status": "cleared"}
