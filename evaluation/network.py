"""Keeps a free run off the network. Four layers; none of them relies on the others (tests/test_network.py
switches each one off in turn).

1. Environment  (application.py): no real key is loaded, the base URL is an unresolvable ".invalid" host, proxies are cleared.
2. Known clients (application.py): every registered provider client is replaced by one on the evaluation transport.
3. HTTP classes (here): the default transports of httpx and httpx2 refuse every request, so a client nobody registered fails too.
4. Process      (here): a Python audit hook refuses DNS lookups, socket connections, datagrams, child processes and sub-interpreters.

What this is not: operating-system isolation. Layer 4 sees what goes through CPython's own socket, asyncio and process
code. A native extension with its own network code would pass it; layer 3 and the source scan in application.py are the
defence there. No such extension is installed.

The seal cannot be undone within a process. A process that has done anything free stays free.
"""
import os
import socket
import sys
import threading
from contextlib import contextmanager


class NetworkDenied(ConnectionError):
    """Something tried to leave the process."""


LIVE_HOST, LIVE_PORT = "api.openai.com", 443
# Kept outside this module, so that reloading it does not break the seal.
_state = sys.__dict__.setdefault("_writewise_evaluation_network", {
    "sealed": False, "hooked": False, "live": False, "audit": True, "transports": True, "escapes": [],
    "window": None})  # while one live request is under way: its transport, thread and the addresses of the provider
escapes = _state["escapes"]  # every refused attempt, in order: a run with one entry is not a valid run

_DNS = {"socket.getaddrinfo", "socket.gethostbyname", "socket.gethostbyname_ex", "socket.gethostbyaddr", "socket.getnameinfo"}
_SEND = {"socket.connect", "socket.sendto", "socket.sendmsg"}
# multiprocessing starts its children through _winapi on Windows, past subprocess. A child or a sub-interpreter has no hook of its own.
_CHILD = {"subprocess.Popen", "os.system", "os.exec", "os.posix_spawn", "os.spawn", "os.startfile", "os.fork", "os.forkpty", "pty.spawn",
          "_winapi.CreateProcess", "cpython.PyInterpreterState_New"}
