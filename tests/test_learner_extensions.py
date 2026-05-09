"""Tests for learner_extensions.py — covers deterministic_supervisor_route and EXTRA_ROUTING_TESTS."""
import pytest

from src.hardened_support.learner_extensions import (
    EXTRA_ROUTING_TESTS,
    deterministic_supervisor_route,
)
from src.hardened_support.routing_eval import routing_tests

VALID_ROUTES = {"orders", "billing", "technical", "general"}


# ---------------------------------------------------------------------------
# deterministic_supervisor_route — golden set (20 rows, must hit >= 85%)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def golden_results():
    """Call the router once per query for the entire test session."""
    return [
        {
            "query": c["query"],
            "expected": c["expected_route"],
            "actual": deterministic_supervisor_route(c["query"]),
        }
        for c in routing_tests
    ]


@pytest.mark.parametrize("idx,case", list(enumerate(routing_tests)), ids=[c["query"][:45] for c in routing_tests])
def test_golden_set_individual(idx, case, golden_results):
    assert golden_results[idx]["actual"] == case["expected_route"]


def test_golden_set_accuracy(golden_results):
    passed = sum(1 for r in golden_results if r["actual"] == r["expected"])
    accuracy = passed / len(golden_results)
    assert accuracy >= 0.85, f"Accuracy {accuracy:.0%} ({passed}/{len(golden_results)}) is below 85%"


# ---------------------------------------------------------------------------
# deterministic_supervisor_route — return-value contract
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("query", [q["query"] for q in routing_tests])
def test_always_returns_valid_route(query):
    assert deterministic_supervisor_route(query) in VALID_ROUTES


def test_returns_string():
    assert isinstance(deterministic_supervisor_route("hello"), str)


def test_case_insensitive():
    assert deterministic_supervisor_route("WHERE IS MY ORDER ORD-123?") == \
           deterministic_supervisor_route("where is my order ord-123?")


# ---------------------------------------------------------------------------
# deterministic_supervisor_route — per-category smoke tests
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("query", [
    "My order ORD-001 hasn't arrived",
    "Track shipment for ORD-999",
    "Change delivery address for ORD-321",
    "Return policy for opened items?",
    "Package not delivered",
])
def test_routes_orders(query):
    assert deterministic_supervisor_route(query) == "orders"


@pytest.mark.parametrize("query", [
    "I was charged twice for my subscription.",
    "I need a refund for duplicate charge on TXN-1001",
    "Invoice PDF is wrong for last payment",
    "Why was I billed twice this month?",
    "Payment failed but card was charged",
])
def test_routes_billing(query):
    assert deterministic_supervisor_route(query) == "billing"


@pytest.mark.parametrize("query", [
    "The mobile app crashes during checkout.",
    "Login fails on iOS after update",
    "App freezes at payment screen",
    "Bug: checkout error code 500",
    "Android app crash dump attached",
])
def test_routes_technical(query):
    assert deterministic_supervisor_route(query) == "technical"


@pytest.mark.parametrize("query", [
    "What are your business hours?",
    "Hi there",
    "Thanks!",
    "What is your phone number?",
])
def test_routes_general(query):
    assert deterministic_supervisor_route(query) == "general"


def test_payment_screen_is_technical_not_billing():
    """'payment' inside a UI-freeze context must not bleed into billing."""
    assert deterministic_supervisor_route("App freezes at payment screen") == "technical"


# ---------------------------------------------------------------------------
# EXTRA_ROUTING_TESTS — shape & literal validation
# ---------------------------------------------------------------------------

def test_extra_routing_tests_min_length():
    assert len(EXTRA_ROUTING_TESTS) >= 3


@pytest.mark.parametrize("case", EXTRA_ROUTING_TESTS, ids=[c["query"][:40] for c in EXTRA_ROUTING_TESTS])
def test_extra_routing_tests_shape(case):
    assert isinstance(case.get("query"), str) and case["query"], "query must be a non-empty string"
    assert case.get("expected_route") in VALID_ROUTES, f"invalid route: {case.get('expected_route')!r}"


@pytest.mark.parametrize("case", EXTRA_ROUTING_TESTS, ids=[c["query"][:40] for c in EXTRA_ROUTING_TESTS])
def test_extra_routing_tests_router_agrees(case):
    assert deterministic_supervisor_route(case["query"]) == case["expected_route"]
