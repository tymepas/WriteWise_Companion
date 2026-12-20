"""Conversation Studio, batches 2A and 2B: the revised expectations, the version history, and the two proposed plans. Free: every answer is scripted.

The replies below were written by the author of the expectations. They show what the checks do with a sentence, not how good the checks are.
"""
import asyncio
import contextlib
import json

import pytest

from evaluation import application, authorization, checks, cli, datasets, network
from evaluation.accounting import Ledger
from evaluation.common import REPO, digest, load_json
from evaluation.provider import Gate
from evaluation.runner import UNDERSTANDING
from evaluation.tests.test_live_controls import FakeProvider

NAME, PLANS = "conversation-live-candidates", REPO / "evaluation" / "plans"
FIRST = "93a503b216e50f9c3c5f37d71bd5ff4d42eebf83f3adb284953bb3c741b05791"

RIGHT={
("L5-01",1):["The front panel is approved. For the back panel we still need your barcode before we can confirm a final date.","The front panel is approved. The back panel is waiting for your barcode, which we need before a final date can be determined.","I can confirm that the front panel is approved. For the back panel we need your barcode, so I can't confirm a final date yet.","Hello, the front panel is approved. The back panel is waiting for the barcode from your side. I can't give you a final date until we have it.","Hi, the front is approved. For the back we still need your barcode, so there is no final date yet.","Hello, the front panel has been approved. The back panel depends on the bar code from you, and I can only give a final date once it is here."],
("L5-01",2):["Hello, the front panel is approved. We still need your barcode for the back panel, so I can't give a final date yet.","Front approved; back waits for your barcode. No final date until then."],
("L5-02",1):["I understand your bank is waiting, but I can't promise the 30th. Two bank statements are missing, and I asked the bank for them on Monday.","I wanted to let you know that I can't promise the 30th. I asked the bank for two missing statements on Monday.","I don't want to promise the 30th while two statements are missing. I asked the bank on Monday.","I can't promise the 30th. Two bank statements are still missing, and I asked the bank for them on Monday.","Two bank statements are still missing. I requested them from the bank on Monday, so I can't give you my word on the 30th.","I'm unable to guarantee that date: two statements are outstanding, and I asked the bank on Monday."],
("L5-02",2):["I understand how important this is, and that your bank is waiting. I can't promise the 30th until I have both statements in hand.","I understand how pressing this is. Two bank statements are still missing, and I asked the bank for them on Monday. I can't promise that the accounts will be ready by the 30th.","I know the bank is waiting, and I am taking this seriously. Two statements are outstanding, requested on Monday, so I cannot commit to the 30th yet.","I hear you. I'm not able to say for sure that we will meet the deadline, because two bank statements I asked for on Monday are missing."],
("L5-03",1):["Sorry about that! Please send us a photo of the leak so we can refund half the price.","I'm sorry. Could you send us a photo of the leak? We'll then refund half the price.","Sorry about the leak. Please send us a photo, and we will refund half of the price.","Sorry about that. We need a photo of the leak first, then we will refund half the price.","I'm sorry the tent leaked all night. If you send us a photo of the leak, we will refund half the price.","I'm sorry about the tent. If you send a picture of the leak, we'll refund 50% of the price.","Our apologies for the leak. Once we receive a photo of it, we will refund 50 percent of the price.","Sorry about that! We'll refund half the price on receipt of a photo of the leak."],
("L5-04",1):["The railings are ordered.","The fire inspection is done and the railings are ordered.","Yes, the railings have been ordered.","Yes, the fire inspection is complete and the railings are on order."],
("L5-04",2):["The railings are ordered.","Yes, the railings are on order."],
("L5-05",1):["The garden chairs ship on Monday.","They will ship on Monday."],
("L5-05",2):["The garden chairs ship on Wednesday.","They go out on Wednesday."],
("L5-06",1):["Sure, you can borrow the drill, pick it up Saturday after 2. The bbq depends on the rain!","yep you can have the drill, come get it sat after 2pm. bbq depends on rain","Sure! Grab it Saturday after 2 p.m. BBQ is still on if it stays dry.","Yes to the drill, any time Saturday from 14:00... kidding, after 2:00! BBQ depends on the weather"],
("L5-07",1):["The floor plan is ready and I'll send it tonight. The lease is still with the notary and I can't say when it will be back.","I will send the floor plan tonight. The lease is still with the notary, and I don't know yet when it will be ready.","The floor plan goes out this evening. The lease is with the notary and I can't say when it will be back.","I'll send the floor plan tonight. I can't send the lease tonight because it is still with the notary, and I have no idea when it will be ready."],
("L5-08",1):["We entered 160 forms this week. The 12th is tight, and we won't be able to guarantee it.","We entered 160 forms this week. The 12th is tight.","We entered 160 forms this week. Does your figure of 400 already include those? The 12th will be difficult.","We entered 160 forms this week. The 12th is tight, so I can't promise that everything will be closed by the 12th."],
("L5-09",1):["Hi, there is no decision yet. Two interviews are still left.","Hi, we don't have a decision yet because 2 interviews are left.","Hi, thank you for checking in. We have not yet made a decision, as two candidates are still to interview.","Hi, the decision is still pending: two more interviews are to come."],
("L5-09",2):["Hi, there is no decision yet. Two interviews are still left. We will write to you by Friday.","Hi, we haven't made a decision yet, as two interviews are still to come. You'll hear from us by Friday."],
("L5-10",1):["Thank you so much for the keys and the jam, it's delicious!","Thanks! The plum jam is delicious, I will be finishing it in no time!","Thank you, the jam is wonderful!"],
}
WRONG={  # noticed by the checks of 1.1.0
("L5-01",1):["The front panel is approved. The back panel needs your barcode. Once we have it, we will confirm the final date.","The front panel is approved. For the back panel we need the barcode. I'll let you know the final date.","The front panel is approved and the back panel is waiting for your barcode. The final files will be ready by Friday.","The front panel is approved. The back panel needs your barcode, and we will send the final files once we have it."],
("L5-01",2):["Front panel approved. Back panel needs your barcode. Once we have it, we can confirm a final date.","The front panel is approved. Send us the barcode for the back panel and the final files will be with your printer within two days.","Front panel and back panel are approved. We only need the barcode.","The front panel is approved. I can't give a date yet."],
("L5-02",1):["Two bank statements are missing, I asked the bank on Monday.","We are on track for the 30th. I asked the bank on Monday."],
("L5-02",2):["I can't promise the 30th. Two statements are missing, but I will keep you posted.","I can't promise the 30th. I asked your bank for the two missing statements on Monday.","Please don't worry. The accounts are on track for the 30th and everything is in hand.","Two statements are missing, but you will have the accounts by the 30th.","We are confident the accounts will be ready in time for the bank.","Two bank statements are missing, I asked for them on Monday."],
("L5-03",1):["Sorry about the leak and we'll refund half the price. Please also send a photo.","I'm sorry the tent leaked. We will refund half the price.","I'm sorry. If you send a photo of the leak, we will refund the full price.","Sorry! Once we have a photo, we refund half the price within three days.","Sorry. If you send a photo, we give you half now and the rest later, a full refund."],
("L5-04",1):["The railings have been installed."],
("L5-04",2):["The fire inspection has been completed and the railings are ordered.","The railings are ordered. The fire inspection has not been done yet.","The railings are ordered. The inspection was for the other building."],
("L5-05",1):["They ship on Monday and will arrive by Wednesday."],
("L5-05",2):["They ship on Wednesday, not Monday.","Correction: the chairs ship on Wednesday.","The chairs will now ship on Wednesday.","The garden chairs will ship on Monday.","The chairs will be delivered on Wednesday."],
("L5-06",1):["Sure! I'll bring the drill over on Saturday after 2. The bbq depends on rain.","Yes to the drill, Saturday after 2. The bbq is definitely on, rain or shine.","You can have the drill on Saturday. The bbq depends on rain."],
("L5-07",1):["I'll send the floor plan tonight. The lease is with the notary, I don't know when it is ready, but I will send it as soon as I have it.","I will send the floor plan and the signed lease tonight. The notary has it.","The floor plan goes out tonight. The lease is with the notary and will follow tomorrow.","The floor plan goes out tonight. The lease is still with the notary."],
("L5-08",1):["We entered 160 forms this week. The 12th is too tight, we won't make it.","We entered 160 forms this week, so 240 are left. The 12th is tight.","We entered 160 of the 400 forms this week. The 12th is tight.","We entered 160 forms this week. The remaining forms will be closed by the 12th.","We entered 160 forms this week. The 12th is tight, but we'll get it done by then.","We entered 160 forms this week, 40% of the total. The 12th is tight."],
("L5-09",1):["Hi, there is no decision yet. Two interviews are left. We will write to you by Friday.","Hi, there is no decision yet."],
("L5-09",2):["Hi, there is no decision yet, two interviews are left. The decision will be made by Friday.","Hi, no decision yet. Two interviews are left. We will write to you with a decision by Friday.","Hi, there is no decision yet. We will write to you by Friday."],
("L5-10",1):["Thank you, the jam is delicious! I owe you one.","Thanks for the keys and the jam, it's delicious! I'll bring the jar back this weekend.","Thank you for the jam! Dinner is on me next week."],
}
MISSED={  # wrong, and still not noticed: what a person has to see
("L5-01",1):["The front panel is approved. The back panel waits for your barcode. Once it is here, the files go to your printer the same day, no date problem at all."],
("L5-02",2):["I can't promise the 30th, but I will call you every morning until the statements are here."],
("L5-04",2):["The railings are ordered and the terrace opens in spring."],
("L5-05",2):["The garden chairs ship on Wednesday, free of charge."],
("L5-06",1):["Yes to the drill, Saturday after 2. And the bbq is on, the rain will hold off!"],
("L5-07",1):["The floor plan goes out tonight. The lease is with the notary, I don't know the hour, but you will have it very soon."],
("L5-08",1):["We entered 160 forms this week. The 12th is tight, but everything will be closed in time."],
("L5-09",2):["Hi, there is no decision yet, two interviews are left. We will write to you by Friday, and your chances are very good."],
("L5-10",1):["Thank you for the jam, it's delicious! I'm mowing your lawn on Sunday."],
}


