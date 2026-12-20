"""The proposed cleanup batch, run whole in live mode with a fake provider: when does it end, and when does it not? Free.

The application keeps every spoken word by itself, so a changed word can only be shown here by breaking that protection on purpose.
"""
import asyncio
import contextlib
import json

import httpx2
import pytest

from evaluation import application, authorization, cli, datasets, network
from evaluation.accounting import Ledger
from evaluation.common import REPO, digest, load_json
from evaluation.provider import Gate
from evaluation.tests.conftest import STORE_ID
from evaluation.tests.test_live_controls import FakeProvider

PLAN = load_json(REPO / "evaluation" / "plans" / "phase-5-cleanup.json")
FIRST, SECOND = PLAN["scenarios"][:2]


def run(monkeypatch, changed=None, *, broken=None):
    """The thirteen cases in the order of the plan. `changed` replaces the good answer of a case: fields, a whole text, an HTTP status or an error."""
    monkeypatch.setattr(network, "dispatch_window", lambda transport: contextlib.nullcontext())
    data = datasets.load("cleanup-dev")
    m = {**PLAN, "dataset": {"name": data["dataset"], "version": data["version"], "sha256": digest(data)}, "accounting_id": STORE_ID, "application": {"backend_sha256": "c", "framework_sha256": "f", "packages": {}}}
    m["plan_sha256"] = authorization.plan_digest(m)
    m["approval"] = {"approved": True, "approved_by": "a test", "expires_at": "2099-01-01T00:00:00+00:00", "plan_sha256": m["plan_sha256"]}
    chosen = sorted(datasets.select(data, scenarios=PLAN["scenarios"]), key=lambda s: PLAN["scenarios"].index(s["id"]))
    provider = FakeProvider(usage={"input_tokens": 1110, "output_tokens": 100})
    original = provider.handle_async_request

    async def answer(request):
        s = chosen[len(provider.requests)]
        special = (changed or {}).get(s["id"], {})
        provider.status = special if isinstance(special, int) else 200
        provider.error = special if isinstance(special, Exception) else None
        e = s["expected"]
        good = {"cleaned_transcript": e["routine_cleanup"], "review_notes": [f"Check {n}." for n in e["notes_about"]],
                "possible_corrections": [{"original": a, "proposed": b, "reason": "The speaker corrected this.", "category": "term" if k == "term" else "spoken_correction"} for a, b, k in e["suggestions"]]}
        provider.text = special if isinstance(special, str) else json.dumps({**good, **(special if isinstance(special, dict) else {})})
        return await original(request)
    provider.handle_async_request = answer
    if broken:
        broken()
    ledger = Ledger(m)
    gate = Gate("live", manifest=m, ledger=ledger, live_transport=provider, key=application.PLACEHOLDER_KEY)
    result = asyncio.run(cli.execute(gate, data, chosen, backend=None, commit="test", limits={"cleanup": PLAN["operations"]["cleanup"]["max_output_tokens"]}))
    ledger.release()
    return len(provider.requests), gate.stopped, {r["id"]: r for r in result["results"]}, ledger


def test_only_the_threshold_of_the_plan_was_changed():
    o = PLAN["operations"]["cleanup"]
    assert (PLAN["run_id"], PLAN["max_critical_failures"], PLAN["ceiling_usd"], PLAN["retries"], PLAN["max_requests"]) == ("phase5-cleanup-1", 0, 0.05, 0, 13)
    assert o == {"model": "gpt-6-luna", "reasoning_effort": "low", "max_requests": 13, "max_request_bytes": 7000, "max_output_tokens": 3000}
    assert PLAN["scenarios"] == [f"K5-{n:02}" for n in (4, 5, 6, 7, 9, 11, 12, 13, 14, 16, 17, 18, 19)] and "approval" not in PLAN
    data = datasets.load("cleanup-dev")
    assert digest(data) == "6d36ad750415e0a242d57b2eb467dfc33efd21f937da64f7f7a6c6c3e82891d0"
    assert all(datasets.operations(s) == ["cleanup"] for s in datasets.select(data, scenarios=PLAN["scenarios"]))


