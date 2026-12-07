"""Search visibility and ranking regression tests."""

import pytest
import site_audit

pytestmark = pytest.mark.ranking


class TestSearchVisibility:
    """Track position changes across target keywords."""

    def test_serp_positions(self, state, monkeypatch):
        """Exercise ranking aggregation without slow, rate-limited live searches."""
        target_result = ["https://rajanpaudel.dev/"]
        monkeypatch.setattr(
            site_audit, "_scrape_serp_google",
            lambda keyword, lang="en": target_result,
        )
        monkeypatch.setattr(site_audit, "_scrape_serp_bing", lambda keyword: target_result)
        monkeypatch.setattr(site_audit, "_scrape_serp_yahoo_jp", lambda keyword: target_result)
        monkeypatch.setattr(site_audit.time, "sleep", lambda seconds: None)

        history_start = len(state["rankings_history"])
        site_audit.task_serp_monitoring(state)
        new_entries = state["rankings_history"][history_start:]

        expected_count = 2 * (
            len(site_audit.TARGET_KEYWORDS_EN)
            + len(site_audit.TARGET_KEYWORDS_JP)
        )
        assert len(new_entries) == expected_count
        assert all(entry["position"] == 1 for entry in new_entries)

        state["last_run"]["serp_monitoring"] = __import__("time").time()

    def test_keyword_coverage(self, state):
        site_audit.task_keyword_explosion(state)
        state["last_run"]["keyword_explosion"] = __import__("time").time()

    def test_competitor_gap(self, state):
        site_audit.task_competitor_analysis(state)
        state["last_run"]["competitor_analysis"] = __import__("time").time()
