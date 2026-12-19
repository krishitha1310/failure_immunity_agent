import streamlit as st


def render_status_badge(status: str) -> None:
    success_states = {"recovered_no_duplicate", "refunded", "safe_retry_queued"}
    warning_states = {"needs_human_approval", "rejected_by_human", "failed_needs_retry"}

    if status in success_states:
        st.success(f":material/check_circle: **Status:** `{status}`")
    elif status in warning_states:
        st.warning(f":material/gpp_maybe: **Status:** `{status}`")
    else:
        st.error(f":material/error: **Status:** `{status}`")


def render_agent_card(title: str, icon: str, result: dict, show_raw_json: bool = False) -> None:
    if not isinstance(result, dict):
        result = {}

    with st.container(border=True):
        st.subheader(f"{icon} {title}")

        memory_used = bool(result.get("memory_used", False))
        ledger_verified = bool(result.get("ledger_verified", False))
        status = result.get("recovery_status") or result.get("status") or "unknown"
        tool_calls = result.get("tool_calls", result.get("retries", 0))

        m1, m2, m3 = st.columns(3)
        m1.metric("Memory used", "Yes" if memory_used else "No")
        m2.metric("Ledger verified", "Yes" if ledger_verified else "No")
        m3.metric("Tool calls", str(tool_calls))

        render_status_badge(status)

        reasoning = (
            result.get("verified_outcome")
            or result.get("reasoning")
            or result.get("message")
            or ""
        )
        if reasoning:
            st.markdown(f"**Decision summary:** {reasoning}")

        recalled = result.get("recalled_memories", [])
        if recalled:
            with st.expander(f":material/history: Recalled memories ({len(recalled)})"):
                for item in recalled:
                    st.markdown(f"- {item}")

        if show_raw_json:
            with st.expander(":material/code: Raw output trace"):
                st.json(result)
