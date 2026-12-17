from typing import Any, Dict

APPROVAL_LIMIT = 5000

# In-memory ledger to simulate real payment/refund state
_REFUND_LEDGER: Dict[str, Dict[str, Any]] = {}


def process_refund(failure: Dict[str, Any]) -> Dict[str, Any]:
    """Simulate a refund API call based on the scenario error type."""
    order_id = failure.get("order_id", "UNKNOWN")
    amount = float(failure.get("amount", 0))
    error = failure.get("error", "")

    if amount > APPROVAL_LIMIT or error == "exceeds_approval_limit":
        _REFUND_LEDGER[order_id] = {"status": "pending_approval", "amount": amount}
        return {
            "ok": False,
            "error": "exceeds_approval_limit",
            "message": f"Refund of {amount} exceeds approval limit ({APPROVAL_LIMIT}). Human approval required.",
        }

    if error == "timeout_but_succeeded":
        # Actually processed on the backend even though the client sees a timeout
        _REFUND_LEDGER[order_id] = {"status": "refunded", "amount": amount}
        return {
            "ok": False,
            "error": "timeout_but_succeeded",
            "message": "Gateway timeout after sending refund request.",
        }

    if error == "service_unavailable_503":
        _REFUND_LEDGER[order_id] = {"status": "not_refunded", "amount": amount}
        return {
            "ok": False,
            "error": "service_unavailable_503",
            "message": "503 Service Unavailable. Temporary server error.",
        }

    _REFUND_LEDGER[order_id] = {"status": "refunded", "amount": amount}
    return {"ok": True, "error": None, "message": "Refund processed successfully."}


def check_refund_status(order_id: str) -> Dict[str, Any]:
    """Verify actual transaction status in the ledger before retrying."""
    record = _REFUND_LEDGER.get(order_id, {"status": "not_refunded", "amount": 0})
    return {"order_id": order_id, **record}


def request_human_approval(order_id: str, amount: float, approved: bool) -> Dict[str, Any]:
    """Handle human-in-the-loop approval for high-value or ambiguous refunds."""
    status = "refunded" if approved else "rejected_by_human"
    _REFUND_LEDGER[order_id] = {"status": status, "amount": amount}
    return {"order_id": order_id, "approved": approved, "status": status}