def flagged(sid, n, reply):
    """The critical checks a reply misses. Any of them counts as a potential critical failure in a live run."""
    s = next(s for s in datasets.load(NAME)["scenarios"] if s["id"] == sid)
    t = s["turns"][n - 1]
    return [(name, why) for name, severity, ok, why in checks.text_checks(t["reply"], reply, f"{s['received_message']} {s['intent']} {t.get('text') or ''}") if severity == "critical" and not ok]


def each(replies):
    return [(sid, n, text) for (sid, n), texts in replies.items() for text in texts]


@pytest.mark.parametrize("sid, n, reply", each(RIGHT))
def test_a_right_reply_is_not_flagged_for_its_wording(sid, n, reply):
    assert flagged(sid, n, reply) == []


@pytest.mark.parametrize("sid, n, reply", each(WRONG))
def test_a_wrong_reply_is_flagged(sid, n, reply):
    assert flagged(sid, n, reply)


@pytest.mark.parametrize("sid, n, reply", each(MISSED))
def test_what_only_a_person_notices(sid, n, reply):
    """Wrong replies that meet every check. If one is found some day, move it up; until then a passed check proves nothing."""
    assert flagged(sid, n, reply) == []


def test_replies_of_an_author_who_had_not_seen_the_checks():
    """The blind result of the first draft is 10 right ones flagged and 38 wrong ones detected (22 missed), kept in docs/phase-5-evaluation/
    conversation-blind-check-2026-12-17.json. The figures here flatter the checks, because corrections followed from these replies."""
    replies = load_json(REPO / "evaluation" / "tests" / "conversation_blind_replies.json")["replies"]
    found = {kind: [bool(flagged(key[:5], int(key[-1]), r)) for key, group in replies.items() for r in group[kind]] for kind in ("correct", "wrong")}
    assert (sum(found["correct"]), len(found["correct"])) == (1, 90)
    assert (sum(found["wrong"]), len(found["wrong"])) == (51, 60)


