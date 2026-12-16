"""Phase 5A gate, part 1: a free run cannot reach a provider, and no single guard carries that alone."""
import asyncio
import multiprocessing
import os
import socket
import subprocess
import sys
import urllib.error
import urllib.request
from concurrent.futures import ProcessPoolExecutor

import httpx
import httpx2
import openai
import pytest

from evaluation import application, network
from evaluation.application import Application, UnguardedProviderPath, scan
from evaluation.common import REPO, EvaluationError
from evaluation.provider import Gate

WRITE = {"mode": "grammar", "input": "x"}
TURN = {"received_message": "Hi", "intent": "Say hi"}
CLIP = b"\x1aE\xdf\xa3" + b"0" * 2000
REAL = "https://api.openai.com/v1"
NETWORK_ERRORS = (network.NetworkDenied, openai.APIConnectionError)


def run(coroutine):
    return asyncio.run(coroutine)


def caught():
    """The refused attempts of this test. Reading them is the statement that they were expected."""
    found = list(network.escapes)
    network.escapes.clear()
    return found


# ---------- The Phase 4E incident ----------

def test_phase_4e_incident_writing_studio_client_that_the_harness_forgot():
    """On 16 December 2026 a free self-test replaced the shared client but not the one in server.py. Writing Studio then built
    its own and one request reached OpenAI. The same situation, with a plausible key and the real address: it fails here,
    before a name is looked up, and the run ends."""
    async def incident():
        gate = Gate("mock")
        with Application(gate) as app:
            app.server.openai_client = None  # the forgotten client
            os.environ.update(OPENAI_API_KEY="sk-looks-real", OPENAI_BASE_URL=REAL)
            gate.expect("incident", 1, "writing", [{"output": "never used"}])
            with pytest.raises(network.NetworkDenied):
                await app.post("/api/generate", WRITE)
            assert gate.simulated == 0 and gate.stopped
            with pytest.raises(Exception, match="stopped"):
                gate.expect("next", 1, "writing", [{}])
            app.server.openai_client = None
    run(incident())
    attempts = caught()
    assert attempts and all("api.openai.com" in a and "default HTTP transport" in a for a in attempts)


@pytest.mark.parametrize("off", ["transports", "audit"])
@pytest.mark.parametrize("path, module, attribute, request_", [
    ("/api/generate", "server", "openai_client", WRITE), ("/api/conversation/turn", "openai_structured", "_client", TURN),
    ("/api/dictation/cleanup", "openai_structured", "_client", {"transcript": "um hello"}),
    ("/api/dictation/transcribe", "transcription_provider", "_client", CLIP)])
def test_each_feature_is_stopped_with_its_client_missing_and_one_more_layer_switched_off(off, path, module, attribute, request_):
    async def attempt():
        gate = Gate("mock")
        with Application(gate) as app:
            sys.modules[module].__dict__[attribute] = None
            os.environ.update(OPENAI_API_KEY="sk-looks-real", OPENAI_BASE_URL=REAL)
            with network.one_layer_off(off), pytest.raises(network.NetworkDenied):
                if isinstance(request_, bytes):
                    r = await app._http.post(path, content=request_, headers={"content-type": "audio/webm;codecs=opus"})
                    assert r.status_code in (500, 503)
                    raise network.NetworkDenied("the user sees an error")
                await app.post(path, request_)
            sys.modules[module].__dict__[attribute] = None
    run(attempt())
    assert any(("DNS lookup" if off == "transports" else "default HTTP transport") in a for a in caught())


def test_both_layers_cannot_be_switched_off_together():
    with network.one_layer_off("audit"), pytest.raises(ValueError):
        with network.one_layer_off("transports"):
            pass


# ---------- Everything else that could reach a network ----------

