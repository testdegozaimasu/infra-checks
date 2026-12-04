"""Backlink profile and social signal validation."""

import pytest
import site_audit

pytestmark = pytest.mark.outreach


class TestBacklinkProfile:
    """Ensure referring domains and mentions are tracked."""

    def test_backlink_opportunities(self, state):
        site_audit.task_backlink_building(state)
        state["last_run"]["backlink_building"] = __import__("time").time()

    def test_entity_mentions(self, state):
        site_audit.task_entity_building(state)
        state["last_run"]["entity_building"] = __import__("time").time()

    def test_social_signals(self, state):
        site_audit.task_social_signals(state)
        state["last_run"]["social_signals"] = __import__("time").time()
