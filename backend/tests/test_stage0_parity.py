"""Stage 0 of the reliability roadmap: do the server's and the browser's safety-sensitive text rules agree?

Smart Dictation checks a cleaned transcript twice. The server rebuilds it from the spoken words
(transcript_safety.rebuild) and then compares word classes on the final text (transcript_cleanup.risk_flags). The
browser repeats that last comparison with its own copy of the word lists (frontend/src/lib/dictation/cleanup.js,
forbiddenChanges) as "a second, independent check", and places the server's suggestions by the positions it is given
(corrections.js).

What has to agree, and is tested here:
  - the five word classes of the final-text check: numbers, negations, commitments, uncertainty, dates;
  - the positions of a suggestion in the transcript and in the cleaned text.
What differs on purpose, and is only recorded:
  - the server's rebuild also knows conditions ("if", "only", "unless"), spoken Hindi numbers, sentence ties and polarity
    words. Neither final-text check has those classes, on the server or in the browser.

The browser's modules run unchanged under Node (stage0_browser_bridge.mjs). Where Node cannot do that, these tests are
skipped and reported as skipped. The known differences are pinned as strict expected failures; nothing here changes a list.
"""
import re
from pathlib import Path

import pytest

import stage0_support as s0
import transcript_cleanup
import transcript_safety as ts
from stage0_support import ask  # noqa: F401 (fixture)
from test_dictation import cleaner, client, enabled  # noqa: F401 (fixtures)

CLEANUP_JS = (Path(__file__).resolve().parents[2] / "frontend" / "src" / "lib" / "dictation" / "cleanup.js").read_text(encoding="utf-8")
# The five classes of transcript_cleanup.risk_flags, under the names the browser uses for them.
SERVER_LISTS = {"number": ts.NUMBER_WORDS, "negation": ts.NEGATIONS, "commitment": ts.COMMITMENTS, "uncertainty": ts.UNCERTAINTY, "date": ts.DATES}
JS_NAMES = {"number": "NUMBER_WORDS", "negation": "NEGATIONS", "commitment": "COMMITMENTS", "uncertainty": "UNCERTAINTY", "date": "DATES"}
SERVER_KINDS = {"numbers": "number", "negation": "negation", "commitment": "commitment", "uncertainty": "uncertainty", "dates": "date"}

# Words the server's list has and the browser's does not, as found on 20 Dec 2026.
KNOWN_GAPS = {
    "negation": {"nahee"},
    "commitment": {"promises"},
    "date": set("somvar mangalvar budhvar guruvar shukravar shanivar ravivar सोमवार मंगलवार बुधवार गुरुवार शुक्रवार शनिवार रविवार आज कल परसों मंडे फ्राइडे".split()),
}
# On the server's list only, and no gap: the browser reads every word that ends in "n't" as a negation.
COVERED_BY_A_RULE = {"negation": {"mustn't"}}


def _browser_list(name):
    block = re.search(rf"const {name} = words\(`(.*?)`\)", CLEANUP_JS, re.DOTALL)
    s0.require(block, f"{name} was not found in cleanup.js")
    return set(block[1].split())


def _risk_kinds(words):
    return dict(zip(words, s0.browser([{"op": "riskKind", "words": words}])[0]))


# ---------- The word lists ----------

@pytest.mark.parametrize("kind", SERVER_LISTS)
def test_parity_the_browser_gives_every_server_word_its_class(kind):
    words = sorted(SERVER_LISTS[kind] - KNOWN_GAPS.get(kind, set()))
    assert {word: found for word, found in _risk_kinds(words).items() if found != kind} == {}


@pytest.mark.parametrize("kind", [pytest.param(kind, marks=s0.known("server and browser word lists", f"the browser's list of {kind} words lacks: {' '.join(sorted(gap))}"))
                                  for kind, gap in KNOWN_GAPS.items()])
def test_parity_known_gap_in_the_browsers_word_list(kind):
    words = sorted(KNOWN_GAPS[kind])
    assert {word: found for word, found in _risk_kinds(words).items() if found != kind} == {}


@pytest.mark.parametrize("kind", SERVER_LISTS)
def test_parity_the_browsers_list_has_no_word_the_server_lacks(kind):
    assert _browser_list(JS_NAMES[kind]) - SERVER_LISTS[kind] == set()


@pytest.mark.parametrize("kind", SERVER_LISTS)
def test_parity_the_known_gaps_are_the_only_differences_between_the_lists(kind):
    """Read from the two source files, so it also holds where Node is not installed."""
    assert SERVER_LISTS[kind] - _browser_list(JS_NAMES[kind]) == KNOWN_GAPS.get(kind, set()) | COVERED_BY_A_RULE.get(kind, set())


# ---------- The final-text check itself ----------

PAIRS = [
    ("we are not cancelling the order", "We are cancelling the order."),
    ("we can't promise friday", "We can promise Friday."),
    ("we mustn't park here", "We park here."),                      # not on the browser's list; its "n't" rule sees it
    ("report abhi ready nahi hai", "Report abhi ready hai."),
    ("रिपोर्ट तैयार नहीं है", "रिपोर्ट तैयार है।"),
    ("we need forty-five badges", "We need forty badges."),
    ("the fee is 500 rupees", "The fee is 600 rupees."),
    ("we will deliver on friday", "We deliver on Friday."),
    ("we will deliver on friday", "We will deliver on Monday."),
    ("maybe we can come", "We can come."),
    ("meeting kal hai", "Meeting hai."),
    ("um we met at the gate", "We met at the gate."),               # a filler sound only: nothing to report
    ("the bus leaves at 7 we meet at the gate", "The bus leaves at 7. We meet at the gate."),
]
GAP_PAIRS = [
    ("report abhi ready nahee hai", "Report abhi ready hai."),      # "nahee"
    ("he promises to call", "He calls."),                           # "promises"
    ("meeting somvar ko hai", "Meeting hai."),                      # a Hindi day name in Latin script
    ("बैठक सोमवार को है", "बैठक है।"),                                # and in Devanagari
]
BLIND_PAIRS = [
    ("we can ship only if the payment arrives", "We can ship. The payment arrives."),
    ("the event goes ahead unless it rains", "The event goes ahead."),
    ("हमने पचास फॉर्म जमा किए", "हमने फॉर्म जमा किए।"),                # a spoken Hindi number
]


