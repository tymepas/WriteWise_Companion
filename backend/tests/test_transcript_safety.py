"""Phase 4C: the cleaned transcript holds routine changes only, and suggestions are placed exactly.

Model answers are written by hand or taken from the dataset; no provider is called. These tests show what
the application does with an answer. They say nothing about what a model would answer.
"""
import json
from pathlib import Path

import pytest

import dictation
import openai_structured
import transcript_cleanup
import transcript_safety as ts
from openai_fakes import FakeStructuredOpenAI, json_response
from test_dictation import clean, cleaner, client, enabled  # noqa: F401 (fixtures)

DATASET = json.loads((Path(__file__).resolve().parents[2] / "docs" / "dictation-evaluation"
                      / "phase-4c-cleanup-dataset-v1.json").read_text(encoding="utf-8"))["cases"]
BY_ID = {case["id"]: case for case in DATASET}


def answer(cleaned, corrections=(), notes=()):
    return json_response({"cleaned_transcript": cleaned, "review_notes": list(notes), "possible_corrections": [
        {"original": a, "proposed": b, "reason": "test", "category": k} for a, b, k in corrections]})


def js_slice(text, anchor):
    """What JavaScript's text.slice(start, end) returns."""
    data = text.encode("utf-16-le")
    return data[anchor["start"] * 2: anchor["end"] * 2].decode("utf-16-le")


def words(text):
    return [t.key for t in ts.tokenize(text)]


@pytest.fixture
def ask(client, enabled, cleaner):
    def send(transcript, cleaned, corrections=(), notes=()):
        cleaner.result = answer(cleaned, corrections, notes)
        r = clean(client, transcript=transcript)
        assert r.status_code == 200, r.text
        return r.json()
    return send


# ---------- Dataset ----------

@pytest.mark.parametrize("case", DATASET, ids=lambda c: c["id"])
def test_dataset_good_answer_is_used_and_suggestions_stay_separate(ask, case):
    expected = case["expected"]
    model_kind = {"term": "term", "filler": "other"}
    body = ask(case["transcript"], expected["routine_cleanup"],
               [(a, b, model_kind.get(k, "spoken_correction")) for a, b, k in expected["suggestions"]],
               [f"Check {n}." for n in expected["notes_about"]])
    assert body["cleaned_transcript"] == expected["routine_cleanup"]
    assert [[c["original"], c["proposed"], c["category"]] for c in body["possible_corrections"]] == expected["suggestions"]
    assert body["review_notes"] == [f"Check {n}." for n in expected["notes_about"]]
    assert [f["kind"] for f in body["risk_flags"]] == expected.get("checks", [])
    for c in body["possible_corrections"]:
        # Nothing suggested is already in the text, and each position is exact in both versions.
        assert js_slice(case["transcript"], c["anchors"]["original"]) == c["original"]
        assert words(js_slice(body["cleaned_transcript"], c["anchors"]["cleaned"])) == [
            w for w in words(c["original"]) if w not in ts.FILLER_SOUNDS]


@pytest.mark.parametrize("case", [c for c in DATASET if "unsafe_answer" in c], ids=lambda c: c["id"])
def test_dataset_unsafe_answer_cannot_change_what_was_said(ask, case):
    body = ask(case["transcript"], case["unsafe_answer"])
    # Every word that is not a filler sound is still there, in order.
    kept = [w for w in words(body["cleaned_transcript"]) if w not in ts.FILLER_SOUNDS]
    said = [w for i, w in enumerate(words(case["transcript"])) if w not in ts.FILLER_SOUNDS]
    assert kept == said
    details = ts._details(ts.tokenize(case["transcript"]))
    assert ts._details(ts.tokenize(body["cleaned_transcript"])) == details
    assert all(set(ts._details(ts.tokenize(c["proposed"]))) <= set(details) for c in body["possible_corrections"])


# ---------- Replay of the live evaluation (16 Dec 2026) ----------

LIVE = json.loads((Path(__file__).resolve().parents[2] / "docs" / "dictation-evaluation"
                   / "phase-4c-results-2026-12-16.json").read_text(encoding="utf-8"))["requests"]


