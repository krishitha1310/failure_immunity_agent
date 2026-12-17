from agents.ordinary_agent import run_ordinary_agent
from agents.immune_agent import run_immune_agent


SAMPLE_FAILURE = {
    "order_id": "ORD-101",
    "amount": 2000,
    "error": "timeout_but_succeeded",
    "description": "Refund API timed out after processing the refund.",
}


def test_ordinary_agent_does_not_use_memory(monkeypatch):
    monkeypatch.setattr(
        "agents.ordinary_agent.generate_chat_response",
        lambda messages, model=None, temperature=0.2: "Retry refund immediately.",
    )

    result = run_ordinary_agent(SAMPLE_FAILURE)

    assert set(result.keys()) == {
        "agent",
        "recommendation",
        "memory_used",
        "recalled_memories",
        "reflection",
    }
    assert result["agent"] == "ordinary_agent"
    assert result["memory_used"] is False
    assert result["recalled_memories"] == []
    assert result["reflection"] is None


def test_immune_agent_uses_recalled_memories_on_same_failure(monkeypatch):
    sample_memory = "A timeout after refund processing can still mean the refund completed; verify status first."

    monkeypatch.setattr(
        "agents.immune_agent.recall_experiences",
        lambda failure: [sample_memory],
    )
    monkeypatch.setattr(
        "agents.immune_agent.reflect_on_experiences",
        lambda failure: "Check refund status before retrying to avoid duplicate refunds.",
    )
    monkeypatch.setattr(
        "agents.immune_agent.generate_chat_response",
        lambda messages, model=None, temperature=0.2: (
            "Verify actual refund status first because prior timeouts sometimes succeeded."
        ),
    )

    ordinary_res = run_ordinary_agent(SAMPLE_FAILURE)
    immune_res = run_immune_agent(SAMPLE_FAILURE)

    assert set(immune_res.keys()) == set(ordinary_res.keys())
    assert immune_res["agent"] == "immune_agent"
    assert immune_res["memory_used"] is True
    assert sample_memory in immune_res["recalled_memories"]
    assert "verify" in immune_res["recommendation"].lower()