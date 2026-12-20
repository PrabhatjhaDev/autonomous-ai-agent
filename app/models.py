from __future__ import annotations

from pydantic import BaseModel, Field
from typing import Any, List, Optional


class TaskRequest(BaseModel):
    goal: str = Field(min_length=3)
    max_steps: int = Field(default=6, ge=1, le=12)


class StepResult(BaseModel):
    step: int
    action: str
    tool: Optional[str] = None
    input: Optional[dict[str, Any]] = None
    output: Optional[Any] = None
    status: str
    error: Optional[str] = None


class TaskResponse(BaseModel):
    goal: str
    status: str
    steps: List[StepResult]
    answer: str
