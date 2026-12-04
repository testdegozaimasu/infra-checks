"""Structured data and rich preview validation."""

import pytest
import site_audit

pytestmark = pytest.mark.validation


class TestSiteValidation:
    """Verify structured data, previews, and link integrity."""

    def test_structured_data(self, state):
        site_audit.task_structured_data(state)
        state["last_run"]["structured_data"] = __import__("time").time()

    def test_broken_links(self, state):
        site_audit.task_broken_links(state)
        state["last_run"]["broken_links"] = __import__("time").time()

    def test_rich_preview(self, state):
        site_audit.task_rich_preview(state)
        state["last_run"]["rich_preview"] = __import__("time").time()

    def test_security_headers(self, state):
        site_audit.task_security_headers(state)
        state["last_run"]["security_headers"] = __import__("time").time()
