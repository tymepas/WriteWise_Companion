"""Runs the unmodified application in this process, with every provider client replaced.

Three clients exist. The one of Writing Studio lives in server.py and was forgotten by the Phase 4E harness, which let a
request out. So the clients are not only listed here: the source is scanned before each run, and a module that gains network
code or a client nobody registered stops the run.
"""
import ast
import hashlib
import inspect
import logging
import os
import subprocess
import sys
from pathlib import Path

from evaluation import network
from evaluation.common import REPO, EvaluationError, file_digest
from evaluation.provider import EvaluationTransport

# module -> (attribute that holds the client, name used by the gate, client class it constructs)
CLIENTS = {"server": ("openai_client", "writing"), "openai_structured": ("_client", "structured"), "transcription_provider": ("_client", "transcription")}
# What the backend imports today, besides its own modules. Anything else has to be looked at before it is evaluated.
IMPORTS = {"re", "dataclasses", "typing", "json", "logging", "os", "time", "collections", "pathlib", "difflib", "ipaddress", "urllib.parse",
           "fastapi", "fastapi.responses", "fastapi.exceptions", "starlette.middleware.cors", "pydantic", "dotenv",
           # Security hardening (Phase 7): scheduling and hashing. Both can do more than that, so only the names in USES are accepted.
           "asyncio", "hashlib"}
# Modules of which only these names may be taken.
ONLY = {"dotenv": {"load_dotenv"}, "urllib.parse": {"urlsplit"}, "os": set(), "logging": set(), "asyncio": set(), "hashlib": set()}
MODULES = {"os", "sys", "subprocess", "socket", "importlib", "builtins", "ctypes", "shutil"}  # not to be reached through the names of other modules
ERRORS = {"APIConnectionError", "APIStatusError", "APITimeoutError", "AuthenticationError", "BadRequestError", "NotFoundError", "PermissionDeniedError", "RateLimitError",
          "UnprocessableEntityError"}
# Of these modules only these names may be used. asyncio can open connections and start processes; none of that is among them.
USES = {"openai": ERRORS, "os": {"environ"}, "asyncio": {"wait_for", "to_thread", "TimeoutError"}, "hashlib": {"sha256"}}
# The shared usage store (Phase 7) is the one backend module, besides the provider clients, that holds a network client. Its two
# imports are accepted in that file only. The evaluation never lets the client be built (_start), and the network seal is unchanged.
STORE_MODULE, STORE_IMPORTS, STORE_CLIENT = "usage_store", {"urllib.request", "urllib.error"}, "RedisRestStore"
PLACEHOLDER_KEY = "evaluation-placeholder-not-a-key"
NOWHERE = "https://provider.invalid/v1"  # .invalid never resolves (RFC 2606)

MODELS = {"writing": "gpt-5.6-terra", "conversation": "gpt-6.1-terra", "cleanup": "gpt-6-luna", "transcription": "gpt-transcribe"}


class UnguardedProviderPath(EvaluationError):
    pass


