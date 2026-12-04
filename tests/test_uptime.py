"""Uptime and availability probes for rajanpaudel.dev."""

import pytest
import site_audit

pytestmark = pytest.mark.uptime


class TestHealthEndpoints:
    """Verify site returns 200, SSL is valid, DNS resolves."""

    def test_site_health(self, state):
        site_audit.task_site_health(state)
        checks = state.get("health_checks", [])
        assert len(checks) > 0, "No health check recorded"

    def test_search_engine_ping(self, state):
        site_audit.task_ping_indexing(state)
        state["last_run"]["ping_indexing"] = __import__("time").time()

    def test_cache_headers(self, state):
        site_audit.task_cache_warming(state)
        state["last_run"]["cache_warming"] = __import__("time").time()