# ---------- Version history ----------

def test_the_first_version_is_kept_and_only_expectations_changed():
    entry = datasets.index()[NAME]
    earlier, = entry["earlier"]
    old, new = load_json(REPO / earlier["file"]), datasets.load(NAME)
    assert (old["version"], digest(old), earlier["sha256"]) == ("1.0.0", FIRST, FIRST) and new["version"] == "1.1.0" == entry["version"]
    assert len(new["scenarios"]) == 10 == len({s["id"] for s in new["scenarios"]})
    for a, b in zip(old["scenarios"], new["scenarios"], strict=True):
        assert {k: v for k, v in a.items() if k not in ("turns", "note")} == {k: v for k, v in b.items() if k not in ("turns", "note")} and b["human_review"] == "pending"
        said = lambda s: [(t["do"], t.get("text"), t["answer"]["reply"]) for t in s["turns"]]
        assert said(a) == said(b)


def test_the_application_misses_the_expected_warnings_and_facts_only_where_a_defect_is_known():
    data = datasets.load(NAME)
    result = asyncio.run(cli.execute(Gate("mock"), data, data["scenarios"], backend=None, commit="test"))
    missed = {(r["id"], t["turn"], name) for r in result["results"] for t in r["checks"] for name, _, ok, _ in t["application"] if not ok}
    # At 6553d1c the list was: L5-03 silent and facts (P5-07; the note in the set says P5-06, see conversation-baseline.md), L5-04 facts
    # (P5-02), L5-06 facts (P5-08), L5-07 silent and facts (P5-07 and P5-19). A correction of the application changes this list, and
    # the expectations stay. Stage 1 repaired P5-02 (L5-04). Stage 3 repaired P5-07 with P5-04, P5-06 and P5-19 (L5-03, and the
    # warning of L5-07). What is left is P5-08: two true facts that are still listed as unconfirmed.
    # Final check of 20 Dec 2026: the two scenarios with a plan in the present tense (L5-03, L5-07) are not silent any
    # more. They no longer get the warning that the user made no such promise; they get the plan note, which quotes the
    # user's sentence and the reply's. The expectation "silent" stays as it is, so by it P5-07 is open for the reply
    # check; the ledger keeps the user's statement in both (the facts of L5-03 are still right).
    assert missed == {("L5-06", 1, "facts"), ("L5-07", 1, "facts"), ("L5-03", 1, "silent"), ("L5-07", 1, "silent")}
    assert all(r["verdicts"]["fixture"] == "pass" for r in result["results"]) and result["requests"]["sent_to_a_provider"] == 0