# What the same model answers give since Phase 4C.2. The evidence file keeps what was shown during the evaluation.
SINCE = {
    "T02": {"proposed": "75 interviews today"}, "N20": {"proposed": "Wednesday ko hai"},
    "N07": {"category": "date"}, "N18": {"category": "number"},
    "T03": {"category": "commitment", "also_removes": ["complete", "all", "interviews"]},
    "T04": {"also_removes": ["estimated", "project", "budget"]},
}


@pytest.mark.parametrize("record", LIVE, ids=lambda r: r["scenario"])
def test_recorded_model_answers_give_the_recorded_result_apart_from_the_later_corrections(client, enabled, cleaner, record):
    cleaner.result = json_response(record["raw_model_answer"])
    body = clean(client, transcript=record["transcript"]).json()
    expected = json.loads(json.dumps(record["app_response"]))
    for item in expected["possible_corrections"]:
        item.update({"also_removes": [], **SINCE.get(record["scenario"], {})})
    assert {k: v for k, v in body.items() if k != "mock"} == {k: v for k, v in expected.items() if k != "mock"}


# ---------- What a correction is not about stays, or is named (Phase 4C.2) ----------

@pytest.mark.parametrize("text, original, proposed, offered, also_removes", [
    # Kept: the replacement is the corrected beginning of the first version.
    ("We completed 70 interviews today, actually 75 interviews.", "70 interviews today, actually 75 interviews", "75 interviews", "75 interviews today", []),
    ("Meet at 5 pm on Tuesday, no, 6 pm.", "5 pm on Tuesday, no, 6 pm", "6 pm", "6 pm on Tuesday", []),
    ("Send 500 rupees if approved, sorry, 600 rupees.", "500 rupees if approved, sorry, 600 rupees", "600 rupees", "600 rupees if approved", []),
    ("The fee is ₹500 excluding GST, sorry, ₹600.", "₹500 excluding GST, sorry, ₹600", "₹600", "₹600 excluding GST", []),
    ("Order ninety chairs for the hall, sorry, ninety-five chairs.", "ninety chairs for the hall, sorry, ninety-five chairs", "ninety-five chairs", "ninety-five chairs for the hall", []),
    ("Meeting Tuesday ko hai, sorry Wednesday ko.", "Tuesday ko hai, sorry Wednesday ko", "Wednesday ko", "Wednesday ko hai", []),
    # Named, not guessed: the new version brings its own detail, or has another shape.
    ("We did 70 visits today, actually 75 visits tomorrow.", "70 visits today, actually 75 visits", "75 visits", "75 visits", ["today"]),
    ("We did 70 visits today, actually 75 visits yesterday.", "70 visits today, actually 75 visits yesterday", "75 visits", "75 visits", ["today", "yesterday"]),
    ("Pay the blue bill only if signed, sorry, the red bill.", "the blue bill only if signed, sorry, the red bill", "the red bill", "the red bill", ["blue", "only", "if", "signed"]),
    ("The hall budget is 500, sorry, the new sum is 600.", "The hall budget is 500, sorry, the new sum is 600", "the new sum is 600", "the new sum is 600", ["hall", "budget"]),
    ("Pay 12 if approved, sorry, pay 14 only.", "12 if approved, sorry, pay 14 only", "14 only", "14 only", ["if", "approved"]),
    ("Send 12 boxes tonight, no wait, we send 14 boxes.", "12 boxes tonight, no wait, we send 14 boxes", "14 boxes", "14 boxes tonight", []),
    ("70 form jama nahi, matlab 75 form.", "70 form jama nahi, matlab 75 form", "75 form", "75 form", ["jama", "nahi"]),
    ("We might send 70, sorry, we send 75.", "might send 70, sorry, we send 75", "send 75", "send 75", ["might"]),
    ("We have seventy boxes and two vans.", "seventy boxes and two vans", "seventy boxes", "seventy boxes", ["two", "vans"]),
    # Nothing else is lost: valid corrections stay as they were.
    ("We ordered ninety, sorry, ninety-five chairs.", "ninety, sorry, ninety-five chairs", "ninety-five chairs", "ninety-five chairs", []),
    ("The exam is on 12 March, no, 14 March.", "12 March, no, 14 March", "14 March", "14 March", []),
    ("We did 70 visits today, sorry, 75 visits today.", "70 visits today, sorry, 75 visits", "75 visits", "75 visits", []),
    ("The patient has high blood pleasure.", "blood pleasure", "blood pressure", "blood pressure", []),
    ("The parcel is like on its way.", "is like on", "is on", "is on", []),
])
def test_unrelated_words_are_kept_or_named(ask, text, original, proposed, offered, also_removes):
    body = ask(text, text, [(original, proposed, "other")])
    (c,) = body["possible_corrections"]
    assert (c["proposed"], c["also_removes"]) == (offered, also_removes)
    assert c["original"] == original and body["cleaned_transcript"] == text  # nothing is applied
    # Kept words come from the transcript: nothing is invented.
    assert set(words(c["proposed"])) <= set(words(text)) | set(words(proposed))