def _both_checks(pairs):
    browser = s0.browser([{"op": "forbidden", "pairs": pairs}])[0]
    server = [sorted(SERVER_KINDS[flag["kind"]] for flag in transcript_cleanup.risk_flags(source, cleaned)) for source, cleaned in pairs]
    return server, [sorted(kinds) for kinds in browser]


def test_parity_both_final_text_checks_report_the_same_classes():
    server, browser = _both_checks(PAIRS)
    assert browser == server
    assert server[0] == ["negation"] and server[-1] == [] and server[-2] == []  # the pairs do exercise both outcomes


@pytest.mark.parametrize("pair", [pytest.param(pair, id=pair[0], marks=s0.known("server and browser word lists", "the server reports the change, the browser's second check does not"))
                                  for pair in GAP_PAIRS])
def test_parity_known_gap_the_browsers_second_check_misses_what_the_server_reports(pair):
    server, browser = _both_checks([pair])
    s0.require(server[0], "the server's check does not report this change either, so it is no difference between the two")
    assert browser == server


BLIND_WHY = ("a lost condition is seen by no final-text check (owner, 20 Dec 2026: condition preservation belongs to stage 2)",
             "a lost condition is seen by no final-text check (owner, 20 Dec 2026: condition preservation belongs to stage 2)",
             "a lost spoken Hindi number is seen by no final-text check (recorded; no decision yet)")


@pytest.mark.parametrize("pair", [pytest.param(pair, id=pair[0], marks=s0.known("final-text checks", why)) for pair, why in zip(BLIND_PAIRS, BLIND_WHY)])
def test_parity_known_gap_a_lost_condition_or_hindi_number_is_seen_by_a_final_text_check(pair):
    """Not a difference between the two: both are blind in the same way. The rebuild still protects these words (next test)."""
    server, browser = _both_checks([pair])
    assert server[0] or browser[0]


@pytest.mark.parametrize("pair", BLIND_PAIRS, ids=lambda pair: pair[0])
def test_parity_the_rebuild_protects_what_the_final_text_checks_cannot_see(pair):
    source, damaged = pair
    assert s0.keys(ts.rebuild(source, damaged).text) == s0.keys(source)


# ---------- Positions of suggestions, and what accepting one does in the browser ----------

POLICY_CASES = s0.load_cases()["sections"]["p5_21"]["cases"] + s0.load_cases()["sections"]["name_policy"]["cases"]
FILLERS = "um we need forty, sorry, forty-five uh name badges 👍🏽 for the workshop"


def _accept_in_the_browser(body, transcript):
    original, cleaned = s0.browser([
        {"op": "accept", "version": "original", "text": transcript, "corrections": body["possible_corrections"]},
        {"op": "accept", "version": "cleaned", "text": body["cleaned_transcript"], "corrections": body["possible_corrections"]}])
    return original, cleaned


def test_parity_the_browser_places_every_suggestion_where_the_server_put_it(ask):
    """Both versions of the text, for every suggestion the policy cases produce today, and one transcript with filler
    sounds and an emoji, where the two versions differ in length and the positions count UTF-16 units."""
    answers = [(case["transcript"], ask(case["transcript"], case["routine_cleanup"], [case["listed"]])) for case in POLICY_CASES]
    answers += [(case["transcript"], ask(case["transcript"], case["silent_cleanup"])) for case in POLICY_CASES]
    answers.append((FILLERS, ask(FILLERS, "We need forty, sorry, forty-five name badges 👍🏽 for the workshop.",
                                 [{"original": "forty, sorry, forty-five", "proposed": "forty-five", "category": "spoken_correction"}])))
    offered = 0
    for transcript, body in answers:
        ids = [c["id"] for c in body["possible_corrections"]]
        offered += len(ids)
        original, cleaned = _accept_in_the_browser(body, transcript)
        assert original["placed"] == ids and cleaned["placed"] == ids
        for c in body["possible_corrections"]:
            # Accepting it gives the same words in both versions, and in the transcript exactly what the server's position says.
            assert original["results"][c["id"]] == s0.accepted(transcript, c)
            assert s0.keys(cleaned["results"][c["id"]]) == s0.keys(original["results"][c["id"]])
    s0.require(offered >= 40, "too few suggestions were offered for this test to say anything")


def test_parity_the_browser_applies_an_offered_suggestion_as_it_is(ask):
    """Recorded, not a defect of the browser: accepting applies the server's replacement without judging its content.
    So what may be offered is decided on the server alone. The browser's own word check would see this change."""
    case = next(c for c in POLICY_CASES if c["id"] == "S0-21-D1")
    body = ask(case["transcript"], case["routine_cleanup"], [case["listed"]])
    s0.require(len(body["possible_corrections"]) == 1, "the harmful suggestion is no longer offered: this record belongs to P5-21 and can go")
    original, _ = _accept_in_the_browser(body, case["transcript"])
    (text,) = original["results"].values()
    assert "not" not in s0.keys(text)
    assert s0.browser([{"op": "forbidden", "pairs": [[case["transcript"], text]]}])[0] == [["negation"]]
