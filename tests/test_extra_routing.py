import pytest

from src.hardened_support.learner_extensions import (
    EXTRA_ROUTING_TESTS,
    deterministic_supervisor_route,
)


@pytest.mark.parametrize("case", EXTRA_ROUTING_TESTS, ids=[c["query"][:40] for c in EXTRA_ROUTING_TESTS])
def test_extra_routing(case):
    assert deterministic_supervisor_route(case["query"]) == case["expected_route"]
