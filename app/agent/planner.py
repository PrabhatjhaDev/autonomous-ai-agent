from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any


@dataclass
class PlanStep:
    action: str
    tool: str | None = None
    input: dict[str, Any] | None = None


class Planner:
    """Rule-based planner that decomposes a goal into tool steps.

    This is deterministic/offline-safe. The architecture allows swapping in an LLM planner.
    """

    def plan(self, goal: str, max_steps: int) -> list[PlanStep]:
        g = goal.strip()
        lower = g.lower()
        steps: list[PlanStep] = []

        # Research intent
        research_match = re.search(r"(?:research|learn about|find out about|what is|explain)\s+(.+?)(?:\s+and\s+|$)", lower)
        if "research" in lower or "learn about" in lower or "find out about" in lower or lower.startswith("what is") or lower.startswith("explain"):
            topic = research_match.group(1).strip().rstrip(".?") if research_match else g
            # clean common trailing calc phrases
            topic = re.split(r"\s+and\s+calculate\s+|\s+and\s+compute\s+", topic)[0].strip()
            steps.append(PlanStep(action=f"Research topic: {topic}", tool="research", input={"query": topic}))

        # Calculation intent
        calc_match = re.search(r"(?:calculate|compute|what is|evaluate)\s+([0-9\+\-\*\/\%\(\)\.\s\^]+)$", lower)
        if not calc_match:
            # look for inline expression like 12*9
            calc_match = re.search(r"([0-9][0-9\+\-\*\/\%\(\)\.\s]{2,}[0-9])", lower)
        if calc_match:
            expr = calc_match.group(1).strip().replace("^", "**")
            # avoid capturing plain years/words
            if any(op in expr for op in ["+", "-", "*", "/", "%", "**"]):
                steps.append(PlanStep(action=f"Calculate {expr}", tool="calculator", input={"expression": expr}))

        # Memory intents
        if "save note" in lower or "remember that" in lower:
            note = re.sub(r"^(please\s+)?(save note|remember that)\s*", "", g, flags=re.I).strip()
            steps.append(PlanStep(action="Save note", tool="save_note", input={"text": note or g}))
        if "list notes" in lower or "show notes" in lower:
            steps.append(PlanStep(action="List notes", tool="list_notes", input={}))

        # Time intent
        if "time" in lower or "date" in lower:
            steps.append(PlanStep(action="Get current time", tool="current_time", input={}))

        # Fallback: attempt research + answer synthesis
        if not steps:
            steps.append(PlanStep(action=f"Research goal: {g}", tool="research", input={"query": g}))

        steps.append(PlanStep(action="Synthesize final answer", tool=None, input={"goal": g}))
        return steps[:max_steps]
