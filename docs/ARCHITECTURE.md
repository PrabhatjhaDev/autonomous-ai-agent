# Architecture Notes

## Agent Loop
1. Planner converts goal into ordered steps (tool calls + synthesis).
2. Orchestrator executes each step via allowlisted ToolRegistry.
3. Tool outputs are captured as observations.
4. Orchestrator synthesizes a final answer and persists run summary in memory.

## Safety/Robustness
- Calculator uses AST validation (no raw eval of arbitrary nodes).
- File reads constrained to workspace.
- Tool errors are captured per-step; run completes with explicit status.
- Memory is persisted to JSON for simple local/demo use.

## Extension Points
- Replace Planner with LLM-backed planner.
- Add real web search provider (SerpAPI/Bing/etc.) behind the esearch tool.
- Add vector memory / DB store.
