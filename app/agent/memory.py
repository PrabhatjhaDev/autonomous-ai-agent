from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class MemoryStore:
    def __init__(self, path: str):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._write({"notes": [], "runs": []})

    def _read(self) -> dict[str, Any]:
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except Exception:
            data = {"notes": [], "runs": []}
            self._write(data)
            return data

    def _write(self, data: dict[str, Any]) -> None:
        self.path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    def add_note(self, text: str) -> dict[str, Any]:
        data = self._read()
        note = {"id": len(data["notes"]) + 1, "text": text}
        data["notes"].append(note)
        self._write(data)
        return note

    def list_notes(self) -> list[dict[str, Any]]:
        return self._read().get("notes", [])

    def add_run(self, run: dict[str, Any]) -> None:
        data = self._read()
        data.setdefault("runs", []).append(run)
        data["runs"] = data["runs"][-20:]
        self._write(data)

    def clear(self) -> None:
        self._write({"notes": [], "runs": []})

    def snapshot(self) -> dict[str, Any]:
        return self._read()
