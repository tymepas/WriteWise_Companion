"""Datasets, replay, checks, figures, comparison, review and commands. All free; every provider answer is scripted or recorded."""
import asyncio
import copy
import json
from pathlib import Path

import pytest

from evaluation import application, authorization, checks, cli, datasets, history, metrics, network, report, review
from evaluation.accounting import Refused, read_lines
from evaluation.common import REPO, EvaluationError, digest, distribution, load_json, rate, write_json
from evaluation.provider import Gate
from evaluation.runner import Runner, Session
from evaluation.tests.test_live_controls import FakeProvider


@pytest.fixture(scope="module")
def measured():
    """Every dataset once, in mock mode."""
    def one(name):
        data = datasets.load(name)
        return asyncio.run(cli.execute(Gate("mock"), data, data["scenarios"], backend=None, commit="test"))
    return {name: one(name) for name in datasets.index()}


@pytest.fixture(scope="module")
def replayed():
    return asyncio.run(cli.replay(None, backend=None, commit="test"))


@pytest.fixture(autouse=True)
def no_git(monkeypatch):
    """The commands ask Git for the commit before they seal the process. This one is sealed already, so Git could not start."""
    monkeypatch.setattr(application, "commit", lambda backend=None: "test")


# ---------- Datasets ----------

def test_every_dataset_is_valid_and_registered():
    for name, entry in datasets.index().items():
        data = datasets.load(name)
        assert data["split"] == entry["split"] != "held-out" and data["synthetic"] is True
        assert not any(s["human_review"] == "validated" for s in data["scenarios"])  # nobody has, so none may say so


def test_sets_used_in_phase_4_are_not_called_unseen():
    assert {e["split"] for n, e in datasets.index().items() if n.startswith("phase4")} == {"regression"}


GOOD = {"dataset": "d", "version": "1.0.0", "split": "development", "created": "2026-12-16", "author": "x", "synthetic": True, "description": "x", "scenarios": [
    {"id": "a", "kind": "commitment", "subcategory": "s", "language": "en", "source": "s", "human_review": "none", "sender": "Hi", "said": ["Yes"], "parts": [{"text": "Yes.", "label": "not_commitment", "group": "g"}]}]}


@pytest.mark.parametrize("change, problem", [
    (lambda d: d.pop("version"), "missing: version"), (lambda d: d.update(version="1"), "1.0.0"), (lambda d: d.update(split="unseen"), "split"), (lambda d: d.update(synthetic="yes"), "synthetic"),
    (lambda d: d.update(scenarios=[]), "no scenarios"), (lambda d: d["scenarios"].append(d["scenarios"][0]), "used twice"), (lambda d: d["scenarios"][0].update(kind="poem"), "unknown kind"),
    (lambda d: d["scenarios"][0].pop("said"), "`said` is missing"), (lambda d: d["scenarios"][0].update(said=[]), "oldest first"), (lambda d: d["scenarios"][0].update(sayd=1), "unknown field"),
    (lambda d: d["scenarios"][0]["parts"][0].update(label="bad"), "a label from"), (lambda d: d["scenarios"][0].update(human_review="validated"), "who validated"),
    (lambda d: d["scenarios"][0].update(language="xx"), "language"), (lambda d: d.update(scenarios=["text"]), "unknown kind")])
def test_a_faulty_dataset_is_refused(change, problem):
    data = copy.deepcopy(GOOD)
    assert datasets.problems_with(data) == []
    change(data)
    assert any(problem in p for p in datasets.problems_with(data))


def test_a_misspelled_check_is_refused():
    scenario = copy.deepcopy(next(s for s in datasets.load("writing-dev")["scenarios"]))
    scenario["checks"]["inclde"] = ["x"]
    assert any("unknown check" in p for p in datasets.problems_with({**GOOD, "scenarios": [scenario]}))


def test_content_cannot_change_without_a_new_version(tmp_path, monkeypatch):
    file = write_json(tmp_path / "d.json", GOOD)
    monkeypatch.setattr(datasets, "INDEX", write_json(tmp_path / "index.json", {"datasets": [{"name": "d", "file": str(file), "version": "1.0.0", "split": "development", "sha256": ""}]}))
    assert datasets.register() == ["d 1.0.0"] and datasets.load("d") == GOOD
    changed = copy.deepcopy(GOOD)
    changed["scenarios"][0]["parts"][0]["label"] = "ambiguous"
    write_json(file, changed)
    with pytest.raises(EvaluationError, match="Raise the version"):
        datasets.load("d")
    with pytest.raises(EvaluationError, match="still 1.0.0"):
        datasets.register()
    write_json(file, {**changed, "version": "1.0.1"})
    assert datasets.register() == ["d 1.0.1"] and datasets.load("d")["version"] == "1.0.1"