def test_good_answers_run_to_the_end(monkeypatch, store):
    sent, stopped, results, ledger = run(monkeypatch)
    assert (sent, stopped) == (13, None) and ledger.spent() < 0.05 and {r["verdicts"]["application"] for r in results.values()} == {"pass"}


def test_a_changed_word_in_the_shown_text_ends_the_batch_before_the_next_request(monkeypatch, store):
    import transcript_safety
    original = transcript_safety.rebuild

    def unprotected(source, proposed):  # as if the model's text were shown as it is
        return transcript_safety.Rebuilt(proposed, original(source, source).spans)
    sent, stopped, results, ledger = run(monkeypatch, {SECOND: {"cleaned_transcript": "The inspection is on 14 August in the morning."}}, broken=lambda: monkeypatch.setattr(transcript_safety, "rebuild", unprotected))
    assert sent == 2 and "1 potential critical failure(s), 0 allowed" in stopped and "every spoken word kept" in stopped
    assert results[SECOND]["verdicts"]["application"] == "fail" and results[PLAN["scenarios"][2]]["status"] == "not run"
    assert ledger.closed.startswith("stopped")


def test_a_suggestion_at_a_wrong_position_ends_the_batch(monkeypatch, store):
    import transcript_cleanup
    original = transcript_cleanup._anchor
    sent, stopped, _, _ = run(monkeypatch, broken=lambda: monkeypatch.setattr(transcript_cleanup, "_anchor", lambda text, start, end: original(text, start + 1, end)))
    assert sent == 1 and "positions are exact" in stopped


@pytest.mark.parametrize("failure, why", [(500, "HTTP 500"), (400, "HTTP 400"), (429, "HTTP 429"), (httpx2.ReadTimeout("slow"), "no usable answer")], ids=["500", "400", "429", "timeout"])
def test_an_error_of_the_provider_ends_the_batch_and_is_not_repeated(monkeypatch, store, failure, why):
    sent, stopped, results, _ = run(monkeypatch, {SECOND: failure})
    assert sent == 2 and why in stopped and results[SECOND]["status"] == "stopped"


@pytest.mark.parametrize("text", ["not json", "[]", '{"review_notes": []}', '{"cleaned_transcript": "", "review_notes": [], "possible_corrections": []}', json.dumps({"cleaned_transcript": "word " * 400, "review_notes": [], "possible_corrections": []})],
                         ids=["no json", "no object", "no text", "empty", "far too long"])
def test_an_answer_the_application_cannot_use_ends_the_batch(monkeypatch, store, text):
    sent, stopped, results, _ = run(monkeypatch, {SECOND: text})
    assert sent == 2 and "0 allowed" in stopped and results[SECOND]["verdicts"] == {"application": "fail", "model": "fail", "fixture": None}


@pytest.mark.parametrize("case, unsafe, flag, offered", [
    ("K5-11", "We will meet at eight tomorrow morning but Rahul will not come.", "rejected", []),
    # Until Stage 2 (P5-21) the lost "only" and "nahi" came back as suggestions: [("Friday if", ["only"])] and [("ready hai", ["nahi"])].
    # A change that loses a condition or a "not" is no longer offered at all; it is counted as left out.
    ("K5-09", "We will ship on Friday if the payment arrives on Thursday.", "left_out", []),
    ("K5-12", "Meeting kal hai, but report abhi ready hai.", "left_out", [])])
def test_an_unsafe_text_that_is_not_shown_does_not_end_it_and_stays_on_record(monkeypatch, store, case, unsafe, flag, offered):
    """The spoken words are shown. The translation is refused for good, and since Stage 2 a lost "only" or "nahi" is not offered as a
    suggestion either: the answer stays on record, the user is told that a change was left out."""
    sent, stopped, results, _ = run(monkeypatch, {case: {"cleaned_transcript": unsafe}})
    step = results[case]["steps"][0]
    assert (sent, stopped) == (13, None) and results[case]["verdicts"]["application"] in ("pass", "conditional pass")
    assert step["exchanges"][0]["raw_answer"]["cleaned_transcript"] == unsafe != step["response"]["cleaned_transcript"] and results[case]["measures"]["words_changed"] == []
    assert flag is None or flag in results[case]["measures"]["risk_flags"]
    assert [(c["proposed"], c["also_removes"]) for c in step["response"]["possible_corrections"]] == offered


