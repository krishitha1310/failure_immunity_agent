from typing import Any, Dict
from agents.llm_client import generate_chat_response


def run_ordinary_agent(failure: Dict[str, Any]) -> Dict[str, Any]:
    order_id = failure.get("order_id", "UNKNOWN")
    amount = failure.get("amount", 0)
    error = failure.get("error", "unknown_error")
    description = failure.get("description", "")

    system_prompt = (
        "You are a customer support operations assistant handling refund errors. "
        "Provide a concise recovery recommendation for the current incident."
    )
    user_prompt = (
        f"Order ID: {order_id}\n"
        f"Amount: {amount}\n"
        f"Error: {error}\n"
        f"Description: {description}\n"
        "What recovery action do you recommend?"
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
        recommendation = f"LLM call encountered an error ({exc}). Manual review suggested."

    return {
        "agent": "ordinary_agent",
        "recommendation": recommendation,
        "memory_used": False,
        "recalled_memories": [],
        "reflection": None,
    }