def attempts():
    yield "openai", lambda: openai.OpenAI(api_key="x", base_url=REAL, max_retries=0).models.list()
    yield "httpx", lambda: httpx.get("https://example.com")
    yield "httpx2", lambda: httpx2.get("https://example.com")
    yield "urllib", lambda: urllib.request.urlopen("https://example.com", timeout=1)
    yield "requests", lambda: __import__("requests").get("https://example.com", timeout=1)
    yield "socket by name", lambda: socket.create_connection(("example.com", 443), 1)
    yield "socket by address", lambda: socket.socket().connect(("192.0.2.1", 443))
    yield "loopback proxy", lambda: socket.socket().connect(("127.0.0.1", 8080))
    yield "datagram", lambda: socket.socket(socket.AF_INET, socket.SOCK_DGRAM).sendto(b"x", ("192.0.2.1", 53))
    yield "child process", lambda: subprocess.run(["curl", "https://example.com"])
    yield "shell", lambda: os.system("curl https://example.com")
    yield "spawn", lambda: os.spawnl(os.P_NOWAIT, sys.executable, "python", "-c", "0")
    yield "multiprocessing", lambda: multiprocessing.get_context("spawn").Process(target=print).start()
    yield "process pool", lambda: ProcessPoolExecutor(1).submit(print).result(5)
    if os.name == "nt":
        yield "network share", lambda: open(r"\\192.0.2.1\share\x")
        yield "network folder", lambda: os.listdir("//192.0.2.1/share")
        yield "share in bytes", lambda: open(b"\\\\192.0.2.1\\share\\x")
        yield "share in long form", lambda: open("\\\\?\\UNC\\192.0.2.1\\share\\x")
        yield "share of the device form", lambda: open("//./unc/192.0.2.1/share/x")
        yield "share through the object manager", lambda: open("\\\\?\\GLOBALROOT\\Device\\Mup\\192.0.2.1\\share\\x")
        yield "folder on a share", lambda: os.mkdir("//192.0.2.1/share/x")
        yield "startfile", lambda: os.startfile("https://example.com")


@pytest.mark.parametrize("name, attempt", list(attempts()), ids=lambda v: v if isinstance(v, str) else "")
def test_no_way_out(name, attempt):
    with pytest.raises(Exception) as e:
        attempt()
    assert isinstance(e.value, NETWORK_ERRORS + (urllib.error.URLError,)) or "Blocked by the evaluation framework" in repr(e.value)
    assert caught()


@pytest.mark.parametrize("address", ["192.0.2.1", "example.com", "127.0.0.1"])
def test_no_way_out_through_asyncio(address):
    """Windows connects through an interface that raises no audit event, so it has a guard of its own."""
    async def attempt():
        await asyncio.wait_for(asyncio.open_connection(address, 443), 2)
    with pytest.raises(network.NetworkDenied):
        run(attempt())
    assert caught()


def test_the_numeric_address_path_of_asyncio_is_guarded_by_itself():
    async def attempt():
        loop, s = asyncio.get_running_loop(), socket.socket()
        s.setblocking(False)
        try:
            await loop.sock_connect(s, ("192.0.2.1", 443))
        finally:
            s.close()
    with pytest.raises(network.NetworkDenied):
        run(attempt())
    assert caught()


def test_a_sub_interpreter_cannot_start():
    interpreters = pytest.importorskip("_xxsubinterpreters")
    with pytest.raises(network.NetworkDenied):
        interpreters.create()
    assert caught()


def test_datagrams_through_asyncio_are_refused_and_listed():
    async def attempt():
        transport, _ = await asyncio.get_running_loop().create_datagram_endpoint(asyncio.DatagramProtocol, family=socket.AF_INET, local_addr=None)
        transport.sendto(b"x", ("192.0.2.1", 53))
        await asyncio.sleep(0.05)
    with pytest.raises(Exception):
        run(attempt())
        raise network.NetworkDenied("refused inside the event loop")
    assert caught()


def test_reloading_the_guard_does_not_open_it():
    import importlib
    importlib.reload(network)
    assert network.is_sealed()
    with pytest.raises(ConnectionError):
        socket.create_connection(("192.0.2.1", 443), 1)
    assert caught()


def test_the_exception_for_socketpair_is_for_loopback_and_the_real_function_only():
    source = "def socketpair(address):\n    socket.socket().connect(address)"

    def named_like_it(file):
        space = {"socket": socket, "__name__": "socket"}
        exec(compile(source, file, "exec"), space)
        return space["socketpair"]
    with pytest.raises(network.NetworkDenied):
        named_like_it("elsewhere.py")(("127.0.0.1", 9))
    with pytest.raises(network.NetworkDenied):
        named_like_it(socket.__file__)(("192.0.2.1", 443))
    assert len(caught()) == 2


def test_a_free_process_stays_free():
    with pytest.raises(network.NetworkDenied):
        network.prepare_live()
    with pytest.raises(network.NetworkDenied):
        with network.dispatch_window(object()):
            pass


