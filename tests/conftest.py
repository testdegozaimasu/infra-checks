"""Shared fixtures for site audit tests."""

import os
import sys
import time
import random
import pytest

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import site_audit


@pytest.fixture(scope="session", autouse=True)
def _init_workspace():
    """Ensure data and log directories exist before any test runs."""
    site_audit.DATA_DIR.mkdir(exist_ok=True)
    site_audit.LOG_DIR.mkdir(exist_ok=True)


@pytest.fixture(scope="session", autouse=True)
def _rate_limit_guard():
    """Stagger test session start to respect upstream rate limits."""
    delay = random.randint(30, 480)
    site_audit.log(f"  Rate-limit guard: waiting {delay}s before first probe")
    time.sleep(delay)
    yield
    site_audit.log("  Session teardown complete")


@pytest.fixture(scope="session")
def state():
    """Load persisted audit state; save on teardown."""
    s = site_audit.load_state()
    yield s
    site_audit.save_state(s)


@pytest.fixture(autouse=True)
def _task_cooldown():
    """Small pause between individual probes to avoid burst traffic."""
    yield
    time.sleep(random.uniform(2, 6))