def scan(backend: Path) -> list:
    """Provider, network or process code outside the registered places. An empty list is the only acceptable answer. It lists what is
    allowed, not what is forbidden: new code of a kind nobody thought of is reported too."""
    found, own = [], {p.stem for p in backend.glob("*.py")}
    for path in sorted(backend.rglob("*.py")):
        relative = path.relative_to(backend)
        if relative.parts[0] in ("tests", "__pycache__", ".venv", "venv"):
            continue  # not importable from the application: "tests" is not among its own modules
        at = lambda node: f"{relative.as_posix()}:{node.lineno}"
        if len(relative.parts) > 1:
            found.append(f"{relative.as_posix()} lies in a sub-folder, which no backend module does today")
        tree, client = ast.parse(path.read_text(encoding="utf-8-sig")), CLIENTS.get(path.stem) and len(relative.parts) == 1
        constructed = 0
        # Where a name may stand: before a dot, as what is called, and in type annotations. Anywhere else it could be passed on under another name.
        plain = {id(n.value) for n in ast.walk(tree) if isinstance(n, ast.Attribute)} | {id(n.func) for n in ast.walk(tree) if isinstance(n, ast.Call)}
        hints = [h for n in ast.walk(tree) for h in (getattr(n, "annotation", None), getattr(n, "returns", None)) if h]
        plain |= {id(n) for h in hints for n in ast.walk(h)}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                found += [f"{at(node)} imports {a.name}" for a in node.names
                          if not (a.name in own or not a.asname and (a.name in IMPORTS - {"dotenv", "urllib.parse"} or a.name == "openai" and client
                                                                     or a.name in STORE_IMPORTS and relative.as_posix() == f"{STORE_MODULE}.py"))]
            elif isinstance(node, ast.ImportFrom):
                if node.module == "openai" and client and not node.level:
                    found += [f"{at(node)} imports {a.name} from openai" for a in node.names if a.name not in ERRORS | {"AsyncOpenAI"} or a.asname]
                elif node.level or node.module not in IMPORTS | own:
                    found.append(f"{at(node)} imports {node.module}")
                elif node.module in ONLY:
                    found += [f"{at(node)} imports {a.name} from {node.module}" for a in node.names if a.name not in ONLY[node.module] or a.asname]
                else:
                    found += [f"{at(node)} imports {a.name} from {node.module}" for a in node.names if a.name in MODULES]
            elif isinstance(node, ast.Attribute) and node.attr in MODULES:
                found.append(f"{at(node)} reaches {node.attr} through another module")
            elif isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.attr not in USES.get(node.value.id, {node.attr}):
                found.append(f"{at(node)} uses {node.value.id}.{node.attr}")
            elif isinstance(node, ast.Call):
                called = node.func.attr if isinstance(node.func, ast.Attribute) else node.func.id if isinstance(node.func, ast.Name) else ""
                constructed += called.endswith("OpenAI")
                if called in ("__import__", "import_module", "exec", "eval", "compile") and isinstance(node.func, ast.Name):
                    found.append(f"{at(node)} loads code dynamically ({called})")
                other = {k.arg for k in node.keywords} & {"base_url", "http_client", "default_headers", "default_query", "extra_headers", "extra_body", "extra_query", "transport", "organization", "project"}
                if called in ("with_options", "copy", "AsyncOpenAI") and any(k.arg is None for k in node.keywords):
                    found.append(f"{at(node)} passes settings to {called} that cannot be read here")
                if other:
                    found.append(f"{at(node)} passes {', '.join(sorted(other))} to {called}")
            elif isinstance(node, ast.Name) and node.id in ("AsyncOpenAI", "openai", "os") and (id(node) not in plain or node.id == "AsyncOpenAI" and not client):
                found.append(f"{at(node)} passes {node.id} on")
        if constructed != (1 if client else 0):
            found.append(f"{relative.as_posix()} constructs {constructed} provider client(s); {1 if client else 0} is registered")
    return found


def code_fingerprint(backend: Path) -> dict:
    """What identifies the evaluated code: every file of the backend that is not a test, a cache or a secret."""
    skip = {"tests", "__pycache__", ".venv", "venv", ".pytest_cache"}
    files = {p.relative_to(backend).as_posix(): file_digest(p) for p in sorted(backend.rglob("*"))
             if p.is_file() and p.relative_to(backend).parts[0] not in skip and "__pycache__" not in p.parts and not (p.name.startswith(".env") and p.name != ".env.example")}
    return {"backend_sha256": hashlib.sha256(repr(sorted(files.items())).encode()).hexdigest(), "files": {k: v[:16] for k, v in files.items() if k.endswith(".py")}}


def identity(backend: Path) -> dict:
    """What an authorisation is bound to besides its plan: the backend, this framework, and the packages that write the request."""
    from importlib.metadata import version
    framework = sorted((p.name, file_digest(p)) for p in (REPO / "evaluation").glob("*.py"))
    return {"backend_sha256": code_fingerprint(backend)["backend_sha256"], "framework_sha256": hashlib.sha256(repr(framework).encode()).hexdigest(),
            "packages": {name: version(name) for name in ("openai", "httpx2", "pydantic", "fastapi", "python-dotenv")}}


