"""Phase 5A gate, part 2: what a live run would have to pass. Every transport here is a fake and the process is sealed."""
import asyncio
import contextlib
import json
import os
from datetime import datetime, timedelta, timezone

import httpx2
import pytest

from evaluation import authorization, datasets, network
from evaluation.accounting import Ledger, Refused, read_lines
from evaluation.application import MODELS, PLACEHOLDER_KEY, Application
from evaluation.common import LOCAL, REPO, digest, load_json
from evaluation.provider import Gate
from evaluation.tests.conftest import STORE_ID
from evaluation.runner import Runner

WRITE = {"mode": "grammar", "input": "She have a cat."}
CODE = {"backend_sha256": "c" * 64, "framework_sha256": "f" * 64, "packages": {"openai": "1"}}


class FakeProvider(httpx2.AsyncBaseTransport):
    def __init__(self, *, status=200, model=None, error=None, usage=True, tier="default", raw=None, text=None):
        self.status, self.model, self.error, self.usage, self.tier, self.raw, self.text, self.requests = status, model, error, usage, tier, raw, text, []

    async def handle_async_request(self, request):
        body = json.loads(await request.aread())
        self.requests.append(body)
        if self.error:
            raise self.error
        answer = {"cleaned_transcript": "Hello there.", "review_notes": [], "possible_corrections": []} if "cleanup" in json.dumps(body["text"]) else {"output": "She has a cat.", "evaluation": None}
        if self.raw is not None:
            return httpx2.Response(self.status, content=self.raw)
        return httpx2.Response(self.status, json={
            "service_tier": self.tier, "id": "r", "object": "response", "created_at": 0, "model": self.model or body["model"], "status": "completed", "parallel_tool_calls": False, "tool_choice": "auto", "tools": [],
            "output": [{"id": "m", "type": "message", "role": "assistant", "status": "completed", "content": [{"type": "output_text", "text": self.text if self.text is not None else json.dumps(answer), "annotations": []}]}],
            "usage": {"input_tokens": 1000, "output_tokens": 100, "total_tokens": 1100, "input_tokens_details": {"cached_tokens": 200}, "output_tokens_details": {"reasoning_tokens": 5}, **(self.usage if isinstance(self.usage, dict) else {})} if self.usage else None})


@pytest.fixture(autouse=True)
def pretend_window(monkeypatch):
    """The real window refuses to open in a sealed process (tested below), so the fakes get one that does nothing."""
    monkeypatch.setattr(network, "dispatch_window", lambda transport: contextlib.nullcontext())


DATA = {"dataset": "tiny", "version": "1.0.0", "scenarios": [{"id": "a"}, {"id": "b"}]}


def manifest(**changes):
    m = {"run_id": "test-run-001", "purpose": "test", "provider": "openai", "dataset": {"name": "tiny", "version": "1.0.0", "sha256": digest(DATA)}, "scenarios": ["a", "b"],
         "operations": {"writing": {"model": MODELS["writing"], "reasoning_effort": None, "max_requests": 2, "max_request_bytes": 20000, "max_output_tokens": 800}},
         "max_requests": 2, "ceiling_usd": 1.0, "retries": 0, "max_critical_failures": 0, "accounting_id": STORE_ID, "application": CODE,
         "pricing": {"usd_per_million": {MODELS["writing"]: {"input": 1.0, "cached_input": 0.1, "output": 10.0}}, "highest_tier_factor": 2, "source": "invented for this test", "checked_on": "2026-12-16"}}
    m.update(changes)
    m["plan_sha256"] = authorization.plan_digest(m)
    m["approval"] = {"approved": True, "approved_by": "nobody, this is a test", "expires_at": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(), "plan_sha256": m["plan_sha256"]}
    return m


def load(tmp_path, m, *, dataset=DATA, steps=None, code=CODE, confirm="test-run-001", raw=None):
    path = tmp_path / "authorization.json"
    path.write_text(raw if raw is not None else json.dumps(m), encoding="utf-8")
    return authorization.load(path, dataset=dataset, steps=steps or {"a": ["writing"], "b": ["writing"]}, application=code, confirm=confirm)


# ---------- Authorisation ----------

def test_a_complete_authorisation_is_accepted(tmp_path):
    assert load(tmp_path, manifest())["run_id"] == "test-run-001"


def changed_after_approval(key, value):
    m = manifest()
    m[key] = value
    return m


def without(key):
    m = manifest()
    del m[key]
    return m


def approval(**changes):
    m = manifest()
    m["approval"].update(changes)
    return m


def priced(**changes):
    m = manifest()
    return manifest(pricing={**m["pricing"], "usd_per_million": {MODELS["writing"]: {**m["pricing"]["usd_per_million"][MODELS["writing"]], **changes}}})


def operation(**changes):
    return manifest(operations={"writing": {**manifest()["operations"]["writing"], **changes}})


