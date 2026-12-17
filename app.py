import streamlit as st
from services.recovery_engine import run_comparison

st.set_page_config(page_title="Failure Immunity Agent", layout="wide")
st.title("Failure Immunity Agent — Ordinary vs. Failure-Immune")

SCENARIOS = {
    "Timeout after successful refund": {
        "order_id": "ORD-101",
        "amount": 2000,
        "error": "timeout_but_succeeded",
        "description": "Refund API timed out after processing the refund on the backend.",
    },
    "Temporary 503 server error": {
        "order_id": "ORD-202",
        "amount": 1200,
        "error": "service_unavailable_503",
        "description": "Payment gateway returned HTTP 503 Service Unavailable.",
    },
    "Refund exceeds approval limit": {
        "order_id": "ORD-303",
        "amount": 8500,
        "error": "exceeds_approval_limit",
        "description": "Refund amount exceeds automated approval threshold of 5000.",
    },
}

selected = st.selectbox("Select Failure Scenario", list(SCENARIOS.keys()))
failure = SCENARIOS[selected]

human_approved = False
if failure["error"] == "exceeds_approval_limit":
    human_approved = st.checkbox("Approve high-value refund (Human-in-the-Loop)")

if st.button("Run Failure Scenario", type="primary"):
    result = run_comparison(failure, human_approved=human_approved)

    st.subheader("Simulated API & Verification")
    st.json({"api_result": result["api_result"], "verified_ledger": result["status_check"]})

    col1, col2 = st.columns(2)

    with col1:
        st.header("Ordinary Agent")
        ord_data = result["ordinary"]
        st.metric("Recovery Status", ord_data["recovery_status"])
        st.metric("Tool Calls", ord_data["tool_calls"])
        st.write("**Error:**", ord_data["error"])
        st.write("**Memory Used:**", ord_data["memory_used"])
        st.write("**Recommendation:**")
        st.info(ord_data["recommendation"])

    with col2:
        st.header("Failure-Immune Agent (Hindsight)")
        imm_data = result["immune"]
        st.metric("Recovery Status", imm_data["recovery_status"])
        st.metric("Tool Calls", imm_data["tool_calls"])
        st.write("**Error:**", imm_data["error"])
        st.write("**Memory Used:**", imm_data["memory_used"])
        st.write("**Recalled Memories:**", imm_data["recalled_memories"])
        st.write("**Reflection:**", imm_data["reflection"])
        st.write("**Recommendation:**")
        st.success(imm_data["recommendation"])