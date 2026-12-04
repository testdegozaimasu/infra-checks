"""Search visibility and ranking regression tests."""

import pytest
import site_audit

pytestmark = pytest.mark.ranking


class TestSearchVisibility:
    """Track position changes across target keywords."""

    def test_serp_positions(self, state):
        site_audit.task_serp_monitoring(state)
        state["last_run"]["serp_monitoring"] = __import__("time").time()

    def test_keyword_coverage(self, state):
        site_audit.task_keyword_explosion(state)
        state["last_run"]["keyword_explosion"] = __import__("time").time()

    def test_competitor_gap(self, state):
        site_audit.task_competitor_analysis(state)
        state["last_run"]["competitor_analysis"] = __import__("time").time()
