"""Multi-engine indexing and submission tests."""

import pytest
import site_audit

pytestmark = pytest.mark.indexing


class TestMultiEngineIndexing:
    """Submit to all major search engines and IndexNow partners."""

    def test_multi_engine_submission(self, state):
        site_audit.task_multi_engine_index(state)
        state["last_run"]["multi_engine_index"] = __import__("time").time()