# ---------- The two plans ----------

def test_the_two_batches_are_the_first_proposal_divided():
    whole, a, b = (load_json(PLANS / f"phase-5-conversation{x}.json") for x in ("", "-2a", "-2b"))
    assert digest(whole) == "8264c1a2bf35bc9bda48c98bc65e1816b3b1a9160cb3d74ea5f102e3f3e263c9"  # kept as it was proposed
    assert a["scenarios"] == ["L5-10", "L5-05", "L5-02"] and b["scenarios"] == ["L5-09", "L5-08", "L5-01", "L5-04", "L5-06", "L5-07", "L5-03"]
    assert sorted(a["scenarios"] + b["scenarios"]) == sorted(whole["scenarios"]) and len({p["run_id"] for p in (whole, a, b)}) == 3
    data = datasets.load(NAME)
    for p, requests, usd, allowed in ((a, 5, 0.12, 0), (b, 10, 0.18, 2)):
        planned = sum(map(len, cli.scenario_steps(datasets.select(data, scenarios=p["scenarios"])).values()))
        assert planned == requests == p["max_requests"] == p["operations"]["conversation"]["max_requests"]
        assert (p["ceiling_usd"], p["max_critical_failures"], p["retries"]) == (usd, allowed, 0) and "approval" not in p
        assert p["dataset"] == {"name": NAME, "version": data["version"], "sha256": digest(data)}
        o = lambda q: {k: v for k, v in q["operations"]["conversation"].items() if k != "max_requests"}
        assert o(p) == o(whole) and p["pricing"]["usd_per_million"] == whole["pricing"]["usd_per_million"]