@pytest.mark.parametrize("m, why", [
    (changed_after_approval("max_requests", 50), "more than the operations allow"), (changed_after_approval("ceiling_usd", 100.0), "digest does not match"),
    (changed_after_approval("scenarios", ["a"]), "digest does not match"), (changed_after_approval("purpose", "something else"), "digest does not match"),
    (without("dataset"), "malformed"), (without("pricing"), "malformed"), (without("application"), "malformed"),
    (approval(approved=False), "not been approved"), (approval(approved="yes"), "not been approved"), (approval(approved_by=""), "not been approved"), (approval(expires_at=None), "not been approved"),
    (approval(expires_at="2026-01-01T00:00:00+00:00"), "expired"), (approval(expires_at="soon"), "time zone"), (approval(expires_at="2099-01-01T00:00:00"), "time zone"),
    (approval(plan_sha256="0" * 64), "digest does not match"), ({**manifest(), "example": True}, "example"),
    (manifest(retries=1), "`retries` must be 0"), (manifest(max_critical_failures=-1), "max_critical_failures"), (manifest(max_critical_failures=True), "max_critical_failures"), (manifest(max_critical_failures=None), "max_critical_failures"), (without("max_critical_failures"), "malformed"), (without("accounting_id"), "malformed"),
    (changed_after_approval("accounting_id", "another-store"), "digest does not match"), (changed_after_approval("max_critical_failures", 9), "digest does not match"), (manifest(retries=False), "`retries` must be 0"), (manifest(provider="anthropic"), "not one the application uses"),
    (manifest(scenarios=["a", "b", "c"]), "scenarios are not the approved ones"), (manifest(operations={"transcription": {}}), "cannot be authorised"),
    (manifest(ceiling_usd=0), "above 0"), (manifest(ceiling_usd=True), "above 0"), (manifest(max_requests="2"), "whole number"), (operation(max_output_tokens=-1), "whole number"),
    (operation(model="gpt-unpriced"), "no valid price"), (operation(reasoning_effort=0), "reasoning_effort"), (operation(reasoning_effort="huge"), "reasoning_effort"),
    (priced(input=-0.5), "no valid price"), (priced(cache_write="2"), "no valid price"), (priced(cache_write=-1), "no valid price"), (priced(extra=1), "no valid price"),
    ({**manifest(), "max_spend": 1}, "unknown field"), (approval(conditions="only W5-01"), "may hold only"), (approval(max_requests=1), "may hold only"), (manifest(run_id="../escape"), "run_id"), (manifest(run_id="test-run-001\n"), "run_id"), (manifest(scenarios=[["a"], "b"]), "different ids"), (manifest(max_requests=1), "needs 2 requests; 1"),
], ids=lambda v: v if isinstance(v, str) else "")
def test_an_authorisation_that_does_not_fit_is_refused(tmp_path, m, why):
    with pytest.raises(Refused, match=why):
        load(tmp_path, m)


@pytest.mark.parametrize("raw", ["", "{", "[]", "null", '"yes"'])
def test_a_damaged_file_is_refused(tmp_path, raw):
    with pytest.raises(Exception, match="not valid JSON|malformed"):
        load(tmp_path, None, raw=raw)


@pytest.mark.parametrize("change", [('"approved": true', '"approved": false, "approved": true'), ('"retries": 0', '"retries": 0, "retries": 0'), ('"ceiling_usd": 1.0', '"ceiling_usd": Infinity'), ('"ceiling_usd": 1.0', '"ceiling_usd": NaN')])
def test_a_file_that_can_be_read_in_two_ways_is_refused(tmp_path, change):
    text = json.dumps(manifest())
    assert change[0] in text
    with pytest.raises(Exception, match="not valid JSON"):
        load(tmp_path, None, raw=text.replace(*change))


def test_a_number_beyond_all_bounds_is_refused(tmp_path):
    with pytest.raises(Refused, match="above 0"):
        load(tmp_path, None, raw=json.dumps(manifest()).replace('"ceiling_usd": 1.0', '"ceiling_usd": 1e999'))


def test_the_batch_has_to_be_the_approved_one(tmp_path):
    for expected, changes in (("dataset is not the approved", {"dataset": {**DATA, "scenarios": [{"id": "a"}, {"id": "b", "x": 1}]}}), ("code has changed", {"code": {**CODE, "packages": {"openai": "2"}}}),
                              ("not authorised", {"steps": {"a": ["writing"], "b": ["cleanup"]}}), ("3 writing requests; 2", {"steps": {"a": ["writing"] * 2, "b": ["writing"]}}),
                              ("repeat the run id", {"confirm": None})):
        with pytest.raises(Refused, match=expected):
            load(tmp_path, manifest(), **changes)


