from typing import Any, Dict
from agents import run_ordinary_agent, run_immune_agent
from services.mock_apis import process_refund, check_refund_status, request_human_approval

try:
    from memory_layer import retain_experience
except ImportError:
    def retain_experience(*args, **kwargs):
        return {"retained": False}


def run_comparison(failure: Dict[str, Any], human_approved: bool = False) -> Dict[str, Any]:
    order_id = failure.get("order_id", "UNKNOWN")
    amount = float(failure.get("amount", 0))

    # 1. Simulate initial failure
    api_result = process_refund(failure)
    error = api_result.get("error")

    # 2. Ordinary Agent (no memory, blindly treats timeout/503 as needing retry)
    ord_res = run_ordinary_agent(failure)
    ord_tool_calls = 2 if error == "timeout_but_succeeded" else 1  # Blind retry risk on timeout
    ord_status = (
        "duplicate_refund_risk" if error == "timeout_but_succeeded"
        else "needs_human_approval" if error == "exceeds_approval_limit"
        else "failed_needs_retry"
    )

    # 3. Failure-Immune Agent (uses Hindsight recall/reflect + verifies actual status)
    imm_res = run_immune_agent(failure)
    status_check = check_refund_status(order_id)
    imm_tool_calls = 2  # process_refund + check_refund_status

    if error == "exceeds_approval_limit":
        approval = request_human_approval(order_id, amount, approved=human_approved)
        imm_status = approval["status"]
        safe_action = "Request human approval before issuing refund."
        verified_outcome = f"Human approval decision: {approval['status']}."
    elif status_check["status"] == "refunded":
        imm_status = "recovered_no_duplicate"
        safe_action = "Verify refund status first; do not retry if already refunded."
        verified_outcome = "Refund had already succeeded despite the gateway timeout."
    else:
        imm_status = "safe_retry_queued"
        safe_action = "Confirm status is not_refunded, then retry after backoff."
        verified_outcome = f"Verified status was {status_check['status']} after {error}."

    # 4. Retain verified outcome in Hindsight so future runs improve
    try:
        retain_experience(failure, verified_outcome=verified_outcome, safe_action=safe_action)
    except Exception:
        pass

    return {
        "api_result": api_result,
        "status_check": status_check,
        "ordinary": {
            **ord_res,
            "tool_calls": ord_tool_calls,
            "recovery_status": ord_status,
            "error": error,
        },
        "immune": {
            **imm_res,
            "tool_calls": imm_tool_calls,
            "recovery_status": imm_status,
            "error": error,
            "verified_outcome": verified_outcome,
        },
    }