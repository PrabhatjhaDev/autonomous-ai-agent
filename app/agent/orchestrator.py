from __future__ import annotations

from pathlib import Path
from typing import Any

from ..models import StepResult, TaskResponse
from .memory import MemoryStore
from .planner import Planner
from .tools import ToolRegistry, ToolError


class AgentOrchestrator:
    def __init__(self, memory_path: str):
        self.memory = MemoryStore(memory_path)
        self.tools = ToolRegistry(self.memory, workspace=Path(".").resolve())
        self.planner = Planner()

    def run(self, goal: str, max_steps: int = 6) -> TaskResponse:
        plan = self.planner.plan(goal, max_steps=max_steps)
        steps: list[StepResult] = []
        observations: list[dict[str, Any]] = []
        status = "completed"

        for i, p in enumerate(plan, start=1):
            if p.tool is None:
                answer = self._synthesize(goal, observations)
                steps.append(StepResult(step=i, action=p.action, status="ok", output={"answer": answer}))
                result = TaskResponse(goal=goal, status=status, steps=steps, answer=answer)
                self.memory.add_run({"goal": goal, "status": status, "answer": answer, "steps": len(steps)})
                return result

            try:
                output = self.tools.run(p.tool, p.input or {})
                steps.append(StepResult(step=i, action=p.action, tool=p.tool, input=p.input, status="ok", output=output))
                observations.append({"action": p.action, "tool": p.tool, "output": output})
            except ToolError as e:
                steps.append(StepResult(step=i, action=p.action, tool=p.tool, input=p.input, status="error", error=str(e)))
                observations.append({"action": p.action, "tool": p.tool, "error": str(e)})
                status = "completed_with_errors"
            except Exception as e:  # defensive guard
                steps.append(StepResult(step=i, action=p.action, tool=p.tool, input=p.input, status="error", error=f"unexpected: {e}"))
                status = "completed_with_errors"

        answer = self._synthesize(goal, observations)
        result = TaskResponse(goal=goal, status=status, steps=steps, answer=answer)
        self.memory.add_run({"goal": goal, "status": status, "answer": answer, "steps": len(steps)})
        return result

    def _synthesize(self, goal: str, observations: list[dict[str, Any]]) -> str:
        if not observations:
            return f"No actions executed for goal: {goal}"
        parts: list[str] = []
        for obs in observations:
            if "error" in obs:
                parts.append(f"{obs['tool']} failed: {obs['error']}")
                continue
            out = obs.get("output")
            if obs.get("tool") == "research" and isinstance(out, dict):
                parts.append(f"Research: {out.get('summary')}")
            elif obs.get("tool") == "calculator" and isinstance(out, dict):
                parts.append(f"Calculation: {out.get('expression')} = {out.get('result')}")
            elif obs.get("tool") == "save_note" and isinstance(out, dict):
                parts.append(f"Saved note #{out.get('id')}.")
            elif obs.get("tool") == "list_notes" and isinstance(out, dict):
                notes = out.get("notes", [])
                parts.append(f"Notes count: {len(notes)}")
            elif obs.get("tool") == "current_time" and isinstance(out, dict):
                parts.append(f"Current UTC time: {out.get('utc')}")
            elif obs.get("tool") == "read_file" and isinstance(out, dict):
                parts.append(f"Read file {out.get('path')} ({len(out.get('content',''))} chars).")
        return " | ".join(parts) if parts else f"Completed goal: {goal}"