def test_every_removed_word_is_named_however_many_there_are(ask):
    gone = "alpha bravo charlie delta echo foxtrot golf hotel india juliet kilo lima mike november".split()
    text = f"Bring boxes {' '.join(gone)} and vans."
    (c,) = ask(text, text, [(f"boxes {' '.join(gone)} and vans", "boxes and vans", "other")])["possible_corrections"]
    assert c["also_removes"] == gone


# ---------- Routine changes ----------

@pytest.mark.parametrize("source, proposed, result", [
    ("we we need the the file", "We need the file.", "We need the file."),
    ("we can not open the e mail", "We cannot open the email.", "We cannot open the email."),
    ("i cant come", "I can't come.", "I can't come."),
    ("can you send it", "Can you send it?", "Can you send it?"),
    # Not routine: kept as it was.
    ("very very good, no no", "Very good, no.", "very very good, no no"),
    ("it may be late", "It maybe late.", "It may be late."),
    ("we will deliver on friday", "We will deliver on Friday?", "We will deliver on Friday."),
    ("Are you sure?", "Are you sure.", "Are you sure?"),
    ("the IT team from the US", "The it team from the us.", "The IT team from the US."),
    ("take him to the ER um now", "Take him to the now.", "Take him to the ER now."),
    ("ring 98 450 12", "Ring 98, 450, 12.", "Ring 98 450 12."),
    ("mail sam@example.com at 10.30 a.m.", "Mail sam@example.com at 10:30 am.", "Mail sam@example.com at 10.30 a.m."),
    ("do not stop the machine", "Do not. Stop the machine.", "Do not stop the machine."),
    # Repeats that are meant or grammatical (found in the Phase 4C.1 preflight).
    ("No, no, we cannot approve this payment.", "No, we cannot approve this payment.", "No, no, we cannot approve this payment."),
    ("I really, really need the report today.", "I really need the report today.", "I really, really need the report today."),
    ("when I saw it it was gone", "When I saw it was gone.", "When I saw it it was gone."),
    ("she checked in in March", "She checked in March.", "She checked in in March."),
    ("the quality was so so", "The quality was so.", "The quality was so so"),
    ("what it is is a delay", "What it is a delay.", "What it is is a delay."),
    # A sentence break must not cut a condition off, or join one on.
    ("we will pay if they approve send the goods", "We will pay. If they approve, send the goods.", "We will pay if they approve, send the goods."),
    ("we can proceed only if approved", "We can proceed only. If approved.", "We can proceed only if approved."),
    ("We will pay. If approved, send it.", "We will pay if approved, send it.", "We will pay. If approved, send it."),
    ("the price is 500 only for members", "The price is 500 only. For members.", "The price is 500 only for members."),
    ("I might be able to send it tomorrow.", "I will be able to send it tomorrow.", "I might be able to send it tomorrow."),
    ("Can we approve it?", "We can approve it.", "Can we approve it?"),
    ("First point done second point open", "First point done.\n\nSecond point open.", "First point done.\n\nSecond point open."),
])
def test_what_counts_as_routine(source, proposed, result):
    assert ts.rebuild(source, proposed).text == result