# ---------- New provider code ----------

def test_the_application_has_only_the_registered_provider_paths():
    assert scan(REPO / "backend") == []


@pytest.mark.parametrize("name, source", [
    ("new_feature.py", "import openai\nclient = openai.AsyncOpenAI()"), ("server.py", "from openai import AsyncOpenAI\na = AsyncOpenAI()\nb = AsyncOpenAI()"),
    ("server.py", "import openai"), ("judge.py", "import anthropic"), ("fetch.py", "import httpx"), ("fetch.py", "from urllib.request import urlopen"),
    ("tricky.py", "m = __import__('open' + 'ai')"), ("f.py", "from urllib import request"), ("f.py", "import concurrent.futures"), ("f.py", "import os\nos.system('x')"), ("f.py", "import imaplib"),
    ("f.py", "import langchain_openai"), ("f.py", "import groq"), ("f.py", "import runpy"), ("f.py", "import sys"), ("f.py", "import logging\nlogging.os.system('x')"), ("f.py", "from pathlib import os as o"), ("f.py", "from os import system"), ("f.py", "import os as o"), ("f.py", "import os\ngetattr(os, 'sys' + 'tem')('x')"), ("f.py", "from logging import handlers"),
    ("f.py", "import urllib.parse"), ("f.py", "from dotenv import dotenv_values"), ("f.py", "from dotenv import load_dotenv as x"), ("server.py", "from openai import AsyncOpenAI\nC = AsyncOpenAI\nC()\nAsyncOpenAI()"),
    ("server.py", "from openai import AsyncOpenAI\nc = AsyncOpenAI()\nc.with_options(**{'base_url': 'x'})"), ("f.py", "from tests import openai_fakes"), ("f.py", "from . import x"),
    ("server.py", "import openai\nopenai.OpenAI()\nopenai.responses.create()"), ("server.py", "from openai import OpenAI as C\nC()"), ("server.py", "import openai\nopenai.Client()"),
    ("server.py", "from openai import AsyncOpenAI\nc = AsyncOpenAI()\nc.with_options(base_url='x')"), ("server.py", "from openai import AsyncOpenAI\nAsyncOpenAI(http_client=1)"), ("tricky.py", "import importlib"), ("nested/helper.py", "import requests"), ("nested/server.py", "import openai\nopenai.OpenAI()")])
def test_an_unregistered_provider_path_is_found(tmp_path, name, source):
    path = tmp_path / name
    path.parent.mkdir(exist_ok=True)
    path.write_text(source, encoding="utf-8")
    assert scan(tmp_path)
    with pytest.raises(UnguardedProviderPath):
        Application(Gate("mock"), backend=tmp_path).__enter__()


def test_a_client_that_appears_at_runtime_is_found():
    with Application(Gate("mock")) as app:
        app.server.second_client = openai.AsyncOpenAI(api_key="x")
        try:
            with pytest.raises(UnguardedProviderPath, match="second_client"):
                Application(Gate("mock")).__enter__()
        finally:
            del app.server.second_client


# ---------- Credentials and defaults ----------

_opened = []
sys.addaudithook(lambda event, args: _opened.append(str(args[0])) if event == "open" else None)


def test_no_real_key_is_needed_or_read():
    """backend/.env holds the real key. server.py loads it when it is imported; here it must not even be opened."""
    sys.modules.pop("server", None)
    _opened.clear()
    with Application(Gate("mock")) as app:
        assert app.server.openai_client.api_key == application.PLACEHOLDER_KEY
        assert str(app.server.openai_client.base_url).startswith(application.NOWHERE)
        assert app.server.openai_client._client._trust_env is False
    assert any(name.endswith("server.py") or name.endswith(".pyc") for name in _opened)  # the watch works
    assert not [name for name in _opened if name.replace("\\", "/").endswith("/.env")]


def test_a_free_process_cannot_open_the_file_with_the_real_key(tmp_path):
    secret = REPO / "backend" / ".env"
    names = [secret, str(REPO / "backend" / "tests" / ".." / ".env")]
    if os.name == "nt" and secret.exists():
        names += [REPO / "backend" / ".ENV", f"\\\\?\\{secret}", f"{secret}.", f"{secret}::$DATA"]
    for name in names:
        with pytest.raises(network.NetworkDenied, match="real key"):
            open(name)
    assert len(caught()) == len(names)
    (tmp_path / ".env").write_text("x", encoding="utf-8")  # any other file of that name is an ordinary file
    if os.name == "nt":
        assert open(f"\\\\?\\{tmp_path / '.env'}", encoding="utf-8").read() == "x"


