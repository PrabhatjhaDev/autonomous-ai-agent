# Autonomous AI Agent

A modular Python/FastAPI autonomous agent that executes multi-step tasks with tool calling, memory, research capabilities, and robust error handling.

## Features
- Multi-step task planner/executor loop
- Built-in tool registry (calculator, web research stub, notes/memory, file read, time)
- Short-term + persistent JSON memory
- Research mode using pluggable search provider (mock/offline-safe default; optional web fetch)
- FastAPI API for task runs and memory inspection
- Structured errors, logging, and tests

## Architecture
`mermaid
flowchart TD
    U[User / API Client] --> API[FastAPI]
    API --> AG[Agent Orchestrator]
    AG --> PL[Planner]
    AG --> EX[Executor]
    EX --> TR[Tool Registry]
    TR --> T1[Calculator]
    TR --> T2[Research]
    TR --> T3[Memory Tools]
    TR --> T4[File/Utility]
    AG --> MEM[Memory Store]
    MEM --> JSON[(memory.json)]
    AG --> RES[Run Result]
`

## Project Structure
`	ext
autonomous-ai-agent/
  app/
    main.py
    agent/
      orchestrator.py
      planner.py
      memory.py
      tools.py
    models.py
  tests/
  docs/
  .github/workflows/ci.yml
`

## Setup
`ash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
`

## API
- GET /health
- POST /tasks/run { "goal": "...", "max_steps": 5 }
- GET /memory
- POST /memory/clear

## Example
`ash
curl -X POST http://127.0.0.1:8000/tasks/run -H "Content-Type: application/json" -d "{\"goal\":\"Research Python dataclasses and calculate 12*9\"}"
`

## Testing
`ash
pytest -q
`

## Environment Variables
See .env.example.

## Security
- No secrets committed.
- Tool execution is allowlisted.
- File tool restricted to workspace data directory.

## License
MIT