# Windows reaches other computers through file names like \\\\host\\share. Only a partial guard: os.stat and os.path.exists raise no event.
_FILES = {"open", "os.listdir", "os.scandir", "os.mkdir", "os.remove", "os.rename", "os.rmdir"}
_SECRET = os.path.normcase(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend", ".env"))


def _refuse(what: str):
    escapes.append(what)
    raise NetworkDenied(f"Blocked by the evaluation framework: {what}")


def _from_socketpair(address) -> bool:
    """asyncio on Windows wakes itself through a pair of connected loopback sockets. That is the only connection allowed."""
    if not (isinstance(address, tuple) and address[0] in ("127.0.0.1", "::1")):
        return False
    frame = sys._getframe(2)
    while frame is not None:
        if frame.f_code.co_name in ("socketpair", "_fallback_socketpair") and frame.f_code.co_filename == socket.__file__:
            return True
        frame = frame.f_back
    return False


def _guarding() -> bool:
    return _state["audit"] and (_state["sealed"] or _state["live"])


def _to_the_provider(address) -> bool:
    """A connection of the request that is under way: its own thread, an address the provider's name resolved to, the right port."""
    window = _state["window"]
    return bool(window) and isinstance(address, tuple) and len(address) >= 2 and address[1] == LIVE_PORT \
        and address[0] in window["addresses"] and threading.get_ident() == window["thread"]


def _audit(event, args):
    if not _guarding():
        return
    if event in _DNS:
        if not (_state["window"] and event == "socket.getaddrinfo" and args and args[0] in (LIVE_HOST, LIVE_HOST.encode())):
            _refuse(f"DNS lookup ({args[0] if args else '?'})")
    elif event in _SEND:
        address = args[1] if len(args) > 1 else None
        if not (event == "socket.connect" and (_from_socketpair(address) or _to_the_provider(address))):
            _refuse(f"{event} to {address}")
    elif event in _CHILD:
        _refuse(f"child process ({event})")
    elif event in _FILES and args and isinstance(args[0], (str, bytes)):
        name = os.fsdecode(args[0]).replace("/", "\\")
        if name.startswith("\\\\") and (name[2:4] not in ("?\\", ".\\") or name[4:8].upper() == "UNC\\") or name.startswith("\\??\\") or "GLOBALROOT" in name.upper():
            _refuse(f"network share ({name})")
        if _state["sealed"] and _is_secret(name):
            _refuse("backend/.env, which holds the real key")


def _is_secret(name) -> bool:
    """Whatever it is called: Windows knows one file under many names."""
    try:
        return os.path.samefile(name, _SECRET)
    except (OSError, ValueError):
        return os.path.normcase(os.path.abspath(name)) == _SECRET


def _guard_resolver():
    """Remembers the provider's addresses, so that a connection can be compared with them."""
    original = socket.getaddrinfo

    def getaddrinfo(host, *args, **kwargs):
        found = original(host, *args, **kwargs)
        if _state["window"] and host in (LIVE_HOST, LIVE_HOST.encode()):
            _state["window"]["addresses"].update(entry[4][0] for entry in found)
        return found
    socket.getaddrinfo = getaddrinfo


def _guard_proactor():
    """On Windows asyncio connects through the overlapped API, which raises no audit event for numeric addresses."""
    try:
        from asyncio.windows_events import IocpProactor
    except ImportError:
        return
    connect, sendto = IocpProactor.connect, IocpProactor.sendto

    def guarded_connect(self, conn, address):
        if _guarding() and not _to_the_provider(address):
            _refuse(f"asyncio connect to {address}")
        return connect(self, conn, address)

    def guarded_sendto(self, conn, buf, flags=0, addr=None):
        if _guarding():
            _refuse(f"asyncio sendto to {addr}")
        return sendto(self, conn, buf, flags, addr)
    IocpProactor.connect, IocpProactor.sendto = guarded_connect, guarded_sendto


def _guard_interpreters():
    """Python 3.12 crashes when an audit hook refuses a new interpreter. That also stops it, but this says why."""
    for name in ("_xxsubinterpreters", "_interpreters"):
        try:
            module = __import__(name)
        except ImportError:
            continue
        original = module.create

        def create(*args, _original=original, **kwargs):
            if _guarding():
                _refuse("sub-interpreter")
            return _original(*args, **kwargs)
        module.create = create


def _guard_transports():
    """Every httpx or httpx2 client that is built without an explicit transport ends up in one of these classes."""
    import httpx
    import httpx2
    for module in (httpx, httpx2):
        original = module.AsyncHTTPTransport.handle_async_request

        async def refuse_async(self, request, _original=original):
            if _state["transports"] and not (_state["window"] and self is _state["window"]["transport"]):
                _refuse(f"{request.method} {request.url.copy_with(query=None)} (default HTTP transport)")
            return await _original(self, request)

        original_sync = module.HTTPTransport.handle_request

        def refuse_sync(self, request, _original=original_sync):
            if _state["transports"]:
                _refuse(f"{request.method} {request.url.copy_with(query=None)} (default HTTP transport)")
            return _original(self, request)
        module.AsyncHTTPTransport.handle_async_request = refuse_async
        module.HTTPTransport.handle_request = refuse_sync


def _install():
    if _state["hooked"]:
        return
    import platform
    platform.uname()  # cached: on some systems it starts a child process, and the OpenAI SDK asks for it
    _guard_transports()
    _guard_proactor()
    _guard_resolver()
    _guard_interpreters()
    sys.addaudithook(_audit)
    _state["hooked"] = True


def seal():
    """Free execution: nothing leaves this process from now on. There is no way back."""
    _install()
    _state["sealed"] = True


def is_sealed() -> bool:
    return _state["sealed"]


def prepare_live():
    """Live execution: the same refusals, except inside `dispatch_window`, which only the accounting gate opens."""
    if _state["sealed"]:
        raise NetworkDenied("This process has been sealed for free evaluation and cannot become a live run.")
    _install()
    _state["live"] = True


@contextmanager
def dispatch_window(transport):
    """One accounted request may reach the provider: through this transport object, from this thread, to the provider's own
    addresses. Not separated: other code in the same thread that opens a raw socket to the provider during the request."""
    if _state["sealed"] or not _state["live"] or _state["window"]:
        raise NetworkDenied("Live dispatch is not possible here: the process is not a live run, or a request is already under way.")
    _state["window"] = {"transport": transport, "thread": threading.get_ident(), "addresses": set()}
    try:
        yield
    finally:
        _state["window"] = None


@contextmanager
def one_layer_off(name):
    """For the framework's own tests: show that the remaining layers hold. Refuses to switch off both."""
    if name not in ("audit", "transports") or not (_state["audit"] and _state["transports"]):
        raise ValueError("Only one of 'audit' and 'transports' can be switched off at a time.")
    _state[name] = False
    try:
        yield
    finally:
        _state[name] = True
