import streamlit as st

from components.agent_card import render_agent_card
from services.recovery_engine import run_comparison

st.set_page_config(
    page_title="Failure Immunity Agent",
    page_icon=":material/shield:",
    layout="wide",
)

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

SCENARIO_ICONS = {
    "Timeout after successful refund": ":material/timer_off:",
    "Temporary 503 server error": ":material/cloud_off:",
    "Refund exceeds approval limit": ":material/gpp_maybe:",
}


@st.cache_resource
def get_runner():
    return run_comparison


if "last_run" not in st.session_state:
    st.session_state.last_run = None
if "run_history" not in st.session_state:
    st.session_state.run_history = []


@st.fragment
def render_history_panel() -> None:
    history = st.session_state.run_history
    with st.container(border=True):
        st.subheader(":material/history: Session run history")
        if not history:
            st.caption("Run a scenario above to populate the comparison history.")
            return

        only_memory = st.toggle(
            "Show only runs where memory was used",
            value=False,
            key="filter_memory_used",
        )
        rows = [r for r in history if r.get("memory_used")] if only_memory else history
        if rows:
            st.dataframe(rows, use_container_width=True, hide_index=True)
        else:
            st.info("No runs matched this filter yet.")


st.title(":material/shield: Failure Immunity Agent — Ordinary vs. Failure-Immune")
st.caption("Compare a stateless baseline agent against a Hindsight-backed recovery agent.")

with st.container(border=True):
    with st.form("scenario_form", border=False):
        selected = st.segmented_control(
            "Select failure scenario",
            options=list(SCENARIOS.keys()),
            format_func=lambda name: f"{SCENARIO_ICONS.get(name, '')} {name}".strip(),
            default="Timeout after successful refund",
        )

        preset = SCENARIOS[selected or "Timeout after successful refund"]
        st.caption(preset["description"])

        c1, c2, c3 = st.columns([2, 2, 1])
        order_id = c1.text_input("Order ID", value=preset["order_id"])
        amount = c2.number_input("Refund amount", min_value=1.0, value=float(preset["amount"]), step=100.0)
        human_approved = c3.checkbox("Human approved", value=False)

        submitted = st.form_submit_button(
            ":material/play_arrow: Run comparison",
            type="primary",
            use_container_width=True,
        )

if submitted:
    runner = get_runner()
    failure = {
        "order_id": order_id,
        "amount": amount,
        "error": preset["error"],
        "description": preset["description"],
    }

    with st.spinner("Running Ordinary Agent vs. Failure-Immune Agent..."):
        try:
            result = runner(failure, human_approved=human_approved)
        except TypeError:
            result = runner(failure)

    ordinary_res = result.get("ordinary", result) if isinstance(result, dict) else {}
    immune_res = result.get("immune", {}) if isinstance(result, dict) else {}

    st.session_state.last_run = {
        "scenario": selected,
        "ordinary": ordinary_res,
        "immune": immune_res,
    }
    st.session_state.run_history.append(
        {
            "scenario": selected,
            "order_id": order_id,
            "amount": amount,
            "ordinary_status": (ordinary_res.get("recovery_status") or ordinary_res.get("status") or "unknown"),
            "immune_status": (immune_res.get("recovery_status") or immune_res.get("status") or "unknown"),
            "memory_used": bool(immune_res.get("memory_used", False)),
        }
    )

if st.session_state.last_run:
    run = st.session_state.last_run
    show_raw = st.toggle(":material/code: Show raw JSON traces", value=False)

    left, right = st.columns(2, gap="medium")
    with left:
        render_agent_card(
            title="Ordinary Agent (Stateless)",
            icon=":material/smart_toy:",
            result=run["ordinary"],
            show_raw_json=show_raw,
        )
    with right:
        render_agent_card(
            title="Failure-Immune Agent (Hindsight)",
            icon=":material/verified_user:",
            result=run["immune"],
            show_raw_json=show_raw,
        )

st.divider()
render_history_panel()