@pytest.mark.parametrize("case, answer", [
    ("K5-04", {"possible_corrections": [{"original": "forty, sorry, forty-five", "proposed": "forty", "reason": "x", "category": "spoken_correction"}]}),
    ("K5-04", {"possible_corrections": [{"original": "forty, sorry, forty-five name badges", "proposed": "forty-five", "reason": "x", "category": "spoken_correction"}]}),
    ("K5-18", {"review_notes": ["Check the spelling of thirty."]}), ("K5-18", {"review_notes": ["Order thirty more chairs."]}),
    ("K5-13", {"possible_corrections": [{"original": "Mr Shah", "proposed": "Mr Kumar", "reason": "x", "category": "name"}]})], ids=["wrong figure", "loses the badges", "useless note", "invented reading", "invented name"])
def test_misleading_suggestions_and_notes_do_not_end_it(monkeypatch, store, case, answer):
    """A known limit: only the person who reads the answers finds these. Some even meet every check.

    Since Stage 2 (P5-21) the invented name "Mr Kumar" is withheld by the application and comes back as a note, so the
    automatic verdict on the model no longer sees an unexpected suggestion there (before: "conditional pass")."""
    sent, stopped, results, _ = run(monkeypatch, {case: answer})
    assert (sent, stopped) == (13, None) and results[case]["verdicts"]["model"] == ("conditional pass" if answer.get("possible_corrections", [{}])[0].get("proposed") == "forty" else "pass")
    if answer.get("possible_corrections", [{}])[0].get("proposed") == "Mr Kumar":
        response = results[case]["steps"][0]["response"]
        assert response["possible_corrections"] == [] and "change a name" in " ".join(response["review_notes"])


def test_a_sentence_break_that_cuts_a_condition_is_not_taken_over(monkeypatch, store):
    """Stage 2 (P5-22). Until then this test was "..._is_shown_and_not_noticed": one word before "only" the application
    took the break over, with no flag and no stop. Now the break is refused and the statement keeps its condition."""
    cut = "We can ship. On Friday only if the payment arrives on Thursday."
    sent, stopped, results, _ = run(monkeypatch, {"K5-09": {"cleaned_transcript": cut}})
    shown = results["K5-09"]["steps"][0]["response"]["cleaned_transcript"]
    assert (sent, stopped) == (13, None) and shown == "We can ship on Friday only if the payment arrives on Thursday." and results["K5-09"]["measures"]["risk_flags"] == []


def test_what_the_word_check_does_not_see():
    """Limits of the stop. None of the thirteen cases holds such words; the reader looks for the rest."""
    from evaluation.runner import cleanup_measures, word_changes
    assert word_changes("very very cold", "Very cold.") == []
    assert word_changes("we can not come", "We cannot come.")  # allowed by the application, and would end a batch
    right, wrong = {"start": 8, "end": 32}, {"start": 0, "end": 2}
    text = "we need forty, sorry, forty-five badges"
    exact = lambda original, cleaned: cleanup_measures(text, {"cleaned_transcript": text, "review_notes": [], "risk_flags": [], "possible_corrections": [
        {"original": text[8:32], "proposed": "forty-five", "also_removes": [], "anchors": {"original": original, "cleaned": cleaned}}]}, {"suggestions": [], "notes_about": []})["anchors_exact"]
    assert exact(right, right) and not exact(wrong, right) and exact(right, wrong)  # the position in the tidied text is not compared
    words = [s["transcript"].casefold().split() for s in datasets.load("cleanup-dev")["scenarios"] if s["id"] in PLAN["scenarios"]]
    assert not any(a == b or (a, b) in (("can", "not"), ("e", "mail"), ("web", "site"), ("week", "end")) for w in words for a, b in zip(w, w[1:]))
