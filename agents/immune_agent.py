from typing import Any, Dict
from agents.llm_client import generate_chat_response
from memory_layer import recall_experiences, reflect_on_experiences


def run_immune_agent(failure: Dict[str, Any]) -> Dict[str, Any]:
    order_id = failure.get("order_id", "UNKNOWN")
    amount = failure.get("amount", 0)
    error = failure.get("error", "unknown_error")
    description = failure.get("description", "")

    try:
        recalled_memories = recall_experiences(failure)
    except Exception:
        recalled_memories = []

    try:
        reflection = reflect_on_experiences(failure)
    except Exception:
        reflection = "Could not generate reflection; verify actual refund status before acting."

    memory_used = bool(recalled_memories)

    system_prompt = (
        "You are a failure-immune operations agent. "
        "Use recalled past experiences and reflection to recommend a safe recovery plan. "
        "CRITICAL RULE: Never treat unverified assumptions as facts. "
        "Actual verified transaction status always takes priority over remembered information, "
        "and you must check the actual refund status before issuing any refund or retry."
    )
    user_prompt = (
        f"Order ID: {order_id}\n"
        f"Amount: {amount}\n"
        f"Error: {error}\n"
        f"Description: {description}\n"
        f"Recalled Memories: {recalled_memories}\n"
        f"Reflection: {reflection}\n"
        "Provide a clear, safe recovery recommendation that verifies actual refund status first."
    )

    try:
        recommendation = generate_chat_response(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
        )
    except Exception as exc:
        recommendation = (
            f"LLM call encountered an error ({exc}). "
            "Verify actual refund status first before taking any refund action."
        )

    return {
        "agent": "immune_agent",
        "recommendation": recommendation,
        "memory_used": memory_used,
        "recalled_memories": recalled_memories,
        "reflection": reflection,
    }