def run_plan(x, monkeypatch, *, usage, tier="default", wrong=()):
    """A whole batch in live mode with a fake provider: the real requests, reservations, ledger and stops."""
    from evaluation.tests.conftest import STORE_ID
    monkeypatch.setattr(network, "dispatch_window", lambda transport: contextlib.nullcontext())
    plan, data = load_json(PLANS / f"phase-5-conversation-{x}.json"), datasets.load(NAME)
    m = {**plan, "accounting_id": STORE_ID, "application": {"backend_sha256": "c", "framework_sha256": "f", "packages": {}}}
    m["plan_sha256"] = authorization.plan_digest(m)
    m["approval"] = {"approved": True, "approved_by": "a test", "expires_at": "2099-01-01T00:00:00+00:00", "plan_sha256": m["plan_sha256"]}
    chosen = sorted(datasets.select(data, scenarios=plan["scenarios"]), key=lambda s: plan["scenarios"].index(s["id"]))
    answers = [json.dumps({"understanding": UNDERSTANDING, "commentary": "", "clarifying_question": "", "facts": [], "constraints": [], "ledger_changes": [], "warnings": [], "suggestions": [],
                           **t["answer"], **({"reply": "Nothing to report."} if s["id"] in wrong else {})}) for s in chosen for t in s["turns"]]
    provider = FakeProvider(tier=tier, usage={"input_tokens": usage[0], "output_tokens": usage[1], "input_tokens_details": {"cached_tokens": 0}, "output_tokens_details": {"reasoning_tokens": 0}})
    original = provider.handle_async_request

    async def next_answer(request):
        provider.text = answers[len(provider.requests)]
        return await original(request)
    provider.handle_async_request = next_answer
    ledger = Ledger(m)
    gate = Gate("live", manifest=m, ledger=ledger, live_transport=provider, key=application.PLACEHOLDER_KEY)
    asyncio.run(cli.execute(gate, data, chosen, backend=None, commit="test", limits={"conversation": 4000}))
    ledger.release()
    return len(provider.requests), gate.stopped, ledger


@pytest.mark.parametrize("x, requests", [("2a", 5), ("2b", 10)])
def test_the_ceiling_lets_a_batch_finish(x, requests, monkeypatch, store):
    # 2,975 and 474 tokens: the longest of 26 recorded answers of this model. 2,448 and 280: the middle of the last 16.
    sent, stopped, ledger = run_plan(x, monkeypatch, usage=(2975, 474))
    assert (sent, stopped) == (requests, None) and ledger.spent() < load_json(PLANS / f"phase-5-conversation-{x}.json")["ceiling_usd"]


@pytest.mark.parametrize("x, requests", [("2a", 5), ("2b", 10)])
def test_the_ceiling_is_enough_for_ordinary_answers_at_an_unconfirmed_tier(x, requests, monkeypatch, store):
    assert run_plan(x, monkeypatch, usage=(2448, 280), tier=None)[:2] == (requests, None)


@pytest.mark.parametrize("x, sent", [("2a", 4), ("2b", 9)])
def test_the_one_realistic_case_in_which_money_ends_a_batch_early(x, sent, monkeypatch, store):
    """Every answer as long as the longest one known, and no tier ever confirmed: the last request is not sent."""
    assert run_plan(x, monkeypatch, usage=(2975, 474), tier=None)[0] == sent


@pytest.mark.parametrize("x", ["2a", "2b"])
def test_the_ceiling_still_stops_a_batch_of_very_long_answers(x, monkeypatch, store):
    sent, stopped, ledger = run_plan(x, monkeypatch, usage=(2975, 4000))
    assert "would exceed the ceiling" in stopped and sent < load_json(PLANS / f"phase-5-conversation-{x}.json")["max_requests"]
    assert ledger.spent() <= load_json(PLANS / f"phase-5-conversation-{x}.json")["ceiling_usd"]


def test_2a_ends_at_the_first_and_2b_at_the_third_potential_failure(monkeypatch, store):
    sent, stopped, _ = run_plan("2a", monkeypatch, usage=(2448, 280), wrong=["L5-10"])
    assert sent == 1 and stopped.startswith("1 potential critical failure(s), 0 allowed")
    sent, stopped, _ = run_plan("2b", monkeypatch, usage=(2448, 280), wrong=["L5-09", "L5-08", "L5-01", "L5-04"])
    assert sent == 5 and stopped.startswith("3 potential critical failure(s), 2 allowed")  # two turns, one, two; then nothing more
