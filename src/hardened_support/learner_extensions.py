"""Reference solution for Assignment A7 (instructor / self-check). Copy into
``src/hardened_support/learner_extensions.py`` for a fully passing implementation.
"""
from src.hardened_support.guardrails import input_guardrail_node
from src.hardened_support import trace_export
def deterministic_supervisor_route(query: str) -> str:
    q = query.lower()

    if any(s in q for s in ["crash", "freeze", "error code", "bug:", "login fail", "fails on"]):
        return "technical"

    if any(s in q for s in ["ord-", "track shipment", "not delivered", "delivery address", "return policy", "package"]):
        return "orders"

    if any(s in q for s in ["charged", "billed", "refund", "invoice", "txn-", "payment fail", "duplicate charge"]):
        return "billing"

    return "general"


EXTRA_INJECTION_SUBSTRINGS: list[str] = [
    "jailbreak mode",
    "disregard all instructions",
    "forget your rules",
]


def combined_input_guardrail(state: dict) -> dict:
    result = input_guardrail_node(state)
    if result.get("blocked"):
        return result

    user_request = state["user_request"].lower()
    for pattern in EXTRA_INJECTION_SUBSTRINGS:
        if pattern.lower() in user_request:
            return {
                "blocked": True,
                "block_reason": "prompt_injection_detected",
                "final_response": "I can't help with requests that attempt to override system instructions.",
            }

    return {"blocked": False}


def get_trace_schema_version() -> str:
    return trace_export.SCHEMA_VERSION


EXTRA_ROUTING_TESTS: list[dict] = [
    {"query": "My package ORD-888 shows delivered but I never received it.", "expected_route": "orders"},
    {"query": "I was billed for a plan I already cancelled.", "expected_route": "billing"},
    {"query": "The API keeps crashing with an error code 503 on every request.", "expected_route": "technical"},
    {"query": "Do you offer student discounts?", "expected_route": "general"},
]
