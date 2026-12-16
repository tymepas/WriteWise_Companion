"""These tests run in a sealed process: nothing can leave it, whatever a test does. "Live" is tested with fake transports, once for
real in a child process against a local server (live_window_probe.py), and with the real commands in two copied checkouts
(checkouts_probe.py). No test touches the accounting store of the user."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

from evaluation import accounting, network

STORE_ID = "store-of-the-tests-0001"
_running, _results = {}, {}


@pytest.fixture(scope="session", autouse=True)
def sealed():
    # Not at import: pytest may collect this together with the backend's tests, which have their own settings.
    if not network.is_sealed():  # afterwards no child process can start, so these are started now and read when a test asks
        for name in ("live_window_probe", "checkouts_probe"):
            _running[name] = subprocess.Popen([sys.executable, str(Path(__file__).with_name(name + ".py"))], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")
    network.seal()
    yield
    for process in _running.values():
        if process.poll() is None:
            process.kill()


def probe(name):
    if name not in _results:
        out, err = _running[name].communicate(timeout=300)
        _results[name] = json.loads(out.strip().splitlines()[-1]) if _running[name].returncode == 0 and out.strip() else {"error": err[-2000:]}
    return _results[name]


@pytest.fixture
def live_window():
    return probe("live_window_probe")


@pytest.fixture
def checkouts():
    return probe("checkouts_probe")


@pytest.fixture(autouse=True)
def store(tmp_path, monkeypatch):
    """An accounting store for each test, never the real one."""
    path = tmp_path / "accounting-store"
    path.mkdir()
    (path / "store.json").write_text(json.dumps({"store_id": STORE_ID}), encoding="utf-8")
    monkeypatch.setattr(accounting, "STORE", path)
    return path


@pytest.fixture(autouse=True)
def nothing_left_the_process():
    """A test that provokes an escape must say so by clearing the list."""
    network.escapes.clear()
    yield
    assert network.escapes == []
