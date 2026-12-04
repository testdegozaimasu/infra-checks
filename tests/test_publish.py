"""Directory listings and content syndication checks."""

import pytest
import site_audit

pytestmark = pytest.mark.publish


class TestListingSync:
    """Verify profile presence across directories and platforms."""

    def test_directory_submissions(self, state):
        site_audit.task_directory_submit(state)
        state["last_run"]["directory_submit"] = __import__("time").time()

    def test_content_distribution(self, state):
        site_audit.task_content_distribution(state)
        state["last_run"]["content_distribution"] = __import__("time").time()

    def test_ai_crawler_access(self, state):
        site_audit.task_ai_seo(state)
        state["last_run"]["ai_seo"] = __import__("time").time()
