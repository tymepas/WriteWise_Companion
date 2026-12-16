"""Run by conftest.py in a process of its own, before the tests seal theirs. Exercises the real live path, real sockets included,
against a server in this process: the "provider" is 127.0.0.1 on a free port. Nothing here knows a real address or key.
Prints one JSON object; test_live_controls.py reads it."""
import asyncio
import contextlib
import json
import socket
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from evaluation import accounting, application, authorization, network  # noqa: E402
from evaluation.accounting import Ledger  # noqa: E402
from evaluation.provider import Gate  # noqa: E402

received, result = [], {}


class Provider(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        received.append({"path": self.path, "headers": sorted(k.lower() for k in self.headers), "model": body["model"]})
        during()
        answer = json.dumps({"id": "r", "object": "response", "created_at": 0, "model": body["model"], "status": "completed", "parallel_tool_calls": False, "tool_choice": "auto",
                             "tools": [], "service_tier": "default", "usage": {"input_tokens": 10, "output_tokens": 5, "total_tokens": 15},
                             "output": [{"id": "m", "type": "message", "role": "assistant", "status": "completed", "content": [{"type": "output_text", "annotations": [], "text": '{"output": "She has a cat."}'}]}]}).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(answer)))
        self.end_headers()
        self.wfile.write(answer)

    def log_message(self, *args):
        pass


def refused(action) -> bool:
    try:
        action()
    except network.NetworkDenied:
        return True
    except OSError:
        return False
    return False


def connect(host, port):
    with contextlib.closing(socket.socket()) as s:
        s.settimeout(0.3)
        s.connect((host, port))


def during():
    """While the approved request is under way, from another thread (this one is the server's)."""
    result["window_was_open"] = network._state["window"] is not None
    result["other_thread_same_address_refused"] = refused(lambda: connect("127.0.0.1", port))
    result["other_address_refused"] = refused(lambda: connect("192.0.2.1", port))
    result["other_name_refused"] = refused(lambda: socket.getaddrinfo("example.invalid", 443))
    result["provoked_attempts_listed"] = len(network.escapes)
    network.escapes.clear()  # provoked here; otherwise they would end the run, as they should


def set_up():
    server = HTTPServer(("127.0.0.1", 0), Provider)
    network.prepare_live()
    threading.Thread(target=server.serve_forever, daemon=True).start()
    network.LIVE_HOST, network.LIVE_PORT = "localhost", server.server_port
    return server.server_port


async def main():
    import httpx2
    import openai
    url = f"http://localhost:{port}/v1"
    authorization.ENDPOINTS["writing"] = url + "/responses"
    m = {"run_id": "window-probe", "plan_sha256": "x", "dataset": {"sha256": "x"}, "max_requests": 2, "ceiling_usd": 1.0, "max_critical_failures": 0, "approval": {"expires_at": "2099-01-01T00:00:00+00:00"},
         "operations": {"writing": {"model": application.MODELS["writing"], "reasoning_effort": None, "max_requests": 2, "max_request_bytes": 20000, "max_output_tokens": 800}},
         "pricing": {"highest_tier_factor": 1, "usd_per_million": {application.MODELS["writing"]: {"input": 1.0, "cached_input": 1.0, "output": 1.0}}}}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        accounting.STORE = Path(folder) / "store"
        m["accounting_id"] = accounting.create_store()
        ledger, transport = Ledger(m), httpx2.AsyncHTTPTransport(retries=0, trust_env=False)
        gate = Gate("live", manifest=m, ledger=ledger, live_transport=transport, key=application.PLACEHOLDER_KEY)
        application.NOWHERE = url
        with application.Application(gate, limits={"writing": 800}) as app:
            app.server.openai_client = openai.AsyncOpenAI(api_key=application.PLACEHOLDER_KEY, base_url=url, max_retries=0,
                                                          http_client=httpx2.AsyncClient(transport=app.server.openai_client._client._transport, trust_env=False))
            result["sealed_by_a_live_application"] = network.is_sealed()
            gate.expect("a", 1, "writing")
            status, body = await app.post("/api/generate", {"mode": "grammar", "input": "She have a cat."})
            result.update(status=status, output=body.get("output"), attempts=ledger.count(), outcome=ledger.attempts["a", 1]["outcome"])
            gate.finish()
            before = len(network.escapes)
            result["after_the_window_the_transport_is_refused"] = False
            try:
                await transport.handle_async_request(httpx2.Request("POST", url + "/responses", content=b"{}"))
            except network.NetworkDenied:
                result["after_the_window_the_transport_is_refused"] = True
            result["after_the_window_a_connection_is_refused"] = refused(lambda: connect("127.0.0.1", port))
            result["after_the_window_a_lookup_is_refused"] = refused(lambda: socket.getaddrinfo("localhost", port))
            result["escapes_listed"] = len(network.escapes) - before
            with network.dispatch_window(transport):
                # The right thread, but an address that the provider's name did not resolve to.
                result["foreign_address_in_the_same_thread_is_refused"] = refused(lambda: connect("192.0.2.1", port))
                result["right_port_only"] = refused(lambda: (socket.getaddrinfo("localhost", port), connect("127.0.0.1", port + 1)))
                try:
                    await httpx2.AsyncHTTPTransport().handle_async_request(httpx2.Request("POST", url, content=b"{}"))
                    result["another_transport_is_refused"] = False
                except network.NetworkDenied:
                    result["another_transport_is_refused"] = True
        ledger.release()
    with application.Application(Gate("mock")):
        result["a_free_application_seals"] = network.is_sealed()
    result["received"] = received


port = set_up()
asyncio.run(main())
print(json.dumps(result))
