"""The one door between the application and a provider.

Every provider client of the application is given an EvaluationTransport. In mock and replay mode it answers from the
scenario; in live mode it sends the request, after the authorisation and the ledger have agreed. The application and the
OpenAI SDK run unchanged above it, so requests, errors, refusals and parsing are the real ones.
"""
import json
import time

import httpx2

from evaluation import authorization, network
from evaluation.accounting import Refused
from evaluation.common import EvaluationError

SCHEMA_OPERATIONS = {"conversation_initial": "conversation", "conversation_refinement": "conversation", "transcript_cleanup": "cleanup"}


class Gate:
    """Holds what the current step may do. Nothing is allowed until a step is set; any surprise stops the whole run."""

    def __init__(self, mode, *, manifest=None, ledger=None, live_transport=None, key=None):
        if mode not in ("mock", "replay", "live"):
            raise EvaluationError(f"Unknown mode: {mode}")
        if mode == "live" and not (manifest and ledger and live_transport and key):
            raise Refused("A live run needs an authorisation, a ledger, a transport and a key.")
        if mode != "live" and (manifest or ledger or live_transport or key):
            raise EvaluationError("Free modes take no live parts.")
        self.mode, self.manifest, self.ledger, self.live_transport, self._key = mode, manifest, ledger, live_transport, key
        self.stopped, self.step, self.answers, self.exchanges = None, None, [], []
        self.simulated = self.sent = 0
        self.of_scenario = {}  # every exchange of a scenario, also when it ends in an error

    def expect(self, scenario, step, operation, answers=()):
        if self.stopped:
            raise Refused(f"The run has been stopped: {self.stopped}")
        self.step, self.answers, self.exchanges = (scenario, step, operation), list(answers), []

    def finish(self):
        """After a step: what was exchanged. An answer nobody asked for means that the scenario is wrong."""
        left, self.step, exchanges = len(self.answers), None, self.exchanges
        if left and self.mode != "live":
            self.stop(f"{left} prepared answer(s) were not requested")
        return exchanges

    def stop(self, why):
        self.stopped = self.stopped or why
        if self.ledger:
            try:
                self.ledger.close("stopped: " + why)
            except OSError:
                pass  # a ledger that cannot be written has no "closed" line and stays open with every request it knows; this run is over anyway
        raise Refused(why)

    async def handle(self, client_name, request):
        url, raw = str(request.url), await request.aread()
        if self.stopped:
            raise Refused(f"The run has been stopped: {self.stopped}")
        if not self.step:
            self.stop(f"unexpected provider request from {client_name}: {request.method} {url}")
        scenario, step, expected = self.step
        operation = classify(client_name, request.method, request.url.path, raw)
        if operation != expected:
            self.stop(f"{scenario}: a {operation} request during a {expected} step")
        if self.mode != "mock" and self.exchanges:
            # Prompt mode asks again when a link was lost. That is the model's failure and the result of this scenario, not a
            # reason to end the batch; but one request per step was approved, so the second one is not sent.
            self.exchanges[0]["second_request_not_sent"] = True
            raise httpx2.ConnectError("one request per step", request=request)
        exchange = {"operation": operation, "request_bytes": len(raw), "request": json.loads(raw) if operation != "transcription" else None}
        self.exchanges.append(exchange)
        self.of_scenario.setdefault(scenario, []).append(exchange)
        started = time.perf_counter()
        try:
            if self.mode == "live":
                return await self._send(scenario, step, operation, request, raw, url, exchange)
            if not self.answers:
                self.stop(f"{scenario}: the application asked again and no answer is prepared")
            self.simulated += 1
            return simulate(self.answers.pop(0), request, exchange)
        finally:
            exchange["provider_ms"] = (time.perf_counter() - started) * 1000

    async def _send(self, scenario, step, operation, request, raw, url, exchange):
        try:
            authorization.check_request(self.manifest, operation, request.method, url, raw, request.headers, self._key)
            # At the dearest tier, for every request: that one answer came from the standard tier does not prove the next one will.
            worst = authorization.worst_case(self.manifest, operation, len(raw)) * self.manifest["pricing"]["highest_tier_factor"]
            self.ledger.reserve(scenario, step, operation, worst)
        except Exception as e:
            self.stop(str(e) if isinstance(e, Refused) else f"{scenario}: the request could not be checked ({type(e).__name__})")
        self.sent += 1
        exchange.update(usage=dict.fromkeys(USAGE), cost_usd=None, worst_usd=round(worst, 6))
        started = time.perf_counter()
        try:
            with network.dispatch_window(self.live_transport):
                response = await self.live_transport.handle_async_request(request)
                data = await response.aread()
            exchange["latency_ms"] = int((time.perf_counter() - started) * 1000)
            exchange["response_text"] = data.decode("utf-8", "replace")  # kept here in case the recording cannot be written
            self.ledger.record(scenario, step, operation, data, response.status_code)
            del exchange["response_text"]
            problem = self._read(scenario, step, operation, response, data, worst, exchange)
        except BaseException as e:
            # Whatever went wrong after sending: the request counts, at its worst case, and nothing follows it.
            try:
                self.ledger.settle(scenario, step, outcome=f"unknown: {type(e).__name__}", problem="the outcome of a request is not known")
            except OSError:
                pass  # it was reserved, and without a settled line it counts at its worst case
            self.stop(f"{scenario}: no usable answer from the provider ({type(e).__name__}); the request stays counted at its worst case")
        if problem:
            self.stop(f"{scenario}: {problem}")
        return httpx2.Response(200, headers={"content-type": "application/json"}, content=data, request=request)

    def _read(self, scenario, step, operation, response, data, worst, exchange):
        """Settles the request and says what, if anything, ends the run."""
        try:
            body = json.loads(data)
        except ValueError:
            body = None
        if not isinstance(body, dict):
            body = {}
        usage, tier, o = usage_of(body), body.get("service_tier"), self.manifest["operations"][operation]
        ours = authorization.is_model(body.get("model"), o["model"])
        # Another model or tier has another price, so its cost is not known.
        standard = authorization.actual_cost(self.manifest, operation, usage) if ours and (tier == authorization.CONFIRMED or tier in authorization.UNCONFIRMED) else None
        factor = 1 if tier == authorization.CONFIRMED else self.manifest["pricing"]["highest_tier_factor"]
        cost = None if standard is None else round(standard * factor, 6)
        bound = authorization.worst_case(self.manifest, operation, exchange["request_bytes"])
        problem = None
        if response.status_code != 200:
            problem = f"the provider answered HTTP {response.status_code}"
        elif not ours:
            problem = f"the provider answered with another model ({body.get('model')})"
        elif tier != authorization.CONFIRMED and tier not in authorization.UNCONFIRMED:
            problem = f"the provider used the service tier {tier!r}, whose price was not approved"
        elif authorization.usage_problem(usage):
            problem = f"the provider reported {authorization.usage_problem(usage)}; the worst case stays counted"
        elif cost is None:
            problem = "the provider reported no token counts, so the cost is not known; the worst case stays counted"
        elif standard > bound:
            problem = f"the request cost ${standard:.4f}, more than the worst case of ${bound:.4f} that was worked out, so the limit cannot be relied on"
        exchange.update(http_status=response.status_code, usage=usage, cost_usd=cost, provider_model=body.get("model"), service_tier=tier, raw_answer=answer_text(body))
        self.ledger.settle(scenario, step, outcome=f"http {response.status_code}", latency_ms=exchange["latency_ms"], cost_usd=cost, service_tier=tier, problem=problem,
                           request_id=response.headers.get("x-request-id"), answer_sha256=authorization.answer_sha256(data.decode("utf-8", "replace").encode("utf-8")), **usage)
        return problem