def commit(backend=None) -> str:
    """Asked before the process is sealed: afterwards no child process can start."""
    if backend and Path(backend).resolve() != REPO / "backend":
        # A copied folder carries no proof of its commit. The digests in the report identify it.
        return f"separate copy: {Path(backend).resolve().name}"
    try:
        run = lambda *a: subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True, timeout=20).stdout.strip()
        return run("rev-parse", "HEAD") + (" + uncommitted backend changes" if run("status", "--porcelain", "--", "backend") else "")
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def environment(live_key=None, live=False) -> dict:
    """Every setting the application reads."""
    return {"OPENAI_API_KEY": live_key or PLACEHOLDER_KEY, "OPENAI_BASE_URL": "https://api.openai.com/v1" if live else NOWHERE,
            "OPENAI_MODEL": MODELS["writing"], "OPENAI_CONVERSATION_MODEL": MODELS["conversation"], "OPENAI_CONVERSATION_REASONING_EFFORT": "low",
            "OPENAI_DICTATION_CLEANUP_MODEL": MODELS["cleanup"], "OPENAI_TRANSCRIPTION_MODEL": MODELS["transcription"],
            "CONVERSATION_STUDIO_MOCK": "0", "DICTATION_ENABLED": "1", "DICTATION_MOCK": "0", "DICTATION_CLEANUP_ENABLED": "1", "DICTATION_ALLOW_REMOTE": "0",
            "CORS_ORIGINS": "http://localhost:3000"}


# Removed, not emptied: the SDK turns an empty organisation into a header, and reads more settings than the application does,
# among them one for extra headers that could carry another key.
FOREIGN = ("OPENAI_", "ANTHROPIC_", "AZURE_OPENAI_", "DICTATION_", "CONVERSATION_", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY", "SSLKEYLOGFILE", "SSL_CERT_", "VERCEL",
           # The usage limits and their store (Phase 7): an evaluation runs without them, so none of a caller's settings may reach them.
           "GUARD_", "UPSTASH_", "KV_", "WRITEWISE_")


