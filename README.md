# Failure Immunity Agent

A Hindsight-powered AI agent that learns from operational failures, recalls similar past incidents, and improves recovery decisions over time—instead of repeating costly mistakes like duplicate refunds.

## Problem
Ordinary AI agents are stateless across failures. When a payment/refund API times out after succeeding on the backend, a stateless agent can blindly retry and cause a **duplicate refund**.

## Solution
This project compares two agents side by side inside a Streamlit dashboard:
- **Ordinary Agent:** Stateless LLM agent (`memory_used: False`). Has no memory of past incidents.
- **Failure-Immune Agent:** Uses **Groq LLM** + **Hindsight memory** (`retain`, `recall`, `reflect`) to recall prior failures, verify actual refund status in the ledger before acting, gate high-value refunds on human approval, and retain verified outcomes for future runs.

## Simulated Failure Scenarios
| Scenario | Error Code | Ordinary Agent | Failure-Immune Agent |
|---|---|---|---|
| Timeout after successful refund | `timeout_but_succeeded` | `duplicate_refund_risk` | Verifies ledger → `recovered_no_duplicate` |
| Temporary server error | `service_unavailable_503` | `failed_needs_retry` | Verifies ledger → `safe_retry_queued` |
| High-value refund (> 5000) | `exceeds_approval_limit` | `needs_human_approval` | Human-in-the-loop gate → `refunded` / `rejected_by_human` |

## Architecture
```text
failure_immunity_agent/
├── agents/
│   ├── llm_client.py       # Groq LLM client with offline fallback
│   ├── ordinary_agent.py   # Baseline stateless agent
│   └── immune_agent.py     # Hindsight-backed failure-immune agent
├── services/
│   ├── mock_apis.py        # Simulated refund API, ledger & human approval
│   └── recovery_engine.py  # Side-by-side runner + retain_experience hook
├── tests/
│   ├── test_agents.py      # Agent unit tests
│   └── test_memory.py      # Hindsight memory unit tests
├── memory_layer.py         # Hindsight retain / recall / reflect
├── app.py                  # Streamlit comparison dashboard
└── requirements.txt