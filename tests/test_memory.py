
import pytest
import memory_layer


class FakeMemory:
    def __init__(self, text):
        self.text = text


class FakeResult:
    def __init__(self, results):
        self.results = results


class FakeResponse:
    def __init__(self, text):
        self.text = text


class FakeHindsight:
    def __init__(self):
        self.stored_content = None
        self.recall_query = None
        self.reflect_query = None

    def retain(self, **kwargs):
        self.stored_content = kwargs["content"]

    def recall(self, **kwargs):
        self.recall_query = kwargs["query"]
        return FakeResult([FakeMemory("Previous refund timeout was recovered.")])

    def reflect(self, **kwargs):
        self.reflect_query = kwargs["query"]
        return FakeResponse("Verify refund status before retrying.")

    def close(self):
        pass


def test_retain_experience(monkeypatch):
    fake = FakeHindsight()
    monkeypatch.setattr(memory_layer, "get_client", lambda: fake)

    result = memory_layer.retain_experience(
        {"order_id": "ORD-101", "amount": 2000},
        "Check refund status before retrying",
        "Refund confirmed successful"
    )

    assert result["success"] is True
    assert "ORD-101" in fake.stored_content
    assert "Refund confirmed successful" in fake.stored_content


def test_retain_requires_verified_outcome():
    with pytest.raises(ValueError):
        memory_layer.retain_experience(
            {"order_id": "ORD-101"},
            "Check refund status",
            ""
        )


def test_recall_experiences(monkeypatch):
    fake = FakeHindsight()
    monkeypatch.setattr(memory_layer, "get_client", lambda: fake)

    result = memory_layer.recall_experiences(
        {"error": "timeout_but_succeeded"}
    )

    assert len(result) == 1
    assert "Previous refund timeout" in result[0]


def test_reflect_on_experiences(monkeypatch):
    fake = FakeHindsight()
    monkeypatch.setattr(memory_layer, "get_client", lambda: fake)

    result = memory_layer.reflect_on_experiences(
        {"error": "refund timeout"}
    )

    assert "Verify refund status" in result
    assert "current refund status" in fake.reflect_query