def test_settings_of_the_developer_stay_out_and_come_back(monkeypatch):
    """The SDK reads more settings than the application, among them extra headers that could carry another key."""
    foreign = {"OPENAI_CUSTOM_HEADERS": "Authorization: Bearer other", "OPENAI_ORG_ID": "org", "OPENAI_PROJECT_ID": "proj", "OPENAI_ADMIN_KEY": "x", "HTTPS_PROXY": "http://127.0.0.1:1",
               "OPENAI_API_KEY": "mine", "DICTATION_MAX_CLEANUPS": "1"}
    for name, value in foreign.items():
        monkeypatch.setenv(name, value)
    with Application(Gate("mock")):
        assert not (set(foreign) - {"OPENAI_API_KEY"}) & set(os.environ) and os.environ["OPENAI_API_KEY"] == application.PLACEHOLDER_KEY
    assert {name: os.environ.get(name) for name in foreign} == foreign


def test_the_identity_covers_everything_that_writes_the_request(tmp_path):
    (tmp_path / "server.py").write_text("a = 1", encoding="utf-8")
    seen = {application.code_fingerprint(tmp_path)["backend_sha256"]}
    for name in ("other.py", "prompts.json", "sub/module.py"):
        (tmp_path / name).parent.mkdir(exist_ok=True)
        (tmp_path / name).write_text("x", encoding="utf-8")
        seen.add(application.code_fingerprint(tmp_path)["backend_sha256"])
    assert len(seen) == 4
    for name in (".env", "tests/test_x.py"):  # a secret or a test changes nothing
        (tmp_path / name).parent.mkdir(exist_ok=True)
        (tmp_path / name).write_text("x", encoding="utf-8")
    assert application.code_fingerprint(tmp_path)["backend_sha256"] in seen
    assert set(application.identity(tmp_path)) == {"backend_sha256", "framework_sha256", "packages"}


def test_runtime_defaults_come_back():
    with Application(Gate("mock"), limits={"writing": 111, "conversation": 222, "cleanup": 333}) as app:
        server, studio, cleanup = app.server, app.conversation, app.cleanup
        assert (server.MAX_OUTPUT_TOKENS, studio.MAX_OUTPUT_TOKENS, cleanup.MAX_OUTPUT_TOKENS, studio.MAX_RETRIES) == (111, 222, 333, 0)
    assert (server.MAX_OUTPUT_TOKENS, studio.MAX_OUTPUT_TOKENS, cleanup.MAX_OUTPUT_TOKENS) == (6000, 8000, 6000)
    assert (server.OPENAI_MAX_RETRIES, studio.MAX_RETRIES, cleanup.MAX_RETRIES) == (1, 1, 0)


def test_the_models_are_the_ones_of_the_application():
    """The evaluation names its models itself, so this compares them with what the repository documents and defaults to."""
    template = (REPO / "backend" / ".env.example").read_text(encoding="utf-8")
    server = (REPO / "backend" / "server.py").read_text(encoding="utf-8")
    assert f'or "{application.MODELS["writing"]}"' in server and f"OPENAI_MODEL={application.MODELS['writing']}" in template
    for setting, feature in (("OPENAI_CONVERSATION_MODEL", "conversation"), ("OPENAI_DICTATION_CLEANUP_MODEL", "cleanup"), ("OPENAI_TRANSCRIPTION_MODEL", "transcription")):
        assert f"{setting}={application.MODELS[feature]}" in template


def test_the_application_never_imports_the_evaluation():
    for path in [*(REPO / "backend").glob("*.py"), *(REPO / "api").glob("*.py")]:
        assert "evaluation." not in path.read_text(encoding="utf-8").replace("evaluation.personalization", "").replace("evaluation.suggestion", ""), path.name


def test_the_owners_answer_key_stays_closed():
    from evaluation.common import load_json
    with pytest.raises(EvaluationError, match="answer key"):
        load_json(REPO / "docs" / "phase-4-evaluation" / "blind-review-key.json")
