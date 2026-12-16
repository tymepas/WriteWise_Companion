"""These tests run in a sealed process: nothing can leave it, whatever a test does. "Live" is tested with fake transports, and once
for real in a child process against a local server (live_window_probe.py)."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

from evaluation import network

_probe = {}


@pytest.fixture(scope="session", autouse=True)
def sealed():
    # Not at import: pytest may collect this together with the backend's tests, which have their own settings.
    if not network.is_sealed():  # afterwards no child process can start
        done = subprocess.run([sys.executable, str(Path(__file__).with_name("live_window_probe.py"))], capture_output=True, text=True, timeout=120)
        _probe.update(json.loads(done.stdout.splitlines()[-1]) if done.returncode == 0 and done.stdout else {"error": done.stderr[-2000:]})
    network.seal()


@pytest.fixture
def live_window():
    return _probe


@pytest.fixture(autouse=True)
def nothing_left_the_process():
    """A test that provokes an escape must say so by clearing the list."""
    network.escapes.clear()
    yield
    assert network.escapes == []