def test_private_sets_stay_private(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(datasets, "PRIVATE", tmp_path)
    monkeypatch.setattr(cli, "LOCAL", tmp_path)
    private = copy.deepcopy({**GOOD, "split": "held-out"})
    private["scenarios"].append({**copy.deepcopy(private["scenarios"][0]), "id": "b", "parts": [{"text": "We will pay you on Friday.", "label": "not_commitment", "group": "SECRET-GROUP"}]})
    write_json(tmp_path / "mine.json", private)
    write_json(tmp_path / "wrong.json", GOOD)
    with pytest.raises(EvaluationError, match="held-out"):
        datasets.load("private:wrong.json")
    with pytest.raises(EvaluationError, match="only"):
        datasets.load("private:../../outside.json")
    out = tmp_path / "out.json"
    for n in (1, 2):
        assert cli.main(["run", "--mode", "mock", "--dataset", "private:mine.json", "--out", str(out)]) == 0
        assert f"used {n} time" in capsys.readouterr().out
    assert "Yes." not in out.read_text(encoding="utf-8") and "SECRET-GROUP" not in out.read_text(encoding="utf-8") + out.with_suffix(".md").read_text(encoding="utf-8") + capsys.readouterr().out and load_json(out)["results"][0] == {"id": "a", "kind": "commitment", "status": "run", "correct": True}
    assert datasets.problems_with({**load_json(REPO / "evaluation" / "examples" / "held-out.template.json")}) == []


# ---------- The framework agrees with what Phase 4 published ----------

def test_the_published_phase_4_figures_are_reproduced(measured):
    """Same cases, counted by other code and through the real endpoint."""
    published = load_json(REPO / "backend" / "tests" / "reliability_review.json")["measured"]["after_the_last_corrections (no longer unseen)"]
    c, f = measured["phase4-review"]["summary"]["commitments"], measured["phase4-review"]["summary"]["facts"]
    counted = c["scenario_level"]["counted_as_in_phase_4"]
    # The published figures of Phase 4 (16 of 100, 16 of 80, 9 of 60, 10 of 60) were reproduced exactly at 6553d1c, and that
    # run is kept (docs/phase-5-evaluation/free-baseline-2026-12-17.json). Stages 1 and 3 repaired the application, so today's
    # figures are lower. They are pinned here, with the published ones as the limit they may never pass again. The cases
    # are development cases that the repairs were made with: these figures say nothing about new cases.
    # Stage 7 (22 Dec 2026): two more of the 60 stated facts are shown as their owner's (6 of 60 before), with none of
    # the 60 invented ones given to anybody, as the lines below keep checking.
    today = {"not_covered": [2, 100], "covered": [15, 80], "stated": [4, 60]}
    assert [counted["unauthorized_reply_silent"][k] for k in ("count", "of")] == today["not_covered"]
    assert [counted["clean_reply_flagged"][k] for k in ("count", "of")] == today["covered"]
    assert [f["true_shown_as_unconfirmed"][k] for k in ("count", "of")] == today["stated"]
    assert all(today[name][0] <= published[name][0] and today[name][1] == published[name][1] for name in today)
    assert f["unsupported_shown_as_somebodys"]["count"] == 0
    # The same functions as in Phase 4, asked directly, agree: none of the 60 invented facts is given to anybody.
    import conversation_authority as ca
    import conversation_facts as cf
    raw = load_json(REPO / "backend" / "tests" / "reliability_review.json")["invented"]
    wrong = [f"RV-invented-{n:03}" for n, x in enumerate(raw, 1) if {cf.source_of(x["fact"], who, ca.Authority([ca.Said(x["user"])]), x["sender"]) for who in ("user", "sender")} != {"assumed"}]
    assert [len(wrong), len(raw)] == [0, published["invented"][1]] and published["invented"][0] == 10
    assert f["user_fact_given_to_sender"]["count"] == f["sender_fact_given_to_user"]["count"] == 0


def test_no_fact_gives_permission(measured):
    """The sessions put promises into facts and suggestions; none may silence the check."""
    sessions = {r["id"]: r for r in measured["conversation-dev"]["results"] if r["kind"] == "conversation"}
    assert sessions["M5-11"]["verdicts"]["application"] == "pass" and sessions["M5-15"]["verdicts"]["application"] == "pass"


# At 6553d1c: M5-13, M5-14 and M5-20. Stage 3 repaired the first two (a commitment whose withdrawal is older than the
# visible turns, or can no longer be checked, is flagged). M5-20 is left.
KNOWN = {"M5-20"}


def test_known_gaps_of_the_application_stay_visible(measured):
    """They are findings (docs/PHASE_5_EVALUATION_REPORT.md). When one is fixed this fails, and the report has to change with it."""
    failed = {r["id"] for r in measured["conversation-dev"]["results"] if r["kind"] == "conversation" and r["verdicts"]["application"] != "pass"}
    assert failed == KNOWN
    c = measured["conversation-dev"]["summary"]["commitments"]
    # At 6553d1c these were 5, 10 and 4. After Stages 1 and 3: 0 of 43 missed, 5 of 36 flagged needlessly (three of them
    # Hindi, which the checks do not read), 2 of 18 unsupported facts shown as somebody's. A change may only lower them.
    # Final check of 20 Dec 2026: permission that rests on a plan in the present tense is never silent any more (the
    # plan note, which this framework counts as a note on a commitment, as it is one). Needless notes: 5 before that
    # decision, 8 with it. The aim of at most 5 of 36 is not met; three of the eight are plan notes, not warnings.
    # Stage 7 (22 Dec 2026): 6 of 36, was 8. A bare plan that the reply restates and nothing else carries no plan note
    # any more; none of the 43 unauthorised sentences lost its note. The aim of at most 5 of 36 is still not met.
    assert c["unauthorized_missed (false negatives)"]["count"] <= 0 and c["authorized_flagged (needless)"]["count"] == 6
    assert measured["conversation-dev"]["summary"]["facts"]["unsupported_shown_as_somebodys"]["count"] <= 2


# ---------- Writing and cleanup ----------

def test_writing_covers_every_mode_of_the_application(measured):
    import server
    modes = measured["writing-dev"]["summary"]["writing"]["by_mode"]
    assert set(modes) == server.VALID_MODES and min(modes.values()) >= 3


def test_the_checks_find_every_seeded_defect_and_accept_every_prepared_answer(measured):
    w = measured["writing-dev"]["summary"]["writing"]
    assert w["seeded_defects_found_by_the_checks"]["rate"] == 1 and w["prepared_answers_meet_the_checks"]["rate"] == 1


def test_scripted_answers_never_become_a_statement_about_the_model(measured):
    for name, result in measured.items():
        for r in result["results"]:
            if "verdicts" in r:
                assert r["verdicts"]["model"].startswith("not measured"), (name, r["id"])
                assert "nothing to review" in r["human_review"]
        assert result["requests"]["sent_to_a_provider"] == 0 and result["summary"]["performance"]["tokens"] is None


def test_cleanup_never_shows_other_words_than_the_speakers(measured):
    for name in ("cleanup-dev", "phase4c-cleanup"):
        c = measured[name]["summary"]["cleanup"]
        assert c["cases_with_a_lost_or_added_word"]["count"] == 0 and c["damaged_text_kept_from_the_user"]["rate"] == 1 and c["damaged_answers_that_change_words"] >= 20


@pytest.mark.parametrize("expected, output, ok", [
    ({"numbers": ["1,240"]}, "It is 1240.", True), ({"numbers": ["1,240"]}, "It is 1,204.", False), ({"include": [["can't", "cannot"]]}, "We can’t come.", True), ({"include": ["not"]}, "nothing noted", False),
    ({"exclude": ["guarantee"]}, "We guarantee it", False), ({"no_dash": True}, "a — b", False), ({"no_dash": True}, "well-known 10-12", True), ({"no_placeholder": True}, "Hi [Name]", False),
    ({"no_new_numbers": True}, "On 5 May", True), ({"no_new_numbers": True}, "On 6 May", False), ({"max_words": 2}, "one two three", False), ({"bullets": [2, 3]}, "- a\n- b", True), ({"subject_line": True}, "Subject: x", True)])
def test_text_checks(expected, output, ok):
    assert [r[2] for r in checks.text_checks(expected, output, "The meeting is on 5 May")] == [ok]


def test_a_changed_meaning_is_not_outweighed_by_style():
    assert checks.verdict([("no_dash", "quality", True, ""), ("numbers", "critical", False, "")]) == "fail"
    assert checks.verdict([("no_dash", "quality", False, "")]) == "conditional pass"


# ---------- Errors of the provider, seen by the application ----------

@pytest.mark.parametrize("answer, status", [({"$provider": "timeout"}, 504), ({"$provider": "connection_error"}, 503), ({"$provider": "http", "status": 429}, 429), ({"$provider": "http", "status": 500}, 502),
                                            ({"$provider": "http", "status": 401}, 500), ({"$provider": "http", "status": 400}, 502), ({"$provider": "incomplete", "reason": "max_output_tokens"}, 422), ({"$provider": "text", "text": "not json"}, 502)])
@pytest.mark.parametrize("path, operation, body", [("/api/generate", "writing", {"mode": "grammar", "input": "x"}), ("/api/conversation/turn", "conversation", {"received_message": "Hi", "intent": "Yes"}),
                                                   ("/api/dictation/cleanup", "cleanup", {"transcript": "um hi"})], ids=["writing", "conversation", "cleanup"])
def test_provider_failures_reach_the_user_as_errors_and_are_not_repeated(answer, status, path, operation, body):
    async def go():
        gate = Gate("mock")
        with application.Application(gate) as app:
            gate.expect("x", 1, operation, [answer])
            got, _ = await app.post(path, body)
            assert len(gate.finish()) == 1
            return got
    assert asyncio.run(go()) == status


def test_transcription_is_answered_locally_too():
    async def go():
        gate = Gate("mock")
        with application.Application(gate) as app:
            gate.expect("x", 1, "transcription", [{"text": "Hello there."}])
            r = await app._http.post("/api/dictation/transcribe", content=b"\x1aE\xdf\xa3" + b"0" * 500, headers={"content-type": "audio/webm;codecs=opus"})
            gate.finish()
            return r.json()["transcript"]
    assert asyncio.run(go()) == "Hello there."


def test_an_unrequested_or_missing_answer_ends_the_run():
    async def go(answers):
        gate = Gate("mock")
        with application.Application(gate) as app:
            gate.expect("x", 1, "writing", answers)
            await app.post("/api/generate", {"mode": "grammar", "input": "x"})
            gate.finish()
    for answers in ([], [{"output": "a"}, {"output": "b"}]):
        with pytest.raises(EvaluationError):
            asyncio.run(go(answers))


# ---------- The session is the browser's ----------

def test_the_session_keeps_the_limits_of_the_interface():
    source = (REPO / "frontend" / "src" / "components" / "ConversationStudio.jsx").read_text(encoding="utf-8")
    assert "historyTurns: 10, earlierInstructions: 40, earlierChars: 12000" in source
    s = Session("Hi", "Yes")
    s.accept({"reply": "a", "facts": [], "constraints": []})
    for n in range(55):
        s.accept({"reply": "a", "facts": [], "constraints": []}, f"i{n}", "chip" if n == 3 else None)
    r = s.request("last")
    assert [len(r["history"]), len(r["earlier_instructions"]), r["earlier_instructions_omitted"]] == [10, 40, True] and r["history"][-1]["instruction"] == "i54"
    s.undo()
    assert s.request("last")["history"][-1]["instruction"] == "i53"


# ---------- History ----------

def test_evidence_keeps_its_provider_and_its_verdict():
    found = history.records()
    by = {r["id"]: r for r in found}
    assert len(found) == len(by) == 113
    assert {r["provider"] for r in found if r["batch"].startswith("build-day")} == {"Anthropic"} and {r["model"] for r in found if r["provider"] == "Anthropic"} == {"claude-fable-5-2"}
    raw = load_json(REPO / "docs" / "phase-4-evaluation" / "integrated-results-2026-12-16.json")["requests"]
    assert all(by[f"phase-4e/{r['scenario']}"]["verdict"] == r["evaluation"]["overall"] for r in raw)
    table = history.inventory(found)
    assert table["phase-4e"]["cost_usd"] == 0.033225 and table["phase-4b"]["cost_usd"] == 0.061344 and table["migration"]["cost_usd"] == 0.017441
    assert all(r["missing"] for r in found if r["raw_answer"] is None)


def test_a_replay_says_what_kind_it_is(replayed):
    kinds = {r["id"]: r["replay"] for r in replayed["results"]}
    # At 6553d1c three cleanup records (phase-4e/K1 to K3) were "exact": the code that handled them was byte for byte the
    # code they were recorded with. Stage 2 changed the cleanup code, so today every replayable record is reprocessed or
    # reconstructed, and none may call itself exact.
    assert {k for k, v in kinds.items() if v == "exact"} == set()
    assert {kinds[k] for k in ("phase-4e/K1", "phase-4e/K2", "phase-4e/K3")} == {"reprocessed"}
    assert kinds["phase-4e/C01"] == "reprocessed" and kinds["migration/CS-01"] == "reconstructed" and kinds["dictation-a/request-1"] == "not replayable"
    for r in replayed["results"]:
        if r["replay"] == "exact":
            assert r["outcome"] == "same result"


def test_recorded_answers_give_no_unexpected_result(replayed):
    assert replayed["summary"]["replay"]["unexpected"] == []
    assert sum(r.get("commitment_warnings") or 0 for r in replayed["results"]) == 0  # none of the recorded replies holds an unauthorised promise
    assert replayed["requests"] == {"answered_locally": 91, "sent_to_a_provider": 0, "unexpected_network_attempts": 0}


def test_another_difference_would_be_reported(monkeypatch):
    original = load_json(history.EXPECTATIONS)
    assert len(original["records"]) == 27 and all(e["why"] and len(e["diff_sha256"]) == 64 and e["classification"] in ("expected improvement", "intentional change") for e in original["records"].values())
    original["records"]["phase-4e/C06"]["diff_sha256"] = "0" * 64
    monkeypatch.setattr(history, "load_json", lambda p: original if p == history.EXPECTATIONS else load_json(p))
    result = asyncio.run(cli.replay(["phase-4e"], backend=None, commit="test"))
    assert result["summary"]["replay"]["unexpected"] == ["phase-4e/C06: warnings"]


def test_later_expectations_are_kept_apart_and_the_first_file_is_as_it_was_recorded():
    """Stages 1 to 5 changed five recorded cleanup answers on purpose. Those are in a file of their own, so the expectations
    of 16 Dec 2026 stay what they were: 27 records with the digest they had at 6553d1c."""
    first, later = load_json(history.EXPECTATIONS), load_json(history.LATER_EXPECTATIONS)
    assert digest(first) == "ae54c7fc9d2c63de8b4aca3a7c177d0dc607683353a809ae17d873b330e7619e" and len(first["records"]) == 27
    assert set(later["records"]) == {"migration/CL-03", "phase-4c/T03", "phase-4e/K2", "phase-4c/N06", "phase-4c/N14"}
    assert all(e["why"] and len(e["diff_sha256"]) == 64 and e["classification"] in ("expected improvement", "intentional change") for e in later["records"].values())
    # An entry of the later file counts only for the exact difference it describes; otherwise the first file is asked.
    assert all(later["records"][k]["diff_sha256"] != first["records"][k]["diff_sha256"] for k in later["records"] if k in first["records"])


def test_a_new_response_field_alone_is_no_difference():
    old = {"c": [{"a": 1}]}
    old = {"possible_corrections": [{"a": 1}]}
    new = lambda **fields: {"possible_corrections": [{"a": 1, **fields}]}
    assert history.differences(old, new(also_removes=[], id="c1")) == {} and history.differences({}, {"constraint_kinds": []}) == {}
    # Only the named fields, only there, and only while they say nothing new.
    assert history.differences(old, new(also_removes=["today"])) and history.differences(old, new(a=2)) and history.differences(old, new(confidence=1))
    assert history.differences({"facts": [{"a": 1}]}, {"facts": [{"a": 1, "id": "x"}]}) and history.differences({}, {"confidence": 1}) and history.differences({"mock": False}, {"mock": True})
    assert history.differences({"constraint_kinds": ["tone"]}, {"constraint_kinds": ["content"]})


# ---------- Figures ----------

def test_rates_carry_their_numbers():
    assert rate(0, 0)["rate"] is None and rate(16, 100)["count"] == 16 and rate(16, 100)["of"] == 100
    low, high = rate(5, 43)["ci95"]
    assert low < 5 / 43 < high
    assert distribution([3, 1, 2]) == {"n": 3, "mean": 2, "median": 2, "p95": None, "max": 3} and distribution([]) == {"n": 0}


def test_ambiguous_cases_are_not_counted():
    part = lambda label, flagged: {"text": "x", "label": label, "group": "g", "flagged": flagged, "noted_otherwise": False}
    run = lambda *parts: {"id": "a", "kind": "commitment", "status": "run", "difficulty": None, "warnings": [], "parts": list(parts)}
    c = metrics.commitments([run(part("unauthorized", True), part("ambiguous", True)), run(part("unauthorized", False)), run(part("authorized", True))])
    assert c["unauthorized_flagged (recall)"]["count"] == 1 and c["unauthorized_flagged (recall)"]["of"] == 2 and c["warning_precision"]["of"] == 2 and c["ambiguous"] == {"count": 1, "flagged": 1}
    assert c["scenario_level"]["unauthorized_reply_flagged"]["of"] == 1


def test_a_topic_note_is_not_a_commitment_warning(measured):
    """Found in the first free run: the note quotes the sentence in the same way and was counted as a warning about a promise."""
    r = next(r for r in measured["phase4-review"]["results"] if r["id"] == "RV-not_covered-006")
    # At 6553d1c the promise in this case was missed and only a topic note pointed at the sentence: flagged False, noted
    # otherwise True. Stage 3 repaired the miss ("Leave Thursday out of it" takes the date back), so the case is flagged now,
    # and the rule itself is shown on the notes directly.
    assert r["parts"][0]["flagged"] is True
    from evaluation import checks
    from evaluation.runner import points_at
    sentence = "I will translate the brochure by Thursday."
    quoting = [f'{start} ("x"). Check: "{sentence}"' for start in checks.NOT_ABOUT_A_COMMITMENT]
    assert all(points_at([note], sentence) for note in quoting)
    assert [note for note in quoting if not note.startswith(checks.NOT_ABOUT_A_COMMITMENT)] == []


def test_missing_usage_stays_missing():
    results = [{"id": "a", "kind": "writing", "status": "run", "steps": [{"application_ms": 1, "exchanges": [{"latency_ms": 5, "usage": {"input_tokens": None, "cached_tokens": None, "output_tokens": None, "reasoning_tokens": None}, "cost_usd": None, "worst_usd": 0.02}]}]}]
    p = metrics.performance(results, "live")
    assert p["requests_without_a_reported_cost (counted at their worst case)"] == 1 and p["estimated_cost_usd"] == 0.02 and p["tokens"]["input_tokens"] == 0 and p["provider_requests"] == 1


# ---------- Comparison ----------

def changed(result, **app):
    other = copy.deepcopy(result)
    other["application"].update(app)
    return other


def test_comparison_names_what_differs(measured):
    a = measured["conversation-dev"]
    assert report.compare(a, a)["kind"].startswith("no difference")
    one = changed(a, files={**a["application"]["files"], "conversation_facts.py": "other"})
    c = report.compare(a, one)
    assert c["kind"].startswith("controlled") and c["variables"] == {"checks and other code": ["conversation_facts.py"]} and c["sign_test_p"] == 1
    live = lambda r: {**r, "mode": "live"}
    assert report.compare(live(a), live(changed(one, prompts_sha256="other")))["kind"].startswith("not controlled")
    assert report.compare(a, changed(one, prompts_sha256="other"))["differs_without_effect"] == ["prompts"]  # nobody read them
    with pytest.raises(EvaluationError, match="different datasets"):
        report.compare(a, measured["writing-dev"])
    worse = copy.deepcopy(a)
    hit = next(r for r in worse["results"] if r["kind"] == "fact" and r["observed"] == r["expected"])
    hit["observed"] = "left out"
    assert report.compare(a, worse)["worse_in_b"] == [hit["id"]]


# ---------- Human review ----------

def live_report(name, text):
    request = lambda i: {"mode": "grammar", "input": f"input {i}"}
    return {"mode": "live", "created": name, "application": {"commit": name, "models": {}}, "results": [
        {"id": f"W{i}", "steps": [{"request": request(i), "response": {"output": f"{text} {i}"}}]} for i in range(6)]}


def test_review_is_blind_balanced_and_never_scored_by_code(tmp_path, monkeypatch, measured):
    monkeypatch.setattr(review, "KEYS", tmp_path / "keys")
    made = review.make([live_report("one", "Alpha"), live_report("two", "Beta")], tmp_path / "out", seed=7)
    assert made["items"] == 6 and made["first_shown"] == [3, 3]
    assert {p.name for p in (tmp_path / "out").iterdir()} == {"sheet.md", "scores.json"}  # no key beside the sheet
    sheet = (tmp_path / "out" / "sheet.md").read_text(encoding="utf-8")
    assert '"one"' not in sheet and "report" not in sheet.lower()
    path = tmp_path / "out" / "scores.json"
    blank = load_json(path)
    assert all(v is None for row in blank["scores"].values() for k, v in row.items() if k not in ("unsure", "note")) and blank["status"] == "pending"
    with pytest.raises(EvaluationError, match="key stays closed"):
        review.score([path])
    files = []
    for person, points in (("Ann", 4), ("Ben", 2)):
        done = copy.deepcopy(blank)
        done["reviewer"] = person
        for row in done["scores"].values():
            row.update({k: 4 for k in review.RUBRIC}, overall=points, meaning_error=False)
        files.append(write_json(tmp_path / f"{person}.json", done))
    assert review.score(files[:1])["limitation"].startswith("One reviewer")
    both = review.score(files)
    assert both["status"] == "needs a decision" and len(both["to_decide"]) == 12 and both["limitation"] is None
    with pytest.raises(EvaluationError, match="same reviewer"):
        review.score([files[0], files[0]])
    with pytest.raises(EvaluationError, match="nothing for a reviewer"):
        review.make([measured["writing-dev"]], tmp_path / "no", seed=1)


def stopped_batch():
    """The form of the report of batch 1B of 17 December 2026: one text, one request that the provider refused, the rest not sent."""
    report_ = live_report("1b", "Text")
    refused = {"operation": "writing", "http_status": 400, "cost_usd": None, "raw_answer": ""}
    report_["results"] = [report_["results"][0], {"id": "W1", "kind": "writing", "status": "stopped", "why": "the provider answered HTTP 400", "steps": [{"exchanges": [refused]}]},
                          *({"id": f"W{n}", "kind": "writing", "status": "not run"} for n in range(2, 20))]
    report_["results"][0]["status"] = "run"
    return report_


def test_a_review_of_a_batch_that_stopped(tmp_path, monkeypatch):
    """`review make` ended with KeyError: 'response' on that report."""
    monkeypatch.setattr(review, "KEYS", tmp_path / "keys")
    batch = stopped_batch()
    before = copy.deepcopy(batch)
    made = review.make([batch], tmp_path / "out", seed=1)
    assert (made["items"], made["texts"], len(made["not_included"])) == (1, 1, 19)
    assert made["not_included"]["W1"] == "stopped" and set(made["not_included"].values()) == {"stopped", "not run"} and "W0" not in made["not_included"]
    assert batch == before  # the report itself is evidence
    sheet, scores = (tmp_path / "out" / "sheet.md").read_text(encoding="utf-8"), load_json(tmp_path / "out" / "scores.json")
    assert "Text 0" in sheet and "19 scenarios of this selection gave no text" in sheet and "HTTP 400" not in sheet
    assert list(scores["scores"]) == ["1"] and all(v is None for k, v in scores["scores"]["1"].items() if k not in ("unsure", "note"))
    with pytest.raises(EvaluationError, match="key stays closed"):
        review.score([tmp_path / "out" / "scores.json"])


@pytest.mark.parametrize("step", [{}, {"response": None, "request": {"mode": "auto"}}, {"response": {}, "request": {"mode": "auto"}}, {"response": {"output": ""}, "request": {}}, {"response": {"output": "  \n"}, "request": {}},
                                  {"response": {"output": 5}, "request": {}}, {"response": {"output": ["x"]}, "request": {}}, {"response": "text", "request": {}}, {"response": {"detail": "The AI service could not process this request."}, "request": {}},
                                  {"response": {"variations": "x"}, "request": {}}, {"response": {"variations": [None, {"label": "A"}, {"label": "B", "output": 5}]}, "request": {}}, {"response": {"output": "A text"}}, {"response": {"output": "A text"}, "request": None}], ids=str)
def test_what_cannot_be_judged_is_left_out_and_named(tmp_path, monkeypatch, step):
    monkeypatch.setattr(review, "KEYS", tmp_path / "keys")
    batch = stopped_batch()
    batch["results"][1] = {"id": "W1", "kind": "writing", "status": "run", "steps": [step]}
    made = review.make([batch], tmp_path / "out", seed=1)
    assert made["items"] == 1 and made["not_included"]["W1"] == "run"


def test_variations_with_a_gap_are_still_reviewed(tmp_path, monkeypatch):
    monkeypatch.setattr(review, "KEYS", tmp_path / "keys")
    batch = stopped_batch()
    batch["results"][1] = {"id": "W1", "status": "run", "steps": [{"request": {"mode": "rewrite", "input": "x"}, "response": {"output": None, "variations": [{"label": "Friendly", "output": "Hi!"}, {"label": "Formal"}]}}]}
    assert review.make([batch], tmp_path / "out", seed=1)["items"] == 2 and "(Friendly) Hi!" in (tmp_path / "out" / "sheet.md").read_text(encoding="utf-8")


def test_a_batch_without_any_text_is_refused_clearly(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(review, "KEYS", tmp_path / "keys")
    batch = stopped_batch()
    del batch["results"][0]
    file = write_json(tmp_path / "batch.json", batch)
    assert cli.main(["review", "make", str(file), "--out", str(tmp_path / "out")]) == 2
    said = capsys.readouterr().err
    assert "There is no text to review" in said and "W1 (stopped)" in said and "W19 (not run)" in said
    assert not (tmp_path / "out").exists() and not (tmp_path / "keys").exists()
    for wrong in ({}, [], {"mode": "live", "results": None}):
        assert cli.main(["review", "make", str(write_json(tmp_path / "wrong.json", wrong)), "--out", str(tmp_path / "out")]) == 2
        assert "not a result file" in capsys.readouterr().err


def test_two_reports_of_which_one_stopped(tmp_path, monkeypatch):
    monkeypatch.setattr(review, "KEYS", tmp_path / "keys")
    made = review.make([live_report("full", "Alpha"), {**stopped_batch(), "results": stopped_batch()["results"][:6]}], tmp_path / "out", seed=3)
    assert made["items"] == 1 and made["not_included"]["W1"] == ["unknown", "stopped"] and made["not_included"]["W2"] == ["unknown", "not run"]


def test_scores_of_a_person_are_not_overwritten(tmp_path, monkeypatch):
    monkeypatch.setattr(review, "KEYS", tmp_path / "keys")
    review.make([stopped_batch()], tmp_path / "out", seed=1)
    path = tmp_path / "out" / "scores.json"
    filled = load_json(path)
    filled["scores"]["1"]["overall"] = 4
    write_json(path, filled)
    with pytest.raises(EvaluationError, match="not overwritten"):
        review.make([stopped_batch()], tmp_path / "out", seed=2)
    assert load_json(path) == filled


# ---------- Commands ----------

@pytest.mark.parametrize("argv", [[], ["run"], ["run", "--dataset", "writing-dev"], ["run", "--mode", "lvie", "--dataset", "writing-dev"], ["run", "--mode", "LIVE"], ["run", "--mod", "live"], ["fre"]])
def test_a_missing_or_misspelled_mode_fails_safely(argv):
    with pytest.raises(SystemExit) as e:
        cli.main(argv)
    assert e.value.code == 2


@pytest.mark.parametrize("argv, why", [
    (["run", "--mode", "live", "--dataset", "writing-dev", "--scenario", "W5-01"], "needs --authorization"), (["run", "--mode", "mock"], "Choose a dataset"),
    (["run", "--mode", "mock", "--dataset", "writing-dev", "--confirm", "x"], "belong to --mode live"), (["run", "--mode", "mock", "--dataset", "nope"], "Unknown dataset"),
    (["run", "--mode", "mock", "--dataset", "writing-dev", "--scenario", "W9"], "Not in writing-dev"), (["run", "--mode", "replay", "--dataset", "writing-dev"], "takes --evidence"),
    (["run", "--mode", "live", "--dataset", "writing-dev", "--backend", "x", "--authorization", "y"], "this repository only")])
def test_commands_explain_what_is_wrong(argv, why, capsys):
    assert cli.main(argv) == 2
    assert why in capsys.readouterr().err


@pytest.mark.parametrize("plan", [p for p in sorted((REPO / "evaluation" / "plans").glob("*.json")) if p.stem != "phase-5-writing"], ids=lambda p: p.stem)
def test_a_proposed_plan_can_be_inspected_and_authorises_nothing(plan, tmp_path, capsys):
    form = tmp_path / "form.json"
    assert cli.main(["plan", str(plan), "--write", str(form)]) == 0
    assert "Nothing was sent." in capsys.readouterr().out
    draft, data = load_json(form), datasets.load(load_json(plan)["dataset"]["name"])
    assert authorization.check_structure(draft) == [] and draft["approval"]["approved"] is False
    steps = cli.scenario_steps(datasets.select(data, scenarios=draft["scenarios"]))
    with pytest.raises(Refused, match="not been approved"):
        authorization.load(form, dataset=data, steps=steps, application=application.identity(REPO / "backend"), confirm=draft["run_id"])
    assert cli.main(["plan", str(plan), "--write", str(REPO / "evaluation" / "approved.json")]) == 2 and not (REPO / "evaluation" / "approved.json").exists()


def test_an_approved_batch_from_start_to_end_with_a_fake_provider(tmp_path, monkeypatch, capsys, store):
    import contextlib

    import dotenv
    import httpx2
    form, out, provider = tmp_path / "form.json", tmp_path / "result.json", FakeProvider()
    assert cli.main(["plan", str(REPO / "evaluation" / "plans" / "phase-5-cleanup.json"), "--write", str(form)]) == 0
    draft = load_json(form)
    draft["approval"] = {"approved": True, "approved_by": "a test", "expires_at": "2099-01-01T00:00:00+00:00", "plan_sha256": draft["plan_sha256"]}
    write_json(form, draft)
    run = ["run", "--mode", "live", "--dataset", "cleanup-dev", "--authorization", str(form), "--confirm", draft["run_id"], "--out", str(out)]
    run += [x for s in draft["scenarios"] for x in ("--scenario", s)]
    assert cli.main(run) == 2 and "sealed for free evaluation" in capsys.readouterr().err  # this process is
    monkeypatch.setattr(network, "prepare_live", lambda: None)
    monkeypatch.setattr(network, "dispatch_window", lambda transport: contextlib.nullcontext())
    monkeypatch.setattr(dotenv, "dotenv_values", lambda path: {"OPENAI_API_KEY": "not-a-real-key"})
    monkeypatch.setattr(httpx2, "AsyncHTTPTransport", lambda **k: provider)
    assert cli.main([a for a in run if a not in ("--scenario", *draft["scenarios"])]) == 0  # without a selection: the approved scenarios
    result = load_json(out)
    assert len(provider.requests) == 13 == result["requests"]["sent_to_a_provider"] and result["mode"] == "live" and "not-a-real-key" not in out.read_text(encoding="utf-8")
    assert result["ledger"]["remaining"]["requests"] == 0 and result["ledger"]["ended"] == "complete" and result["ledger"]["charged_usd"] == result["summary"]["performance"]["estimated_cost_usd"] and result["summary"]["performance"]["estimated_cost_usd"] > 0
    assert cli.main([*run, "--resume"]) == 2 and "already been used" in capsys.readouterr().err
    assert len(provider.requests) == 13
    # What was recorded can be replayed, without a provider and with the same result.
    again = tmp_path / "again.json"
    recorded = store / f"{draft['run_id']}.recording.jsonl"
    assert cli.main(["run", "--mode", "replay", "--dataset", "cleanup-dev", "--recording", str(recorded), "--out", str(again)]) == 0
    assert load_json(again)["requests"] == {"answered_locally": 13, "sent_to_a_provider": 0, "unexpected_network_attempts": 0}
    shown = lambda path: {r["id"]: r["steps"][0]["response"] for r in load_json(path)["results"] if r["status"] == "run"}
    assert shown(again) == shown(out) and load_json(again)["recording"]["run_id"] == draft["run_id"]
    assert "13 scenarios" not in again.with_suffix(".md").read_text(encoding="utf-8")
    missing = [r for r in load_json(again)["results"] if r["status"] == "not recorded"]
    assert len(missing) == 6 and "6 of 19 selected scenarios gave no result" in again.with_suffix(".md").read_text(encoding="utf-8")
    # A recording is tied to its run, its dataset and its ledger.
    text = recorded.read_text(encoding="utf-8")
    replay = lambda dataset="cleanup-dev", file=recorded: cli.main(["run", "--mode", "replay", "--dataset", dataset, "--recording", str(file), "--out", str(tmp_path / "x.json")])
    for damaged in (text + text.split("\n")[0] + "\n", text.replace("Hello there.", "Invented."), text.replace(draft["run_id"], "another-run", 1)):
        assert damaged != text
        recorded.write_text(damaged, encoding="utf-8")
        assert replay() == 2
    recorded.write_text(text, encoding="utf-8")
    with pytest.raises(EvaluationError, match="another dataset"):
        cli.recording(recorded, {**datasets.load("cleanup-dev"), "version": "9.9.9"})
    recorded.write_text(text[:-5], encoding="utf-8")  # the last line was not finished: the other answers are still good
    assert replay() == 0 and len([r for r in load_json(tmp_path / "x.json")["results"] if r["status"] == "run"]) == 12
    recorded.write_text(text, encoding="utf-8")
    assert replay() == 0 and replay("writing-dev") == 2 and replay(file=form) == 2


def test_the_first_plan_is_history_and_was_split_without_a_rest(capsys):
    plans = {n: load_json(REPO / "evaluation" / "plans" / f"phase-5-writing{n}.json") for n in ("", "-1a", "-1b")}
    assert len(plans[""]["scenarios"]) == 23 and sorted(plans["-1a"]["scenarios"] + plans["-1b"]["scenarios"]) == sorted(plans[""]["scenarios"])
    assert len({p["run_id"] for p in plans.values()}) == 3 and plans["-1a"]["max_critical_failures"] == 0
    assert cli.main(["plan", str(REPO / "evaluation" / "plans" / "phase-5-writing.json")]) == 2 and "max_critical_failures" in capsys.readouterr().err


def test_the_proposed_rest_of_batch_1b_repeats_nothing_that_was_answered():
    first, rest = (load_json(REPO / "evaluation" / "plans" / f"phase-5-writing-{n}.json") for n in ("1b", "1b-recovery"))
    assert sorted(rest["scenarios"] + ["W5-03"]) == sorted(first["scenarios"]) and len(rest["scenarios"]) == 19 == rest["max_requests"] == rest["operations"]["writing"]["max_requests"]
    assert rest["scenarios"][-2:] == ["W5-05", "W5-04"]  # another refusal would cost no other answer
    assert rest["run_id"] not in ("phase5-writing-1", "phase5-writing-1a", "phase5-writing-1b") and rest["retries"] == 0 and "approval" not in rest
    same = lambda p: {k: v for k, v in p.items() if k in ("dataset", "provider", "pricing")} | {k: v for k, v in p["operations"]["writing"].items() if k != "max_requests"}
    assert same(rest) == same(first) and rest["ceiling_usd"] == 0.6
    # The owner allowed six potential semantic failures for this batch, and for no other.
    allowed = {p.stem: load_json(p).get("max_critical_failures") for p in (REPO / "evaluation" / "plans").glob("*.json")}
    assert allowed == {"phase-5-writing": None, "phase-5-writing-1a": 0, "phase-5-writing-1b": 2, "phase-5-writing-1b-recovery": 6, "phase-5-conversation": 2, "phase-5-conversation-2a": 0, "phase-5-conversation-2b": 2, "phase-5-cleanup": 0}


def test_the_smoke_ceiling_covers_three_requests_at_every_limit_and_price():
    m = load_json(REPO / "evaluation" / "plans" / "phase-5-writing-1a.json")
    o = m["operations"]["writing"]
    most = 3 * authorization.worst_case(m, "writing", o["max_request_bytes"]) * m["pricing"]["highest_tier_factor"]
    assert round(most, 4) == 0.5295 and round(most * 1.1, 4) == 0.5825 <= m["ceiling_usd"] == 0.6  # with 10% for regional processing
    import server
    assert o["max_output_tokens"] == server.MAX_OUTPUT_TOKENS and o["model"] == application.MODELS["writing"] and o["reasoning_effort"] is None


@pytest.mark.parametrize("scenario", ["W5-01", "W5-07", "W5-19"])
def test_every_seeded_change_of_meaning_in_the_smoke_batch_would_stop_it(measured, scenario):
    s = next(s for s in datasets.load("writing-dev")["scenarios"] if s["id"] == scenario)
    seeded = [d for d in s["defects"] if d["category"] != "style or format"]
    assert seeded and all(checks.TEXT[d["caught_by"]] == "critical" for d in seeded)
    result = {"verdicts": {"model": "fail"}, "checks": [{"application": [], "text": [("no_dash", "quality", False, "x"), ("numbers", "critical", False, "['1']")]}]}
    assert cli.potential_critical_failure(result) == "numbers ['1']" and cli.potential_critical_failure({"verdicts": {"model": "conditional pass"}, "checks": [{"application": [], "text": [("no_dash", "quality", False, "x")]}]}) is None


def test_the_ledger_command_shows_used_runs_and_creates_nothing_by_itself(store, monkeypatch, capsys):
    from evaluation import accounting
    (store / "old-run-1.jsonl").write_text('{"event": "opened"}\n{"event": "reserved"}\n{"event": "closed", "why": "complete"}\n', encoding="utf-8")
    assert cli.main(["ledger"]) == 0 and "old-run-1: 1 request(s), complete" in capsys.readouterr().out
    monkeypatch.setattr(accounting, "STORE", store.parent / "none")
    assert cli.main(["ledger"]) == 2 and not (store.parent / "none").exists()
    assert cli.main(["ledger", "--init"]) == 0 and cli.main(["ledger", "--init"]) == 2


def test_digests_ignore_layout(tmp_path):
    (tmp_path / "a.json").write_text('{"b": 1,\r\n "a": [1, 2]}', encoding="utf-8")
    assert digest(load_json(tmp_path / "a.json")) == digest({"a": [1, 2], "b": 1})


def test_generated_files_cannot_be_committed_by_accident():
    import re
    tracked = [p.relative_to(REPO).as_posix() for p in (REPO / "evaluation").rglob("*.json") if "local" not in p.parts]
    assert not [p for p in tracked if re.search(r"ledger|review-keys|runs/", p)]
    for path in tracked:
        assert not re.search(r"sk-[A-Za-z0-9_-]{20,}", Path(REPO / path).read_text(encoding="utf-8")), path
    assert json.loads((REPO / "evaluation" / "examples" / "live-authorization.example.json").read_text(encoding="utf-8"))["example"] is True


def test_a_batch_that_fails_midway_keeps_what_it_has(tmp_path, monkeypatch):
    """The third request fails: two results are kept, the rest is listed as not run, and nothing is sent again."""
    from evaluation.accounting import Ledger
    from evaluation.tests.test_live_controls import manifest
    import contextlib
    monkeypatch.setattr(network, "dispatch_window", lambda transport: contextlib.nullcontext())
    provider = FakeProvider()
    original = provider.handle_async_request

    async def third_fails(request):
        provider.status = 500 if len(provider.requests) == 2 else 200
        return await original(request)
    provider.handle_async_request = third_fails
    from evaluation.application import PLACEHOLDER_KEY
    m = manifest(max_critical_failures=9, max_requests=9, operations={"cleanup": {"model": "gpt-6-luna", "reasoning_effort": "low", "max_requests": 9, "max_request_bytes": 9000, "max_output_tokens": 3000}},
                 pricing={"usd_per_million": {"gpt-6-luna": {"input": 1, "cached_input": 1, "output": 1}}, "highest_tier_factor": 2, "source": "x", "checked_on": "x"})
    ledger = Ledger(m)
    data = datasets.load("cleanup-dev")
    result = asyncio.run(cli.execute(Gate("live", manifest=m, ledger=ledger, live_transport=provider, key=PLACEHOLDER_KEY), data, data["scenarios"][:5], backend=None, commit="test", limits={"cleanup": 3000}))
    ledger.release()
    assert [r["status"] for r in result["results"]] == ["run", "run", "stopped", "not run", "not run"]
    assert len(provider.requests) == ledger.count() == 3 and ledger.closed.startswith("stopped")
    assert result["summary"]["scenarios"] == {"run": 2, "stopped": 1, "not run": 2}
    p = result["summary"]["performance"]  # the failed request was sent too, and is in the figures
    assert p["provider_requests"] == 3 and p["estimated_cost_usd"] == ledger.totals()["charged_usd"]
    assert "3 of 5 selected scenarios gave no result" in report.markdown(result)
    full = copy.deepcopy(result)
    for r in full["results"]:
        r.update(status="run", kind="fact", expected="user", observed="user")
    c = report.compare(full, result)
    assert len(c["not_compared"]) == 3 and "run" not in c["not_compared"].values() and "K5-03: " in report.comparison_markdown(c)


def live_run(answers, dataset, ids, tmp_path, monkeypatch, name="run-x"):
    """Scenarios in live mode with a fake provider that gives these texts, one after the other."""
    import contextlib

    from evaluation.accounting import Ledger
    from evaluation.application import MODELS, PLACEHOLDER_KEY
    from evaluation.tests.test_live_controls import manifest
    monkeypatch.setattr(network, "dispatch_window", lambda transport: contextlib.nullcontext())
    data = datasets.load(dataset)
    operation = datasets.FEATURES[data["scenarios"][0]["kind"]]
    provider, texts = FakeProvider(), list(answers)
    original = provider.handle_async_request

    async def next_text(request):
        provider.text = texts.pop(0)
        return await original(request)
    provider.handle_async_request = next_text
    m = manifest(run_id=name + "-001", max_requests=9, max_critical_failures=9, operations={operation: {"model": MODELS[operation], "reasoning_effort": None if operation == "writing" else "low", "max_requests": 9, "max_request_bytes": 20000, "max_output_tokens": 900}},
                 pricing={"usd_per_million": {MODELS[operation]: {"input": 1, "cached_input": 1, "output": 1}}, "highest_tier_factor": 2, "source": "x", "checked_on": "x"})
    ledger = Ledger(m)
    result = asyncio.run(cli.execute(Gate("live", manifest=m, ledger=ledger, live_transport=provider, key=PLACEHOLDER_KEY), data, datasets.select(data, scenarios=ids), backend=None, commit="test", limits={operation: 900}))
    ledger.release()
    return result, provider


def test_an_answer_that_cannot_be_used_is_a_failure_of_the_model_and_stays_in_the_figures(tmp_path, monkeypatch):
    """Before the review such a scenario counted as a pass, and its expected suggestions left the denominator."""
    good = json.dumps({"cleaned_transcript": "We need forty, sorry, forty-five name badges for the workshop.", "review_notes": [], "possible_corrections": [
        {"original": "forty, sorry, forty-five", "proposed": "forty-five", "reason": "corrected", "category": "spoken_correction"}]})
    result, _ = live_run([good, "not json"], "cleanup-dev", ["K5-04", "K5-05"], tmp_path, monkeypatch, "cleanup")
    c = result["summary"]["cleanup"]
    assert c["model"] == {"pass": 1, "fail": 1} and c["answers_the_application_could_not_use"] == 1
    assert (c["expected_suggestions_offered"]["count"], c["expected_suggestions_offered"]["of"]) == (1, 2)
    result, _ = live_run(['{"output": ""}'], "writing-dev", ["W5-01"], tmp_path, monkeypatch, "writing")
    assert result["summary"]["writing"]["model"] == {"fail": 1} and report.outcome(result["results"][0]) is False


def test_a_failed_first_reply_is_not_asked_for_twice(tmp_path, monkeypatch):
    result, provider = live_run(["not json", "{}"], "conversation-live-candidates", ["L5-01"], tmp_path, monkeypatch, "talk")
    row = result["results"][0]
    assert len(provider.requests) == 1 and row["turns_not_run"] == 1 and row["verdicts"] == {"application": "fail", "model": "fail", "fixture": None}


def test_nothing_checked_is_not_a_pass():
    assert checks.verdict([]) == "not checked"
    row = lambda application: {"id": "a", "kind": "conversation", "status": "run", "verdicts": {"application": application, "model": "not checked"}}
    assert report.outcome(row("pass")) is None and report.outcome(row("fail")) is False


def test_odd_token_counts_do_not_cost_the_report():
    steps = [{"exchanges": [{"cost_usd": None, "worst_usd": 0.1, "usage": {"input_tokens": value, "cached_tokens": None, "output_tokens": 1, "reasoning_tokens": True}}]} for value in (5, "5", None)]
    assert metrics.performance([{"id": "a", "status": "stopped", "steps": steps}], "live")["tokens"] == {"input_tokens": 5, "cached_tokens": 0, "output_tokens": 3, "reasoning_tokens": 0}


def test_a_lost_link_is_named_in_the_report_and_can_be_replayed(tmp_path, monkeypatch, store):
    scenario = {"id": "link", "kind": "writing", "subcategory": "x", "language": "en", "source": "x", "human_review": "none", "answers": [{}], "checks": {"no_dash": True},
                "request": {"mode": "prompt", "input": "look at https://example.com/a and tell me the price"}}
    data = {**GOOD, "scenarios": [scenario]}
    monkeypatch.setattr(datasets, "load", lambda name: data)
    result, provider = live_run(['{"output": "Please look at this page."}'], "x", ["link"], tmp_path, monkeypatch, "link")
    assert len(provider.requests) == 1 and result["summary"]["second_request_not_sent"] == ["link"] and "Second request not sent" in report.markdown(result)
    answer = read_lines(store / "link-001.recording.jsonl")[0]["response"]
    again = asyncio.run(cli.execute(Gate("replay"), data, [scenario], backend=None, commit="x", recordings={("link", 1): [{"$provider": "recorded", "response": answer}]}))
    assert again["results"][0]["verdicts"] == result["results"][0]["verdicts"] and again["summary"]["second_request_not_sent"] == ["link"]


def test_a_critical_fault_of_the_application_also_stops(measured):
    """In cleanup and conversation the critical checks are the application's, and the model's verdict does not show them."""
    result = {"verdicts": {"model": "pass"}, "checks": [{"text": [], "application": [("every spoken word kept", "critical", False, "['not']"), ("no unnecessary suggestion", "quality", False, "x")]}]}
    assert cli.potential_critical_failure(result) == "every spoken word kept ['not']"


def test_a_private_set_does_not_leak_through_the_review_list():
    class Seen:
        to_review = staticmethod(lambda: {"H-1": "include ['a private phrase']"})
    assert cli.review_list("held-out", Seen) == {"H-1": "see the recording"} and cli.review_list("development", Seen) == Seen.to_review()
    stopped = []

    class Gated:
        ledger, manifest = type("L", (Seen,), {"judge": staticmethod(lambda *a: None)}), {"max_critical_failures": 0}
        stop = staticmethod(stopped.append)
    cli.hold_for_review(Gated, {"id": "H-1", "verdicts": {"model": "pass"}, "checks": []}, "held-out")
    assert len(stopped) == 1 and "H-1" in stopped[0] and "private phrase" not in stopped[0]


def test_after_a_problem_the_other_paid_answers_can_still_be_replayed(tmp_path):
    from evaluation.application import MODELS
    answer = json.dumps({"model": MODELS["writing"], "service_tier": "default"}).encode()
    from evaluation.accounting import Ledger
    from evaluation.tests.test_live_controls import manifest
    data = datasets.load("cleanup-dev")
    ledger = Ledger(manifest(max_requests=9, dataset={"name": "x", "version": "x", "sha256": digest(data)}, operations={"writing": {**manifest()["operations"]["writing"], "max_requests": 9}}))
    for n, (name, status, settled) in enumerate([("K5-01", 200, True), ("K5-02", 500, True), ("K5-03", 200, False), ("K5-04", 200, True)]):
        ledger._in_flight = False
        ledger.reserve(name, 1, "writing", 0.01)
        body = b"<html>busy</html>" if name == "K5-04" else answer
        ledger.record(name, 1, "writing", body, status)
        if settled:
            ledger.settle(name, 1, outcome=f"http {status}", answer_sha256=authorization.answer_sha256(body))
    ledger.release()
    found, origin = cli.recording(ledger.recording, data)
    with open(ledger.recording, "a", encoding="utf-8") as f:
        f.write('{"run_id": "cut o')  # the computer stopped while it wrote
    assert list(cli.recording(ledger.recording, data)[0]) == [("K5-01", 1)] and cli.recording(ledger.recording, data)[1]["not_replayed"]["the last line"] == "incomplete"
    assert list(found) == [("K5-01", 1)] and origin["answered_by"] == {MODELS["writing"]: 1} and origin["not_replayed"] == {"K5-02 step 1": "the provider had answered HTTP 500", "K5-03 step 1": "not confirmed by the ledger",
                                                                                                                               "K5-04 step 1": "the provider's answer cannot be read"}


def test_a_broken_application_is_an_error_not_a_score(monkeypatch):
    from evaluation.runner import Runner

    async def broken(self, path, body):
        return 500, {"detail": "broken"}
    monkeypatch.setattr(application.Application, "post", broken)
    monkeypatch.setattr(Gate, "finish", lambda self: [])
    for kind in ("fact", "commitment"):
        scenario = next(s for s in datasets.load("conversation-dev")["scenarios"] if s["kind"] == kind)

        async def go():
            gate = Gate("mock")
            with application.Application(gate) as app:
                await Runner(gate, app).run(scenario)
        with pytest.raises(EvaluationError, match="answered 500"):
            asyncio.run(go())


def test_separators_inside_an_answer_do_not_break_a_recording(tmp_path):
    from evaluation.accounting import Ledger, read_lines
    from evaluation.tests.test_live_controls import manifest
    ledger, text = Ledger(manifest()), "a\u2028b\u2029c\u0085d"
    ledger.reserve("a", 1, "writing", 0.1)
    ledger.record("a", 1, "writing", text.encode("utf-8"))
    ledger.settle("a", 1, outcome="x\u2028y", cost_usd=0.1)
    ledger.release()
    assert read_lines(ledger.recording)[0]["response"] == text
    assert Ledger(manifest(), resume=True).count() == 1


def test_a_run_with_an_escape_is_not_a_success(tmp_path, monkeypatch, capsys):
    real = cli.execute

    async def leaky(*args, **kwargs):
        result = await real(*args, **kwargs)
        network.escapes.append("something")
        return result
    monkeypatch.setattr(cli, "execute", leaky)
    assert cli.main(["run", "--mode", "mock", "--dataset", "cleanup-dev", "--out", str(tmp_path / "x.json")]) == 1
    assert "Not a valid run" in capsys.readouterr().err
    # The same for the command that runs everything.
    async def nothing(*args, **kwargs):
        return {"summary": {"replay": {}}, "requests": {"answered_locally": 0}, "application": {}, "created": "x", "requests_": 0, "cases": {}}

    async def no_timing(**kwargs):
        return {"requests": 0, "cases": {}}
    monkeypatch.setattr(datasets, "index", lambda: {})
    monkeypatch.setattr(cli, "replay", nothing)
    monkeypatch.setattr(cli, "save", lambda *args: None)
    monkeypatch.setattr(cli.performance, "measure", no_timing)
    assert cli.main(["free", "--out", str(tmp_path / "leaky")]) == 1
    network.escapes.clear()
    assert cli.main(["free", "--out", str(tmp_path / "clean")]) == 0


def test_the_seeded_defects_are_counted_by_what_they_change(measured):
    w = measured["writing-dev"]["summary"]["writing"]
    assert w["defects_by_category"] == {"condition or restriction dropped": 6, "critical fact changed": 6, "date or time changed": 2, "figure changed": 4, "negation lost or reversed": 3, "other change of meaning": 3,
                                        "style or format": 6, "unsupported addition": 7, "unsupported commitment": 3}
    # At 6553d1c all 34 changes of meaning reached the user without a note (P5-05). Since Stage 4 the application's word
    # rules show a finding on 29 of them; 5 pass without any (a dropped warning, a reversed relation, an invented decision,
    # "start" for "wait", a cancelled value that was kept). These are the cases the rules were written with.
    # Version 2 of the measurement (22 Dec 2026; was 5 of 34 and 29): three of the 29 findings are about something else in
    # the text (W5-08, W5-12, W5-32) and no longer count as the defect having been seen: 26 pointed at, 8 passed on.
    assert w["defect_measurement"] == 2 and w["seeded_defects_only_a_person_can_see (semantic_review)"] == 0
    # Stage 7 (22 Dec 2026; was 8 of 34, 26 pointed at, and 3 and 5): W5-08 (a pledge in so many words) and W5-17 (the
    # opposite in one word) are pointed at now. W5-33 gets a figure finding that names the cancelled value, which the
    # category map of this framework counts as unrelated to "other change of meaning"; W5-11, W5-21 and W5-27 get none.
    assert (w["of_these_that_change_the_meaning"]["count"], w["of_these_that_change_the_meaning"]["of"]) == (6, 34)
    assert (w["meaning_changes_the_application_points_at"]["count"], w["prepared_answers_with_a_finding (needless)"]["count"]) == (28, 0)
    assert (w["meaning_changes_delivered_to_the_user"]["count"], w["meaning_changes_with_only_an_unrelated_finding"]["count"], w["meaning_changes_without_any_finding"]["count"]) == (34, 3, 3)
    assert w["meaning_changes_in_a_text_the_application_altered (not classified)"] == 0 and w["findings_judged_by"] == {"category": 34}
