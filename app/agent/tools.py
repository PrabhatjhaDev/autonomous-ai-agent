from __future__ import annotations

import ast
import datetime as dt
import math
from pathlib import Path
from typing import Any, Callable

from .memory import MemoryStore


class ToolError(Exception):
    pass


def _safe_calc(expression: str) -> float:
    allowed_nodes = (
        ast.Expression, ast.BinOp, ast.UnaryOp, ast.Num, ast.Constant,
        ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.Mod, ast.USub, ast.UAdd,
        ast.FloorDiv, ast.Load, ast.Tuple
    )
    tree = ast.parse(expression, mode="eval")
    for node in ast.walk(tree):
        if not isinstance(node, allowed_nodes):
            raise ToolError("Unsupported expression")
        if isinstance(node, ast.Constant) and not isinstance(node.value, (int, float)):
            raise ToolError("Only numeric constants allowed")
    value = eval(compile(tree, "<calc>", "eval"), {"__builtins__": {}}, {"math": math})
    if not isinstance(value, (int, float)):
        raise ToolError("Result not numeric")
    return float(value)


class ToolRegistry:
    def __init__(self, memory: MemoryStore, workspace: Path):
        self.memory = memory
        self.workspace = workspace
        self._tools: dict[str, Callable[[dict[str, Any]], Any]] = {
            "calculator": self.calculator,
            "research": self.research,
            "save_note": self.save_note,
            "list_notes": self.list_notes,
            "read_file": self.read_file,
            "current_time": self.current_time,
        }

    def names(self) -> list[str]:
        return sorted(self._tools.keys())

    def run(self, name: str, payload: dict[str, Any]) -> Any:
        if name not in self._tools:
            raise ToolError(f"Unknown tool: {name}")
        return self._tools[name](payload)

    def calculator(self, payload: dict[str, Any]) -> dict[str, Any]:
        expr = str(payload.get("expression", "")).strip()
        if not expr:
            raise ToolError("expression is required")
        return {"expression": expr, "result": _safe_calc(expr)}

    def research(self, payload: dict[str, Any]) -> dict[str, Any]:
        query = str(payload.get("query", "")).strip().lower()
        if not query:
            raise ToolError("query is required")
        # Offline-safe deterministic knowledge snippets for demo/reliability.
        kb = {
            "python dataclasses": "Python dataclasses (dataclasses module) provide a decorator and functions for generating boilerplate methods like __init__, __repr__, and __eq__ for classes that primarily store data.",
            "fastapi": "FastAPI is a modern Python web framework for building APIs with type hints, automatic validation, and OpenAPI documentation.",
            "mqtt": "MQTT is a lightweight publish/subscribe messaging protocol commonly used for IoT telemetry and device communication.",
            "dsa": "Data structures and algorithms (DSA) focus on organizing data efficiently and defining step-by-step procedures for solving computational problems.",
        }
        for key, val in kb.items():
            if key in query:
                return {"query": payload.get("query"), "source": "local_kb", "summary": val}
        # Fallback: synthesize a safe generic response.
        return {
            "query": payload.get("query"),
            "source": "local_kb",
            "summary": f"No local entry found for '{payload.get('query')}'. Use official docs or add a provider; agent returned a safe fallback.",
        }

    def save_note(self, payload: dict[str, Any]) -> dict[str, Any]:
        text = str(payload.get("text", "")).strip()
        if not text:
            raise ToolError("text is required")
        return self.memory.add_note(text)

    def list_notes(self, payload: dict[str, Any]) -> dict[str, Any]:
        return {"notes": self.memory.list_notes()}

    def read_file(self, payload: dict[str, Any]) -> dict[str, Any]:
        rel = str(payload.get("path", "")).strip()
        if not rel:
            raise ToolError("path is required")
        target = (self.workspace / rel).resolve()
        if not str(target).startswith(str(self.workspace.resolve())):
            raise ToolError("path outside workspace")
        if not target.exists() or not target.is_file():
            raise ToolError("file not found")
        data = target.read_text(encoding="utf-8", errors="ignore")
        return {"path": rel, "content": data[:4000]}

    def current_time(self, payload: dict[str, Any]) -> dict[str, Any]:
        return {"utc": dt.datetime.utcnow().replace(microsecond=0).isoformat() + "Z"}