class Application:
    """with Application(gate) as app: status, body = await app.post(path, json). Restores everything it touched."""

    def __init__(self, gate, *, backend=None, live_key=None, limits=None):
        self.gate, self.backend, self.live_key, self.limits = gate, Path(backend or REPO / "backend").resolve(), live_key, limits or {}
        self._undo = []

    def __enter__(self):
        problems = scan(self.backend)
        if problems:
            raise UnguardedProviderPath("Provider or network code that the evaluation does not control: " + "; ".join(problems))
        if self.gate.mode != "live":
            network.seal()
        try:
            self._start()
        except BaseException:
            self.__exit__()
            raise
        return self

    def _set(self, holder, name, value):
        self._undo.append((holder, name, getattr(holder, name)))
        setattr(holder, name, value)

    def _start(self):
        import dotenv
        # server.py loads backend/.env when it is imported. Here it must not: the file holds the real key.
        self._set(dotenv, "load_dotenv", lambda *a, **k: False)
        before = dict(os.environ)
        self._undo.append((None, None, before))
        for name in before:
            if name.upper().startswith(FOREIGN):
                del os.environ[name]
        os.environ.update(environment(self.live_key, live=self.gate.mode == "live"))
        loaded = sys.modules.get("server")
        if loaded and Path(loaded.__file__).resolve().parent != self.backend:
            raise EvaluationError("Another version of the application is already loaded. Use one process per version.")
        if str(self.backend) not in sys.path:
            sys.path.insert(0, str(self.backend))
        import httpx2
        import openai

        import conversation_studio
        import dictation
        import openai_structured
        import server
        import transcript_cleanup
        import transcription_provider
        self.server, self.conversation, self.cleanup = server, conversation_studio, transcript_cleanup
        self._set(server, "OPENAI_MODEL", MODELS["writing"])  # read at import, so set again in case it was loaded before
        modules = {"server": server, "openai_structured": openai_structured, "transcription_provider": transcription_provider}
        for module, (attribute, name) in CLIENTS.items():
            self._set(modules[module], attribute, openai.AsyncOpenAI(
                api_key=os.environ["OPENAI_API_KEY"], base_url=os.environ["OPENAI_BASE_URL"], max_retries=0, timeout=server.OPENAI_TIMEOUT_SECONDS,
                http_client=httpx2.AsyncClient(transport=EvaluationTransport(self.gate, name), trust_env=False)))
        # Evaluation overrides, in this process only: no retries, and the output limits of a live plan.
        self._set(conversation_studio, "MAX_RETRIES", 0)
        self._set(dictation, "_usage", {"transcriptions": 0, "cleanups": 0})
        for module, operation in ((server, "writing"), (conversation_studio, "conversation"), (transcript_cleanup, "cleanup")):
            if operation in self.limits:
                self._set(module, "MAX_OUTPUT_TOKENS", self.limits[operation])
        self._set(server.logger, "disabled", True)
        self._set(logging.getLogger("httpx2"), "disabled", True)
        for module in (openai_structured, conversation_studio, transcript_cleanup, dictation, transcription_provider):
            self._set(module.logger, "disabled", True)
        store = sys.modules.get(STORE_MODULE)
        if store is not None and Path(store.__file__).resolve().parent == self.backend:
            guard = sys.modules["usage_guard"]
            if guard.store_settings() is not None or guard.deployed():
                raise UnguardedProviderPath("The shared usage store is configured, or the server counts as deployed: an evaluation runs without either.")

            def never_built(*_, **__):
                raise UnguardedProviderPath("The shared usage store is never built during an evaluation.")
            self._set(store, STORE_CLIENT, never_built)
            self._set(store, "_cached", None)
            for name in (STORE_MODULE, "usage_guard", "request_security"):
                self._set(logging.getLogger(name), "disabled", True)
        strangers = [f"{n}.{a}" for n, m in list(sys.modules.items()) if getattr(m, "__file__", None) and Path(m.__file__).resolve().parent == self.backend
                     for a, v in vars(m).items() if isinstance(v, (openai.OpenAI, openai.AsyncOpenAI)) and (n not in CLIENTS or CLIENTS[n][0] != a)]
        if strangers:
            raise UnguardedProviderPath("Provider clients nobody registered: " + ", ".join(strangers))
        self._http = httpx2.AsyncClient(transport=httpx2.ASGITransport(app=server.app, client=("127.0.0.1", 50000)), base_url="http://127.0.0.1:8001",
                                        timeout=None, trust_env=False)

    def __exit__(self, *_):
        while self._undo:
            holder, name, value = self._undo.pop()
            if holder is not None:
                setattr(holder, name, value)
                continue
            for name in set(os.environ) - set(value):
                del os.environ[name]
            os.environ.update(value)

    def prompts(self) -> str:
        """Digest of what the model is told: the fixed prompts and the code that assembles the rest."""
        import prompt_mode
        parts = [self.conversation.SYSTEM_PROMPT, repr(self.conversation.INITIAL_SCHEMA), repr(self.conversation.REFINEMENT_SCHEMA), self.cleanup.SYSTEM_PROMPT, repr(self.cleanup.SCHEMA),
                 self.server.SYSTEM_MESSAGE, prompt_mode.SYSTEM_MESSAGE, repr((self.server.TONES, self.server.REWRITE_GOALS, self.server.PARAPHRASE_STYLES)),
                 *(inspect.getsource(f) for f in (self.conversation.build_user_content, self.cleanup.build_user_content, self.server.build_mode_task, self.server.build_prompt, prompt_mode.build_prompt))]
        return hashlib.sha256("\0".join(parts).encode("utf-8")).hexdigest()[:16]

    async def post(self, path, body):
        before = len(network.escapes)
        response = await self._http.post(path, json=body)
        if len(network.escapes) > before:
            self.gate.stopped = self.gate.stopped or "network escape"
            raise network.NetworkDenied("The application tried to reach the network outside the evaluation: " + "; ".join(network.escapes[before:]))
        if self.gate.stopped:
            raise EvaluationError(f"Run stopped: {self.gate.stopped}")
        return response.status_code, response.json()
