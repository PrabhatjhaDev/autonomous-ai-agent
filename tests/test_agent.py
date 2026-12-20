from app.agent.orchestrator import AgentOrchestrator


def test_agent_runs_research_and_calculation(tmp_path):
    mem = tmp_path / "memory.json"
    agent = AgentOrchestrator(memory_path=str(mem))
    result = agent.run("Research Python dataclasses and calculate 12*9", max_steps=6)
    assert result.status in {"completed", "completed_with_errors"}
    assert "12*9" in result.answer or "108" in result.answer
    assert any(s.tool == "research" for s in result.steps)
    assert any(s.tool == "calculator" for s in result.steps)


def test_memory_note_roundtrip(tmp_path):
    mem = tmp_path / "memory.json"
    agent = AgentOrchestrator(memory_path=str(mem))
    result = agent.run("Remember that internship deadline is Friday")
    assert "Saved note" in result.answer
    notes = agent.memory.list_notes()
    assert len(notes) == 1
    assert "internship deadline" in notes[0]["text"].lower()


def test_unknown_tool_is_handled_gracefully(tmp_path):
    mem = tmp_path / "memory.json"
    agent = AgentOrchestrator(memory_path=str(mem))
    # Direct tool call to validate guard
    try:
        agent.tools.run("nope", {})
        assert False, "expected error"
    except Exception as e:
        assert "Unknown tool" in str(e)