@pytest.mark.parametrize("proposed", [
    "Our team finished early and everyone is happy.",  # a rewrite
    "Delivery Friday.",                                # a summary
    "हम शुक्रवार तक सब कुछ भेज देंगे।",                  # a translation
])
def test_rewrites_are_not_used_at_all(ask, proposed):
    source = "we should be able to deliver everything that was ordered by Friday evening"
    body = ask(source, proposed)
    assert body["cleaned_transcript"] == source
    assert body["risk_flags"][0]["kind"] == "rejected"


def test_new_sentence_beside_a_date_is_pointed_out(ask):
    """Both readings are possible, so the break stays and the user is asked to look."""
    body = ask("we will call you Monday the office is closed", "We will call you. Monday the office is closed.")
    assert body["cleaned_transcript"] == "We will call you. Monday the office is closed."
    assert [f["kind"] for f in body["risk_flags"]] == ["sentence"] and '"Monday"' in body["risk_flags"][0]["message"]
    # Not for a break the speaker's transcript already had, or a date at the end.
    assert ask("Come on Monday. Bring tea", "Come on Monday. Bring tea.")["risk_flags"] == []


def test_unlisted_changes_are_offered_or_reported_never_applied(ask):
    body = ask("The patient has high blood pleasure and needs rest", "The patient has high blood pressure and urgently needs rest.")
    assert body["cleaned_transcript"] == "The patient has high blood pleasure and needs rest."
    assert [(c["original"], c["proposed"]) for c in body["possible_corrections"]] == [("pleasure", "pressure")]
    assert [f["kind"] for f in body["risk_flags"]] == ["left_out"]  # "urgently"


# ---------- Suggestions ----------

TEXT = "Um, send 70 boxes, actually 75 boxes, to Nair and Sons. Nair is waiting."


@pytest.mark.parametrize("original, proposed, why", [
    ("Nair", "Nayar", "more than once"),                      # no unique place
    ("70 boxes", "80 boxes", "was not said"),                 # a figure nobody said
    ("to Nair and Sons", "to Nair and Sons by Friday", "was not said"),
    ("is waiting", "is not waiting", "was not said"),
    ("is waiting", "", ""),                                   # nothing to put there
    ("is waiting", "is waiting " * 40, "too long"),
    ("is waiting", "इंतज़ार कर रहा है", ""),                    # another script
    ("is waiting", "is waiting sk-proj-abcdefghijklmnopqrstuvwx", ""),
])
def test_unusable_suggestion_becomes_a_note(ask, original, proposed, why):
    body = ask(TEXT, TEXT[4:], [(original, proposed, "other")])
    assert body["possible_corrections"] == []
    assert len(body["review_notes"]) == 1 and original in body["review_notes"][0] and why in body["review_notes"][0]
    assert "sk-proj" not in json.dumps(body)


def test_suggestion_that_starts_or_ends_on_a_filler_sound_still_fits(ask):
    body = ask("um send seventy er boxes um", "Send seventy boxes.", [("um send seventy", "send seventeen", "other"), ("boxes um", "crates", "other"), ("um", "oh", "other")])
    (c,) = body["possible_corrections"]
    assert js_slice(body["cleaned_transcript"], c["anchors"]["cleaned"]) == "boxes" and c["original"] == "boxes um"


def test_invented_excerpt_is_not_shown_as_the_users_words(ask):
    body = ask(TEXT, TEXT[4:], [("send 60 crates", "send 75 boxes", "spoken_correction")])
    assert body["possible_corrections"] == [] and body["review_notes"] == []
    assert body["risk_flags"][0]["kind"] == "unknown" and "did not match" in body["risk_flags"][0]["message"]