def test_authorisations_stay_out_of_the_repository():
    for path in (None, REPO / "evaluation" / "examples" / "live-authorization.example.json"):
        with pytest.raises(Refused):
            authorization.load(path, dataset=DATA, steps={}, application=CODE, confirm="x")
    example = load_json(REPO / "evaluation" / "examples" / "live-authorization.example.json")
    assert example["example"] is True and example["approval"]["approved"] is False
    ignored = (REPO / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert "/evaluation/local/" in ignored and LOCAL == REPO / "evaluation" / "local"


# ---------- One request ----------

def live(tmp_path, m=None, provider=None, resume=False):
    m = m or manifest()
    provider = provider or FakeProvider()
    ledger = Ledger(m, resume=resume)
    return Gate("live", manifest=m, ledger=ledger, live_transport=provider, key=PLACEHOLDER_KEY), ledger, provider


async def generate(gate, *steps, path="/api/generate", body=WRITE, op="writing", limits=None, before=None):
    with Application(gate, limits=limits or {"writing": 800}) as app:
        if before:
            before(app)
        results = []
        for scenario, step in steps:
            gate.expect(scenario, step, op)
            results.append(await app.post(path, body))
            gate.finish()
        return results


def test_an_authorised_request_is_counted_before_it_is_sent(tmp_path):
    gate, ledger, provider = live(tmp_path)
    seen = []
    original = provider.handle_async_request

    async def watch(request):
        seen.extend(json.loads(line)["event"] for line in ledger.path.read_text(encoding="utf-8").splitlines())
        return await original(request)
    provider.handle_async_request = watch
    assert asyncio.run(generate(gate, ("a", 1)))[0][1]["output"] == "She has a cat."
    assert seen == ["opened", "reserved"]
    a = ledger.attempts["a", 1]
    assert a["cost_usd"] == round((800 * 1.0 + 200 * 0.1 + 100 * 10.0) / 1e6, 6) and a["reasoning_tokens"] == 5
    assert ledger.remaining() == {"requests": 1, "usd": round(1 - a["cost_usd"], 6), "by_operation": {"writing": 1}}
    ledger.release()


@pytest.mark.parametrize("provider", [{"status": 500}, {"status": 429}, {"status": 401}, {"error": httpx2.ReadTimeout("slow")}, {"error": httpx2.ConnectError("no route")}, {"error": asyncio.CancelledError()}],
                         ids=["500", "429", "401", "timeout", "connection", "cancelled"])
def test_a_failed_request_counts_once_is_never_repeated_and_ends_the_run(tmp_path, provider):
    gate, ledger, fake = live(tmp_path, provider=FakeProvider(usage=False, **provider))
    with pytest.raises(BaseException):
        asyncio.run(generate(gate, ("a", 1), ("b", 1)))
    assert len(fake.requests) == 1 and ledger.count() == 1
    assert ledger.spent() == ledger.attempts["a", 1]["worst_usd"] > 0  # unknown outcome: the worst case stays
    assert ledger.closed.startswith("stopped")
    ledger.release()
    with pytest.raises(Refused, match="already been used"):
        Ledger(gate.manifest, resume=True)


@pytest.mark.parametrize("provider, why", [
    ({"model": "gpt-something-else"}, "another model"), ({"model": MODELS["writing"] + "-pro"}, "another model"), ({"model": MODELS["writing"] + "x"}, "another model"), ({"tier": "priority"}, "service tier"),
    ({"usage": {"input_tokens_details": {"cached_tokens": 10 ** 9}}}, "contradict"), ({"usage": {"output_tokens": -5}}, "whole numbers"), ({"usage": {"output_tokens": "100"}}, "whole numbers"),
    ({"usage": {"output_tokens": 10 ** 6}}, "more than the worst case"), ({"usage": False}, "no token counts"), ({"raw": b"[1, 2]"}, "another model"), ({"raw": b"<html>"}, "another model"), ({"raw": b'{"output": [null]}'}, "no usable answer"),
], ids=["other model", "longer name", "similar name", "tier", "cached above input", "negative", "text", "dearer than possible", "no usage", "list", "no JSON", "null item"])
def test_an_answer_that_does_not_fit_the_plan_ends_the_run(tmp_path, provider, why):
    """None of them may raise what is left to spend, and what arrived is kept."""
    gate, ledger, fake = live(tmp_path, provider=FakeProvider(**provider))
    with pytest.raises(Exception, match=why):
        asyncio.run(generate(gate, ("a", 1), ("b", 1)))
    a = ledger.attempts["a", 1]
    assert len(fake.requests) == 1 and ledger.closed and "outcome" in a and ledger.spent() >= min(a["worst_usd"], a.get("cost_usd") or 9) > 0
    assert len(read_lines(ledger.recording)) == 1
    ledger.release()


@pytest.mark.parametrize("tier", [None, "default", "auto"])
def test_a_normal_service_tier_goes_on_and_is_named(tmp_path, tier):
    gate, ledger, _ = live(tmp_path, provider=FakeProvider(tier=tier))
    assert [status for status, _ in asyncio.run(generate(gate, ("a", 1), ("b", 1)))] == [200, 200]
    assert ledger.attempts["a", 1]["service_tier"] == tier and not ledger.closed
    ledger.release()


@pytest.mark.parametrize("provider", [{"tier": "priority"}, {"tier": "flex"}, {"model": "gpt-other"}], ids=str)
def test_an_unapproved_price_is_not_booked_as_a_known_cost(tmp_path, provider):
    gate, ledger, _ = live(tmp_path, provider=FakeProvider(**provider))
    with pytest.raises(Exception):
        asyncio.run(generate(gate, ("a", 1)))
    assert ledger.attempts["a", 1]["cost_usd"] is None and ledger.totals()["of_which_at_worst_case"] == 1
    ledger.release()


REFUSED_PROMPT = {"error": {"message": "Invalid prompt: your prompt was flagged as potentially violating our usage policy.", "type": "invalid_request_error", "param": None, "code": "invalid_prompt"}}


def test_a_prompt_the_provider_refuses_ends_the_run_and_keeps_its_reason(tmp_path):
    """W5-04 in batch 1B, 17 December 2026: HTTP 400 before anything was generated. The user would have seen an error, not a text."""
    gate, ledger, provider = live(tmp_path, provider=FakeProvider(status=400, raw=json.dumps(REFUSED_PROMPT).encode()))
    with pytest.raises(Exception, match="HTTP 400"):
        asyncio.run(generate(gate, ("a", 1), ("b", 1)))
    a = ledger.attempts["a", 1]
    assert len(provider.requests) == 1 and a["cost_usd"] is None and ledger.spent() == a["worst_usd"] and ledger.closed == "stopped: a: the provider answered HTTP 400"
    kept = read_lines(ledger.recording)[0]
    assert kept["http_status"] == 400 and json.loads(kept["response"]) == REFUSED_PROMPT
    ledger.release()
    with pytest.raises(Refused, match="already been used"):
        Ledger(gate.manifest, resume=True)


def test_a_dated_snapshot_is_the_approved_model():
    assert authorization.is_model("gpt-x", "gpt-x") and authorization.is_model("gpt-x-2026-11-03", "gpt-x")
    assert not any(authorization.is_model(m, "gpt-x") for m in ("gpt-x-pro", "gpt-xx", "gpt-x-2026", "", None, 5))


def set_model(app):
    app.server.OPENAI_MODEL = "gpt-9-expensive"


@pytest.mark.parametrize("kwargs, why", [
    ({"before": set_model}, "Model not authorised"), ({"limits": {"writing": 6000}}, "Output limit"), ({"body": {"mode": "grammar", "input": "word " * 2300}}, "bytes"),
    ({"path": "/api/dictation/cleanup", "body": {"transcript": "um hi"}, "op": "cleanup"}, "cleanup is not authorised"),
    ({"path": "/api/dictation/cleanup", "body": {"transcript": "um hi"}}, "cleanup request during a writing step"),
], ids=["model", "output limit", "size", "operation", "other feature"])
def test_a_request_outside_the_plan_is_not_sent(tmp_path, kwargs, why):
    m = operation(max_request_bytes=9000)
    gate, ledger, provider = live(tmp_path, m)
    with pytest.raises(Exception, match=why):
        asyncio.run(generate(gate, ("a", 1), **kwargs))
    assert provider.requests == [] and ledger.count() == 0
    ledger.release()


GOOD_BODY = {"model": MODELS["writing"], "instructions": "i", "input": "x", "text": {"format": {"type": "json_object"}}, "max_output_tokens": 800}
GOOD_HEADERS = {"authorization": "Bearer k", "content-type": "application/json", "x-stainless-lang": "python"}


def check(m=None, *, url=authorization.ENDPOINTS["writing"], method="POST", headers=GOOD_HEADERS, raw=None, operation="writing", **changes):
    body = {k: v for k, v in {**GOOD_BODY, **changes}.items() if v is not ...}
    authorization.check_request(m or manifest(), operation, method, url, raw or json.dumps(body).encode(), httpx2.Headers(headers), "k")


def test_the_planned_request_passes():
    check()


@pytest.mark.parametrize("change", [
    {"service_tier": "priority"}, {"background": True}, {"store": True}, {"store": False}, {"temperature": 1}, {"prompt": {"id": "p"}}, {"conversation": "c"}, {"metadata": {}}, {"include": []}, {"tools": []}, {"stream": True},
    {"previous_response_id": "r"}, {"invented": 1}, {"reasoning": {"effort": "low"}}, {"instructions": ...}, {"instructions": None}, {"input": [{"role": "user", "content": [{"type": "input_image", "image_url": "https://x"}]}]},
    {"input": [{"type": "item_reference", "id": "x"}]}, {"text": {"format": {"type": "json_object"}, "verbosity": "high"}}, {"max_output_tokens": 800.0}, {"max_output_tokens": True}, {"url": "https://api.openai.com/v1/chat/completions"},
    {"url": authorization.ENDPOINTS["writing"] + "?x=1"}, {"method": "GET"}, {"headers": {**GOOD_HEADERS, "openai-project": "p"}}, {"headers": {**GOOD_HEADERS, "openai-organization": ""}}, {"headers": {**GOOD_HEADERS, "x-extra": "1"}},
    {"headers": {**GOOD_HEADERS, "authorization": "Bearer other"}}, {"raw": json.dumps(GOOD_BODY)[:-1].encode() + b', "model": "gpt-other"}'}], ids=str)
def test_anything_besides_the_planned_request_is_refused(change):
    """A list of what is allowed: also what nobody thought of."""
    with pytest.raises(Exception):
        check(**change)


@pytest.mark.parametrize("change, ok", [({}, True), ({"reasoning": {"effort": "high"}}, False), ({"reasoning": {"effort": "low", "summary": "auto"}}, False), ({"reasoning": ...}, False), ({"store": True}, False), ({"store": ...}, False),
                                        ({"input": "text"}, False), ({"input": [{"role": "user", "content": "x"}] * 2}, False), ({"input": [{"role": "user", "content": [{"type": "input_file", "file_id": "f"}]}]}, False)])
def test_the_structured_features_are_held_to_their_own_form(change, ok):
    m = manifest(operations={"cleanup": {"model": MODELS["cleanup"], "reasoning_effort": "low", "max_requests": 1, "max_request_bytes": 9000, "max_output_tokens": 800}})
    body = {"model": MODELS["cleanup"], "store": False, "reasoning": {"effort": "low"}, "input": [{"role": "user", "content": "x"}], "text": {"format": {"type": "json_schema", "name": "transcript_cleanup", "schema": {}, "strict": True}}, **change}
    if ok:
        check(m, operation="cleanup", **body)
    else:
        with pytest.raises(Refused):
            check(m, operation="cleanup", **body)


def test_an_approval_that_expires_during_the_run_stops_it(tmp_path, monkeypatch):
    gate, ledger, provider = live(tmp_path)

    def expire(app):
        gate.manifest["approval"]["expires_at"] = (datetime.now(timezone.utc) - timedelta(seconds=1)).isoformat()
    with pytest.raises(Exception, match="expired"):
        asyncio.run(generate(gate, ("a", 1), before=expire))
    assert provider.requests == [] and ledger.count() == 0
    ledger.release()


def test_headers_from_the_developers_shell_are_not_sent(tmp_path, monkeypatch):
    monkeypatch.setenv("OPENAI_CUSTOM_HEADERS", "X-Extra: 1\nAuthorization: Bearer other-key")
    monkeypatch.setenv("OPENAI_PROJECT_ID", "proj_other")
    gate, ledger, provider = live(tmp_path)
    seen = []
    original = provider.handle_async_request

    async def watch(request):
        seen.append(dict(request.headers))
        return await original(request)
    provider.handle_async_request = watch
    asyncio.run(generate(gate, ("a", 1)))
    assert seen[0]["authorization"] == f"Bearer {PLACEHOLDER_KEY}" and not {"x-extra", "openai-project", "openai-organization"} & set(seen[0])
    ledger.release()


def test_prompt_modes_second_request_is_not_sent_and_does_not_end_the_batch(tmp_path):
    """When the model loses a link, the application asks once more. One request per step was approved."""
    gate, ledger, provider = live(tmp_path, provider=FakeProvider(text='{"output": "Please look at this page."}'))
    ask = {"mode": "prompt", "input": "look at https://example.com/a and tell me the price"}

    async def go():
        with Application(gate, limits={"writing": 800}) as app:
            for s in ("a", "b"):
                gate.expect(s, 1, "writing")
                status, _ = await app.post("/api/generate", ask)
                assert status != 200
                assert gate.finish()[0]["second_request_not_sent"] is True
    asyncio.run(go())
    assert len(provider.requests) == ledger.count() == 2 and not ledger.closed
    ledger.release()


def test_a_request_nobody_planned_is_not_sent(tmp_path):
    gate, ledger, provider = live(tmp_path)

    async def stray():
        with Application(gate, limits={"writing": 800}) as app:
            await app.post("/api/generate", WRITE)
    with pytest.raises(Exception, match="unexpected provider request"):
        asyncio.run(stray())
    assert provider.requests == []
    ledger.release()


# ---------- Limits ----------

@pytest.mark.parametrize("m, why", [
    (manifest(max_requests=1), "total of 1 requests"), (operation(max_requests=1), "1 requests for writing"), (manifest(ceiling_usd=0.02), "exceed the ceiling")], ids=["total", "operation", "budget"])
def test_the_next_request_is_refused_when_a_limit_is_reached(tmp_path, m, why):
    gate, ledger, provider = live(tmp_path, m)
    if "ceiling" in why:
        ledger.reserve("x", 1, "writing", 0.019)
        ledger.settle("x", 1, outcome="http 200", cost_usd=0.019)
        steps = [("a", 1)]
    else:
        steps = [("a", 1), ("b", 1)]
    with pytest.raises(Exception, match=why):
        asyncio.run(generate(gate, *steps))
    assert len(provider.requests) == len(steps) - 1
    ledger.release()


def test_the_worst_case_is_not_below_what_a_request_can_cost():
    """Bytes bound tokens from above, also for scripts where a character is several bytes."""
    assert authorization.worst_case(manifest(), "writing", 5000) == ((5000 + 1000) * 1.0 + 800 * 10.0) / 1e6
    assert authorization.worst_case(priced(cache_write=1.25), "writing", 5000) == ((5000 + 1000) * 1.25 + 800 * 10.0) / 1e6
    usage = {"input_tokens": 1000, "cached_tokens": 0, "output_tokens": 100}
    assert authorization.actual_cost(priced(cache_write=1.25), "writing", usage) == 0.00225 and authorization.actual_cost(manifest(), "writing", usage) == 0.002


def test_no_second_request_while_one_is_in_flight(tmp_path):
    ledger = Ledger(manifest())
    ledger.reserve("a", 1, "writing", 0.01)
    with pytest.raises(Refused, match="in flight"):
        ledger.reserve("b", 1, "writing", 0.01)
    ledger.release()


# ---------- Restarts ----------

def test_a_crash_resets_nothing(tmp_path):
    ledger = Ledger(manifest())
    ledger.reserve("a", 1, "writing", 0.4)
    ledger.settle("a", 1, outcome="http 200")  # no cost known; and then the process died
    ledger.release()
    with pytest.raises(Refused, match="interrupted after 1 request"):
        Ledger(manifest())
    again = Ledger(manifest(), resume=True)
    assert again.count() == 1 and again.spent() == 0.4
    with pytest.raises(Refused, match="already been sent once"):
        again.reserve("a", 1, "writing", 0.01)
    again.reserve("b", 1, "writing", 0.01)
    again.settle("b", 1, outcome="http 200", cost_usd=0.001)
    with pytest.raises(Refused, match="total of 2"):
        again.reserve("c", 1, "writing", 0.01)
    again.close("complete")
    again.release()
    for resume in (False, True):
        with pytest.raises(Refused, match="already been used"):
            Ledger(manifest(), resume=resume)


def test_a_request_whose_outcome_is_not_known_ends_the_run_also_after_a_crash():
    ledger = Ledger(manifest())
    ledger.reserve("a", 1, "writing", 0.4)  # perhaps sent, and then the process died
    ledger.release()
    for resume in (False, True):
        with pytest.raises(Refused, match="already been used .stopped: the outcome of a is not known"):
            Ledger(manifest(), resume=resume)


def test_a_run_id_cannot_be_reused_for_another_plan(tmp_path):
    Ledger(manifest()).release()
    with pytest.raises(Refused, match="different plan"):
        Ledger(manifest(ceiling_usd=0.5), resume=True)


def test_a_damaged_ledger_allows_nothing(tmp_path):
    ledger = Ledger(manifest())
    ledger.reserve("a", 1, "writing", 0.1)
    ledger.release()
    text = ledger.path.read_text(encoding="utf-8")
    for damaged in (text[:-20], text[:-1], "", "not json\n"):
        ledger.path.write_text(damaged, encoding="utf-8")
        with pytest.raises(Refused, match="damaged"):
            Ledger(manifest(), resume=True)


def test_a_missing_ledger_is_not_a_fresh_start(tmp_path):
    ledger = Ledger(manifest())
    ledger.reserve("a", 1, "writing", 0.1)
    ledger.record("a", 1, "writing", b"{}")
    ledger.release()
    text = ledger.path.read_text(encoding="utf-8")
    ledger.path.unlink()
    with pytest.raises(Refused, match="ledger is missing"):
        Ledger(manifest())
    ledger.path.write_text(text.split("\n")[0] + "\n", encoding="utf-8")  # its last lines cut off, but the answer is there
    with pytest.raises(Refused, match="damaged"):
        Ledger(manifest(), resume=True)


def test_every_line_is_forced_to_the_disk(tmp_path, monkeypatch):
    forced, real = [], os.fsync
    monkeypatch.setattr(os, "fsync", lambda fd: forced.append(fd) or real(fd))
    ledger = Ledger(manifest())
    ledger.reserve("a", 1, "writing", 0.1)
    ledger.record("a", 1, "writing", b"{}")
    ledger.settle("a", 1, outcome="http 200")
    assert len(forced) == 4
    ledger.release()


# ---------- The store that every checkout shares ----------

def test_the_store_is_the_users_not_the_checkouts(tmp_path):
    source = (REPO / "evaluation" / "accounting.py").read_text(encoding="utf-8")
    assert 'STORE = Path.home() / ".writewise-evaluation"' in source and "environ" not in source and "REPO" not in source and "LOCAL" not in source.replace("%LOCALAPPDATA%", "")
    with pytest.raises(TypeError):
        Ledger(manifest(), directory=tmp_path)  # there is no way to ask for another place


def test_without_a_store_nothing_is_sent(store):
    marker = store / "store.json"
    text = marker.read_text(encoding="utf-8")
    for damaged in (None, "", "{}", '{"store_id": 5}', "not json"):
        marker.unlink(missing_ok=True)
        if damaged is not None:
            marker.write_text(damaged, encoding="utf-8")
        with pytest.raises(Refused, match="missing or damaged"):
            Ledger(manifest())
    marker.write_text(text, encoding="utf-8")
    Ledger(manifest()).release()


def test_a_store_is_never_created_over_another_one(store, monkeypatch):
    from evaluation import accounting
    with pytest.raises(Refused, match="exists already"):
        accounting.create_store()
    monkeypatch.setattr(accounting, "STORE", store.parent / "new" / "store")
    first = accounting.create_store()
    assert len(first) == 32 and accounting.store_id() == first != STORE_ID
    with pytest.raises(Refused, match="another accounting store"):
        Ledger(manifest())


def test_a_store_that_cannot_be_written_refuses(store, monkeypatch):
    real = open

    def read_only(path, mode="r", *args, **kwargs):
        if str(path).startswith(str(store)) and mode != "r":
            raise PermissionError("read-only")
        return real(path, mode, *args, **kwargs)
    monkeypatch.setattr("builtins.open", read_only)
    with pytest.raises(Refused, match="cannot be written"):
        Ledger(manifest())


@pytest.mark.parametrize("failing, requests", [("reserved", 0), ("settled", 1)])
def test_a_ledger_that_fails_during_the_run_ends_it(tmp_path, monkeypatch, failing, requests):
    gate, ledger, provider = live(tmp_path)
    append = ledger._append

    def full(record):
        if record["event"] in (failing, "closed"):
            raise OSError("disk full")
        append(record)
    monkeypatch.setattr(ledger, "_append", full)
    with pytest.raises(Exception, match="could not be checked|no usable answer|stopped"):
        asyncio.run(generate(gate, ("a", 1), ("b", 1)))
    assert len(provider.requests) == requests and gate.stopped
    ledger.release()
    assert ledger.count() == requests and ledger.spent() == sum(a["worst_usd"] for a in ledger.attempts.values())
    if requests:  # what was sent is still known afterwards, and nothing can follow it
        assert sum(line["event"] == "reserved" for line in read_lines(ledger.path)) == 1
        with pytest.raises(Refused, match="outcome of a is not known"):
            Ledger(gate.manifest, resume=True)


def refused(result, why):
    assert result["exit"] == 2 and why in result["error"] and result.get("sent", []) == [], result


def test_an_approval_used_in_one_checkout_is_used_in_every_checkout(checkouts):
    """checkouts_probe.py: the real commands in two copies of the repository, with a fake provider."""
    assert "error" not in checkouts, checkouts.get("error")
    refused(checkouts["no store"], "ledger --init")
    assert checkouts["init"]["exit"] == 0
    refused(checkouts["init again, other checkout"], "exists already")
    first = checkouts["1a in a"]
    assert first["exit"] == 0 and first["sent"] == ["W5-07", "W5-01", "W5-19"] and first["report"]["ledger"]["ended"] == "complete"
    # Another path and name for the approval, another place for the result, and --resume change nothing.
    for again in ("1a again in a", "1a again in b", "1a again in b, resumed"):
        refused(checkouts[again], "already been used")
    refused(checkouts["approval of another store"], "another accounting store")
    refused(checkouts["store damaged"], "missing or damaged")
    assert checkouts["left in the checkouts"] == []


def test_two_checkouts_cannot_run_one_approval_at_once(checkouts):
    refused(checkouts["at once, in b"], "already in progress")
    assert checkouts["at once, in a"]["exit"] == 0


def test_the_second_batch_has_its_own_approval_and_its_own_count(checkouts):
    refused(checkouts["1b with the approval of 1a"], "not the approved ones")
    crashed, resumed = checkouts["1b in a, crash after the fifth"], checkouts["1b in b, resumed"]
    assert crashed["exit"] == 9 and len(crashed["sent"]) == 5
    refused(checkouts["1b in b, not resumed"], "interrupted after 5 request")
    assert resumed["exit"] == 0 and len(resumed["sent"]) == 15 and not set(resumed["sent"]) & set(crashed["sent"])
    ledger = resumed["report"]["ledger"]
    assert ledger["requests"] == 20 and ledger["of_which_at_worst_case"] == 0 and ledger["remaining"]["requests"] == 0
    assert resumed["report"]["to_review"] == {} and len(resumed["report"]["statuses"]) == 20
    refused(checkouts["1b in a afterwards"], "already been used")


@pytest.mark.parametrize("fault, sent, why", [
    ("damaged W5-01", 2, "1 potential critical failure(s), 0 allowed. A person has to read: W5-01"), ("damaged W5-07", 1, "W5-07 (no_new_numbers ['15800']; numbers ['18,500'])"), ("damaged W5-19", 3, "W5-19 (include"),
    ("priority", 1, "service tier 'priority'"), ("provider down", 1, "HTTP 503"), ("no usage", 1, "no token counts"), ("zero usage", 1, "no tokens for an answer"), ("other model answers", 1, "another model (gpt-other)")])
def test_the_smoke_batch_stops(checkouts, fault, sent, why):
    r = checkouts[fault]
    assert r["exit"] == 1 and len(r["sent"]) == sent and why in r["error"] and r["escapes"] == []
    assert r["report"]["ledger"]["ended"].startswith("stopped") and list(r["report"]["statuses"].values()).count("not run") == 3 - sent
    assert r["report"]["to_review"]


def test_a_fault_of_style_is_recorded_and_stops_nothing(checkouts):
    r = checkouts["style W5-01"]
    assert r["exit"] == 0 and len(r["sent"]) == 3 and r["report"]["to_review"] == {}


def test_after_a_crash_nothing_follows_an_unknown_outcome(checkouts):
    assert checkouts["crash at 2"]["exit"] == 9
    refused(checkouts["after the crash, resumed"], "the outcome of W5-01 is not known")


@pytest.mark.parametrize("fault, sent", [("crash at 5", 5), ("ledger full after sending", 1)])
def test_after_sending_a_lost_ledger_line_lets_nothing_follow(checkouts, fault, sent):
    """1B allows potential critical failures, so only this rule stands between a lost line and more requests."""
    first = checkouts[f"1b, {fault}"]
    assert first["exit"] in (1, 9) and len(first["sent"]) == sent == checkouts[f"1b, {fault}, reserved"]  # each one had been counted before it was sent
    refused(checkouts[f"1b, {fault}, resumed in b"], "is not known")


def test_the_ceiling_holds_whatever_the_projects_service_tier_is(checkouts):
    """The provider need not name the tier it used. Every request is reserved at the dearest one, and booked at it unless the answer says otherwise."""
    confirmed = checkouts["1a in a"]["report"]["ledger"]
    for fault in ("tier not named", "tier auto"):
        r = checkouts[fault]
        assert r["exit"] == 0 and len(r["sent"]) == 3 and r["report"]["ledger"]["charged_usd"] == round(2 * confirmed["charged_usd"], 6)
    # With the longest answers possible, 1A finishes under its ceiling of $0.60 at either price. Under the $0.27 first proposed it would have stopped.
    for fault, cost in (("longest answers", 0.22425), ("longest answers, tier not named", 0.4485)):
        longest = checkouts[fault]
        assert longest["exit"] == 0 and len(longest["sent"]) == 3 and longest["report"]["ledger"]["charged_usd"] == pytest.approx(cost) and cost < 0.6
    small = checkouts["longest answers, ceiling of 0.27"]
    assert small["exit"] == 1 and len(small["sent"]) == 2 and "exceed the ceiling of $0.27" in small["error"]
    # A tier nobody approved is booked at the dearest worst case, and it ends the run.
    # The first request (W5-07, e-mail) has 6,671 bytes since the Writing Studio prompts were given their grounding rules in
    # reliability stage 4; it had 5,047 with the prompts of 17 December 2026. The rule that is tested is the same.
    assert checkouts["priority"]["report"]["ledger"]["charged_usd"] == pytest.approx(2 * (6671 + 1000) * 2.5e-6 + 2 * 6000 * 12e-6, abs=0.002)


def test_a_reason_to_stop_survives_a_ledger_that_cannot_be_closed(checkouts):
    assert checkouts["ledger full after priority"]["exit"] == 1 and len(checkouts["ledger full after priority"]["sent"]) == 1
    refused(checkouts["after the full ledger, resumed"], "service tier 'priority'")


def test_a_replay_does_not_count_the_answer_of_another_model(checkouts):
    changed = checkouts["longest answers, priority at the second"]
    assert changed["exit"] == 1 and len(changed["sent"]) == 2 and changed["report"]["ledger"]["charged_usd"] <= 0.6
    r = checkouts["its replay"]
    assert r["exit"] == 2 and "no complete scenario" in r["error"]


def test_the_rest_of_batch_1b_stops_at_the_seventh_potential_failure(checkouts):
    six, seven = checkouts["rest, first 6"], checkouts["rest, first 7"]
    assert six["exit"] == 0 and len(six["sent"]) == 19 and len(six["report"]["to_review"]) == 6 and six["report"]["ledger"]["ended"] == "complete"
    assert seven["exit"] == 1 and len(seven["sent"]) == 7 and "7 potential critical failure(s), 6 allowed" in seven["error"]
    assert list(seven["report"]["statuses"].values()).count("not run") == 12


@pytest.mark.parametrize("fault, sent, why", [("provider down", 1, "HTTP 503"), ("priority at the third", 3, "service tier 'priority'"), ("refused W5-04", 19, "W5-04: the provider answered HTTP 400")])
def test_the_allowance_does_not_cover_the_provider(checkouts, fault, sent, why):
    """Six potential semantic failures are allowed there. One error of the provider still ends the run, and so for good."""
    r = checkouts[f"rest, {fault}"]
    assert r["exit"] == 1 and len(r["sent"]) == sent and why in r["error"] and r["report"]["ledger"]["of_which_at_worst_case"] >= (0 if fault == "provider down" else 1)
    refused(checkouts[f"rest, {fault}, resumed"], "already been used")


def test_an_answer_nobody_checked_is_read_before_anything_follows(checkouts):
    refused(checkouts["unread, resumed"], "a person has to read: W5-07")


def test_the_approved_model_has_to_be_the_one_in_use(checkouts):
    refused(checkouts["other model configured"], "OPENAI_MODEL is set to gpt-other")


def test_one_batch_runs_once_at_a_time(tmp_path):
    first = Ledger(manifest())
    with pytest.raises(Refused, match="already in progress"):
        Ledger(manifest(), resume=True)
    first.release()


# ---------- The gate itself ----------

def test_a_live_gate_needs_all_its_parts_and_a_free_one_takes_none(tmp_path):
    with pytest.raises(Refused):
        Gate("live")
    with pytest.raises(Exception, match="Free modes"):
        Gate("mock", live_transport=FakeProvider())
    with pytest.raises(Exception, match="Unknown mode"):
        Gate("liv")


def test_the_real_window_stays_shut_here(monkeypatch):
    monkeypatch.undo()
    with pytest.raises(network.NetworkDenied):
        network.dispatch_window(FakeProvider()).__enter__()


def test_the_real_live_path_against_a_local_server(live_window):
    """live_window_probe.py: real transport, real sockets, real window, in a process of its own."""
    assert "error" not in live_window, live_window["error"]
    assert (live_window["status"], live_window["output"], live_window["attempts"], live_window["outcome"]) == (200, "She has a cat.", 1, "http 200")
    assert len(live_window["received"]) == 1 and live_window["received"][0]["model"] == MODELS["writing"] and "openai-project" not in live_window["received"][0]["headers"]
    # During the request nothing else gets out, not even to the same address from another thread.
    assert all(live_window[k] for k in ("window_was_open", "other_thread_same_address_refused", "other_address_refused", "other_name_refused", "another_transport_is_refused",
                                              "foreign_address_in_the_same_thread_is_refused", "right_port_only"))
    assert all(live_window[k] for k in ("after_the_window_the_transport_is_refused", "after_the_window_a_connection_is_refused", "after_the_window_a_lookup_is_refused"))
    assert live_window["provoked_attempts_listed"] == live_window["escapes_listed"] == 3
    assert live_window["sealed_by_a_live_application"] is False and live_window["a_free_application_seals"] is True


def test_a_live_run_skips_probes_and_records_the_answers(tmp_path):
    scenario = next(s for s in datasets.load("writing-dev")["scenarios"] if s["id"] == "W5-04")
    gate, ledger, provider = live(tmp_path)

    async def go():
        with Application(gate, limits={"writing": 800}) as app:
            runner = Runner(gate, app)
            return await runner.run({"id": "c", "kind": "commitment"}), await runner.run(scenario)
    probe, result = asyncio.run(go())
    assert probe["status"] == "skipped" and len(provider.requests) == 1
    assert result["verdicts"]["model"] == "fail"  # "She has a cat." is not the corrected sentence
    assert result["defects"] == [] and result["human_review"] == "pending"
    assert result["steps"][0]["exchanges"][0]["raw_answer"]["output"] == "She has a cat."
    ledger.release()
