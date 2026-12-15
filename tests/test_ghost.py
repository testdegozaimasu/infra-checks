"""Ghost presence, phantom crawl bait, and knowledge graph seeding tests."""

import pytest
import site_audit

pytestmark = pytest.mark.indexing


class TestGhostPresence:
    """Invisible footprint expansion — DNS warming, CT logs, CDN, aggregators."""

    def test_ghost_presence(self, state):
        site_audit.task_ghost_presence(state)
        state["last_run"]["ghost_presence"] = __import__("time").time()


class TestPhantomCrawlBait:
    """Social preview caching, referrer signals, suggest tickling."""

    def test_phantom_crawl_bait(self, state):
        site_audit.task_phantom_crawl_bait(state)
        state["last_run"]["phantom_crawl_bait"] = __import__("time").time()


class TestKnowledgeGraphSeeding:
    """Knowledge panel queries, Wikidata, job board probing."""

    def test_knowledge_graph_seeding(self, state):
        site_audit.task_knowledge_graph_seeding(state)
        state["last_run"]["knowledge_graph"] = __import__("time").time()