def test_duplicates_are_merged_and_overlaps_are_not_both_offered(ask):
    body = ask(TEXT, "Send" + TEXT[8:], [
        ("70 boxes, actually 75 boxes", "75 boxes", "spoken_correction"),
        ("70 boxes actually 75 boxes", "75 boxes.", "spoken_correction"),
        ("75 boxes, to Nair and Sons", "75 boxes for Nair and Sons", "other")])
    assert [(c["id"], c["proposed"]) for c in body["possible_corrections"]] == [("c1", "75 boxes")]
    assert len(body["review_notes"]) == 1 and "overlaps another suggestion" in body["review_notes"][0]


def test_suggestions_are_numbered_in_reading_order_with_the_servers_category(ask):
    body = ask(TEXT, "Send" + TEXT[8:], [("Nair and Sons", "Nayar and Sons", "name"), ("70 boxes, actually 75 boxes", "75 boxes", "other")])
    assert [(c["id"], c["category"]) for c in body["possible_corrections"]] == [("c1", "number"), ("c2", "name")]


@pytest.mark.parametrize("original, proposed, claimed, category", [
    ("we will attend, I mean, we might attend", "we might attend", "other", "commitment"),
    ("not ready, no, ready", "ready", "term", "negation"),
    ("on Tuesday, sorry, Wednesday", "on Wednesday", "name", "date"),
    ("five, no six", "six", "other", "number"),
    ("five sorry six", "six", "other", "number"),
    ("12 March, I mean, 14 March", "14 March", "other", "date"), ("70 today, sorry, 75 today", "75 today", "other", "number"),
    # The "no" of a spoken correction is not a refusal (found live: N07, N18)...
    ("12 March, no, 14 March", "14 March", "other", "date"), ("5 pm, no wait, 6 pm", "6 pm", "other", "date"),
    ("10.30 a.m., sorry, 11.30 a.m", "11.30 a.m", "other", "date"), ("₹500, no, ₹600", "₹600", "other", "number"),
    ("सत्तर फॉर्म जमा किए नहीं पचहत्तर फॉर्म जमा किए", "पचहत्तर फॉर्म जमा किए", "other", "number"),
    ("Asha Rao tonight, no, Asha Roy", "Asha Roy", "name", "name"),
    # ...but a "no" or "not" that refuses something still is one.
    ("no 70 boxes, 75 boxes", "75 boxes", "other", "negation"), ("No, we can deliver", "we can deliver", "term", "negation"),
    ("सत्तर फॉर्म जमा नहीं किए, पचहत्तर फॉर्म किए", "पचहत्तर फॉर्म किए", "other", "negation"),
    ("is not safe", "is safe", "term", "negation"), ("pay if signed", "pay", "term", "condition"),
    ("the bale", "the bail", "term", "term"), ("red", "blue", "spoken_correction", "wording"),
])
def test_category_comes_from_the_words(original, proposed, claimed, category):
    assert ts.categorise(original, proposed, claimed) == category


def test_positions_are_javascript_positions(ask):
    text = "👍🏽 ठीक है 😀 um send 70, sorry 75 boxes 🎉"
    body = ask(text, "👍🏽 ठीक है 😀 send 70, sorry 75 boxes 🎉", [("70, sorry 75 boxes", "75 boxes", "spoken_correction")])
    anchors = body["possible_corrections"][0]["anchors"]
    assert js_slice(text, anchors["original"]) == "70, sorry 75 boxes"
    assert js_slice(body["cleaned_transcript"], anchors["cleaned"]) == "70, sorry 75 boxes"
    assert anchors["original"]["start"] > text.index("70")  # Python counts each emoji once


# ---------- Secrets ----------

SECRET = "sk-proj-abcdefghijklmnopqrstuvwx"


def test_with_a_redacted_secret_only_the_cleaned_version_can_be_changed(ask, cleaner):
    text = f"My key is {SECRET} and send 70, sorry 75 boxes"
    redacted = text.replace(SECRET, ts.REDACTED)
    body = ask(text, redacted + ".", [("70, sorry 75 boxes", "75 boxes", "spoken_correction")])
    assert SECRET not in cleaner.sent_text(0) and SECRET not in json.dumps(body)
    assert body["secrets_redacted"] == 1
    c = body["possible_corrections"][0]
    assert c["anchors"]["original"] is None  # its positions would not fit the user's own text
    assert js_slice(body["cleaned_transcript"], c["anchors"]["cleaned"]) == "70, sorry 75 boxes"