class EvaluationTransport(httpx2.AsyncBaseTransport):
    def __init__(self, gate, client_name):
        self.gate, self.client_name = gate, client_name

    async def handle_async_request(self, request):
        return await self.gate.handle(self.client_name, request)


def classify(client_name, method, path, raw) -> str:
    """Which feature a request belongs to, from its client and its content. Anything unknown gets a name no step expects."""
    if method == "POST" and path.endswith("/audio/transcriptions") and client_name == "transcription":
        return "transcription"
    if method != "POST" or not path.endswith("/responses"):
        return f"unknown ({method} {path})"
    try:
        form = json.loads(raw)["text"]["format"]
    except (ValueError, KeyError, TypeError):
        return "unknown (no output format)"
    if client_name == "writing" and form.get("type") == "json_object":
        return "writing"
    return SCHEMA_OPERATIONS.get(form.get("name"), "unknown schema") if client_name == "structured" else "unknown"


USAGE = ("input_tokens", "cached_tokens", "output_tokens", "reasoning_tokens")


def usage_of(body) -> dict:
    """As the provider reported it; what is missing stays None."""
    part = lambda value, name: value.get(name) if isinstance(value, dict) else None
    usage = body.get("usage")
    return {"input_tokens": part(usage, "input_tokens"), "cached_tokens": part(part(usage, "input_tokens_details"), "cached_tokens"),
            "output_tokens": part(usage, "output_tokens"), "reasoning_tokens": part(part(usage, "output_tokens_details"), "reasoning_tokens")}


def answer_text(body):
    text = "".join(part.get("text") or "" for item in body.get("output") or [] if item.get("type") == "message" for part in item.get("content") or [])
    try:
        return json.loads(text)
    except ValueError:
        return text


def simulate(answer, request, exchange):
    """A provider response made of the scenario's answer. `answer` is the model's JSON, or {"$provider": ...} for a failure."""
    special = answer.get("$provider") if isinstance(answer, dict) else None
    if special == "recorded":  # the provider's whole response, as it was
        exchange["raw_answer"] = answer_text(json.loads(answer["response"]))
        return httpx2.Response(200, headers={"content-type": "application/json"}, content=answer["response"].encode("utf-8"), request=request)
    exchange["raw_answer"] = answer
    if special == "timeout":
        raise httpx2.ReadTimeout("simulated timeout", request=request)
    if special == "connection_error":
        raise httpx2.ConnectError("simulated connection error", request=request)
    if special == "http":
        return httpx2.Response(answer["status"], json={"error": {"message": "simulated", "type": "simulated"}}, request=request)
    if exchange["operation"] == "transcription":
        return httpx2.Response(200, json={"text": answer["text"], "languages": [{"code": "en"}]}, request=request)
    part = {"type": "refusal", "refusal": "simulated"} if special == "refusal" else {
        "type": "output_text", "annotations": [], "text": answer["text"] if special == "text" else json.dumps(answer, ensure_ascii=False)}
    incomplete = special == "incomplete"
    return httpx2.Response(200, request=request, json={
        "id": "resp_simulated", "object": "response", "created_at": 0, "model": "simulated", "parallel_tool_calls": False, "tool_choice": "auto",
        "tools": [], "status": "incomplete" if incomplete else "completed", "incomplete_details": {"reason": answer["reason"]} if incomplete else None,
        "output": [] if incomplete else [{"id": "msg", "type": "message", "role": "assistant", "status": "completed", "content": [part]}],
        "usage": None})
