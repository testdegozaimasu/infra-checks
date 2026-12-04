"""Japanese locale and regional search validation."""

import pytest
import site_audit

pytestmark = pytest.mark.i18n


class TestJapaneseLocale:
    """Verify JP platform presence and regional search coverage."""

    def test_jp_platform_presence(self, state):
        site_audit.task_japanese_domination(state)
        state["last_run"]["japanese_domination"] = __import__("time").time()