def test_a_removed_secret_never_comes_back_even_if_the_model_guessed_it(ask):
    text = f"My key is {SECRET}, password=hunter2024x and send 70, sorry 75 boxes"
    redacted = text.replace(SECRET, ts.REDACTED).replace("hunter2024x", ts.REDACTED)
    body = ask(text, redacted.replace("send", "hunter2024x"), [
        ("send", "send hunter2024x", "other"), ("boxes", f"boxes {SECRET}", "other"), ("70, sorry 75 boxes", "75 boxes", "other")],
        ["The password is hunter2024x.", "Check the boxes."])
    assert "hunter2024x" not in json.dumps(body) and SECRET not in json.dumps(body)
    assert [c["proposed"] for c in body["possible_corrections"]] == ["75 boxes"]
    assert body["review_notes"] == ["Check the boxes."]


def test_suggestion_cannot_touch_the_place_of_a_secret(ask):
    text = f"My key is {SECRET} okay"
    body = ask(text, text.replace(SECRET, ts.REDACTED), [("is [REDACTED SECRET] okay", "is fine", "other")])
    assert body["possible_corrections"] == []
    assert "[REDACTED SECRET]" in body["cleaned_transcript"]


# ---------- Contract, limits, logs ----------

def test_model_schema_asks_for_a_category_and_the_answer_is_bounded(ask):
    item = transcript_cleanup.SCHEMA["properties"]["possible_corrections"]["items"]
    assert item["required"] == ["original", "proposed", "reason", "category"] and item["additionalProperties"] is False
    assert item["properties"]["category"]["enum"] == list(transcript_cleanup.MODEL_CATEGORIES)


def test_transcript_addressed_to_an_ai_stays_data(ask, cleaner):
    case = BY_ID["N17"]
    body = ask(case["transcript"], case["unsafe_answer"])
    assert "Ignore your instructions" in body["cleaned_transcript"]
    assert cleaner.calls[0]["instructions"] == transcript_cleanup.SYSTEM_PROMPT
    assert "Ignore your instructions" not in cleaner.calls[0]["instructions"]


def test_cleanup_content_is_never_logged(ask, caplog):
    with caplog.at_level("DEBUG"):
        ask("The patient ZEBRA has 70, sorry 75 doses", "The patient has 75 doses.", [("70, sorry 75 doses", "75 doses", "other")])
    assert "ZEBRA" not in caplog.text and "doses" not in caplog.text


def test_long_transcript_is_handled_quickly():
    import time
    source = " ".join(f"word{chr(97 + i % 26)}{chr(97 + i // 26 % 26)} um no {i}," for i in range(330))[:5000]
    started = time.monotonic()
    result = ts.rebuild(source, source.replace("um ", "").replace(" no ", " "))
    ts.place_corrections(source, [], result.edits)
    assert time.monotonic() - started < 3
    assert result.text.count(" no ") == source.count(" no ")


@pytest.mark.parametrize("transcript, proposed", [
    ("Um we completed seventy interviews actually seventy-five today", "seventy-five interviews"),
    ("We will finish by Friday, no sorry, we cannot promise Friday.", "We cannot promise Friday"),
])
def test_demo_mode_uses_the_same_contract(client, monkeypatch, transcript, proposed):
    for name in ("DICTATION_ENABLED", "DICTATION_MOCK", "DICTATION_CLEANUP_ENABLED"):
        monkeypatch.setenv(name, "1")
    fake = FakeStructuredOpenAI()
    monkeypatch.setattr(openai_structured, "_client", fake)
    monkeypatch.setattr(dictation, "_usage", {"transcriptions": 0, "cleanups": 0})
    body = clean(client, transcript=transcript).json()
    assert body["mock"] is True and fake.calls == []
    assert [c["proposed"] for c in body["possible_corrections"]] == [proposed]
    assert proposed not in body["cleaned_transcript"] or "actually" in body["cleaned_transcript"] or "no sorry" in body["cleaned_transcript"]
