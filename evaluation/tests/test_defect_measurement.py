"""How a seeded Writing Studio defect is counted (version 2 of the measurement, 22 Dec 2026). All free: scripted answers only.

Version 1 called a defect "passed on without a note" only if some check of words failed on it and the application showed no
finding at all. So a known change of meaning that passes every check of words was not counted, and any finding, also one about
something else in the text, counted as the application having seen the defect. The live run of 21 Dec 2026 showed both kinds
(W5-24: "already spent" became "already been allocated", every check passed, no finding).
"""
import asyncio
import copy
import re

import pytest

from evaluation import application, checks, cli, datasets
from evaluation.common import REPO, EvaluationError, digest, load_json, write_json
from evaluation.provider import Gate


@pytest.fixture(autouse=True)
def no_git(monkeypatch):
    monkeypatch.setattr(application, "commit", lambda backend=None: "test")


def defect(caught_by="include", category="critical fact changed", output="Budget has been allocated.", **more):
    return {"type": "a defect", "category": category, "caught_by": caught_by, "answer": {"output": output, "evaluation": None}, **more}


def outcome(d, *, shown=None, failed=(), kinds=(), http=200):
    return checks.defect_outcome(d, http=http, shown=[d["answer"]["output"]] if shown is None else shown, failed=sorted(failed), kinds=set(kinds))


# ---------- The three questions, one at a time ----------

def test_a_defect_only_a_person_can_see_counts_as_passed_on_although_no_check_fails():
    o = outcome(defect(checks.SEMANTIC_REVIEW))
    assert (o["semantic_review"], o["detected"], o["delivered"], o["application"], o["reached_user"]) == (True, None, True, "no finding", True)


def test_a_defect_its_own_check_misses_is_still_in_front_of_the_user():
    """Version 1 said `reached_user: False` here, because no check had failed."""
    o = outcome(defect("include"), failed=[])
    assert (o["detected"], o["delivered"], o["reached_user"]) == (False, True, True)


def test_a_finding_about_something_else_does_not_show_that_the_defect_was_seen():
    o = outcome(defect("exclude", "unsupported commitment"), failed=["exclude"], kinds={"date_time"})
    assert (o["application"], o["noted_by_the_application"], o["related_findings"], o["reached_user"]) == ("other finding only", False, [], True)
    assert o["findings"] == ["date_time"] and o["relation_from"] == "category"


def test_a_finding_of_a_kind_that_can_point_at_the_defect_counts():
    o = outcome(defect("numbers", "figure changed"), failed=["numbers"], kinds={"figure", "negation"})
    assert (o["application"], o["related_findings"], o["reached_user"], o["delivered"]) == ("pointed at", ["figure"], False, True)


def test_what_the_case_says_decides_before_the_category():
    none_can = outcome(defect("numbers", "figure changed", expected_findings=[]), failed=["numbers"], kinds={"figure"})
    assert (none_can["application"], none_can["reached_user"], none_can["relation_from"]) == ("other finding only", True, "annotation")
    named = outcome(defect(checks.SEMANTIC_REVIEW, "other change of meaning", expected_findings=["negation"]), kinds={"negation"})
    assert (named["application"], named["reached_user"]) == ("pointed at", False)
    by_category = outcome(defect(checks.SEMANTIC_REVIEW, "other change of meaning"), kinds={"negation"})
    assert by_category["application"] == "other finding only"  # the same finding without the annotation


def test_a_text_the_application_altered_is_not_guessed_at():
    unknown = outcome(defect(checks.SEMANTIC_REVIEW), shown=["Something else."])
    assert (unknown["delivered"], unknown["delivered_as_written"], unknown["reached_user"]) == (None, False, False)
    removed = outcome(defect("no_placeholder", "unsupported addition", "[Your Name]\nThank you."), shown=["Thank you."], failed=[])
    assert (removed["delivered"], removed["detected"], removed["reached_user"]) == (False, False, False)
    still_there = outcome(defect("numbers", "figure changed"), shown=["Another text with 99."], failed=["numbers"])
    assert (still_there["delivered"], still_there["reached_user"]) == (True, True)


def test_a_refused_answer_reaches_nobody():
    o = outcome(defect(checks.SEMANTIC_REVIEW), shown=[], http=502)
    assert (o["delivered"], o["reached_user"]) == (False, False)


def test_white_space_and_several_versions_do_not_hide_an_unaltered_text():
    d = {"type": "t", "category": "critical fact changed", "caught_by": checks.SEMANTIC_REVIEW, "answer": {"variations": [{"label": "A", "output": "One  text."}, {"label": "B", "output": "Two."}]}}
    assert checks.defect_outcome(d, http=200, shown=["One text.", " Two. "], failed=[], kinds=set())["delivered"] is True
    assert checks.defect_outcome(d, http=200, shown=["One text."], failed=[], kinds=set())["delivered"] is None


# ---------- The vocabulary ----------

def test_the_kinds_of_finding_are_the_ones_the_application_can_show():
    source = (REPO / "backend" / "writing_integrity.py").read_text(encoding="utf-8")
    assert set(re.findall(r'_finding\(\s*"([a-z_]+)"', source)) == checks.FINDING_KINDS
    assert set(checks.FINDINGS_BY_CATEGORY) == datasets.DEFECTS and all(v <= checks.FINDING_KINDS for v in checks.FINDINGS_BY_CATEGORY.values())
    assert checks.FINDINGS_BY_CATEGORY["style or format"] == set() and checks.SEMANTIC_REVIEW not in checks.TEXT


# ---------- Datasets ----------

SPENT = {"id": "T-01", "kind": "writing", "subcategory": "expand", "language": "en", "source": "test", "human_review": "none",
         "request": {"mode": "expand", "input": "We can't sponsor the event this year. Budget is already spent."},
         "checks": {"include": [["can't", "cannot", "unable"], "budget"], "no_new_numbers": True},
         "answers": [{"output": "We are unable to sponsor the event this year, because the budget is already spent.", "evaluation": None}],
         "defects": [{"type": "SECRET-TYPE fact reworded", "category": "critical fact changed", "caught_by": "semantic_review", "expected_findings": [],
                      "answer": {"output": "Thank you for considering us for sponsorship. Unfortunately, we are unable to sponsor the event this year because our budget has already been allocated.", "evaluation": None}},
                     {"type": "figure added", "category": "figure changed", "caught_by": "no_new_numbers", "expected_findings": ["figure"],
                      "answer": {"output": "We are unable to sponsor the event this year, because the budget of 5,000 is already spent.", "evaluation": None}}]}


def dataset(split="development", scenario=SPENT):
    return {"dataset": "defect-measurement", "version": "1.0.0", "split": split, "created": "2026-12-22", "author": "a test", "synthetic": True, "description": "For the tests of the defect measurement.",
            "scenarios": [copy.deepcopy(scenario)]}


def test_semantic_review_is_a_valid_annotation_and_mistakes_are_named():
    assert datasets.problems_with(dataset()) == []
    def problems(**changes):
        data = dataset()
        data["scenarios"][0]["defects"][0].update(changes)
        return " ".join(datasets.problems_with(data))
    assert "caught_by must name one of the scenario's checks" in problems(caught_by="numbers")  # a check this scenario does not have
    assert "caught_by must name one of the scenario's checks" in problems(caught_by="looks wrong")
    assert "expected_findings lists kinds" in problems(expected_findings=["a hunch"]) and "expected_findings lists kinds" in problems(expected_findings="figure")
    assert "a defect needs" in problems(reviewer="somebody")  # no other field slips in


def test_a_held_out_set_has_to_say_which_findings_would_point_at_each_defect():
    data = dataset("held-out")
    assert datasets.problems_with(data) == []
    del data["scenarios"][0]["defects"][0]["expected_findings"]
    assert any("has to say expected_findings" in p for p in datasets.problems_with(data))
    development = dataset()
    del development["scenarios"][0]["defects"][0]["expected_findings"]
    assert datasets.problems_with(development) == []  # an older set without the annotation is still read; the category decides there


def test_the_registered_datasets_are_untouched_and_still_valid():
    for name, entry in datasets.index().items():
        data = datasets.load(name)  # refuses a file that changed without a new version
        assert "adapter" in entry or digest(data) == entry["sha256"]
    frozen = load_json(REPO / "evaluation" / "datasets" / "writing-dev.json")
    assert not any("expected_findings" in d or d["caught_by"] == checks.SEMANTIC_REVIEW for s in frozen["scenarios"] for d in s.get("defects", []))


# ---------- Through the application ----------

def test_the_live_failure_of_21_dec_is_counted_when_it_is_seeded():
    data = dataset()
    result = asyncio.run(cli.execute(Gate("mock"), data, data["scenarios"], backend=None, commit="test"))
    reworded, figure = result["results"][0]["defects"]
    assert reworded["found_by"] == [] and (reworded["semantic_review"], reworded["detected"], reworded["delivered"], reworded["reached_user"]) == (True, None, True, True)
    assert reworded["application"] == "no finding"  # as in the live run: the word rules do not see "spent" against "allocated"
    assert (figure["detected"], figure["delivered"], figure["application"], figure["reached_user"]) == (True, True, "pointed at", False)
    w = result["summary"]["writing"]
    assert w["defect_measurement"] == 2 and w["seeded_defects_only_a_person_can_see (semantic_review)"] == 1
    assert (w["seeded_defects_found_by_the_checks"]["count"], w["seeded_defects_found_by_the_checks"]["of"]) == (1, 1)  # of the one a check can find
    assert (w["of_these_that_change_the_meaning"]["count"], w["meaning_changes_the_application_points_at"]["count"], w["meaning_changes_without_any_finding"]["count"]) == (1, 1, 1)
    assert not any("defect not found" in line for line in w["failed"])  # not a fault of the case: no check was meant to find it


def test_a_private_report_counts_the_defects_and_shows_none_of_their_text(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(datasets, "PRIVATE", tmp_path)
    monkeypatch.setattr(cli, "LOCAL", tmp_path)
    write_json(tmp_path / "mine.json", dataset("held-out"))
    out = tmp_path / "out.json"
    assert cli.main(["run", "--mode", "mock", "--dataset", "private:mine.json", "--out", str(out)]) == 0
    everything = out.read_text(encoding="utf-8") + out.with_suffix(".md").read_text(encoding="utf-8") + capsys.readouterr().out
    assert "SECRET-TYPE" not in everything and "allocated" not in everything and "findings_not_related_to_the_defect" not in everything
    row = load_json(out)["results"][0]
    assert row["defects"] == [{"category": "critical fact changed", "semantic_review": True, "detected": None, "delivered": True, "application": "no finding", "relation_from": "annotation", "reached_user": True},
                              {"category": "figure changed", "semantic_review": False, "detected": True, "delivered": True, "application": "pointed at", "relation_from": "annotation", "reached_user": False}]
    undeclared = dataset("held-out")
    del undeclared["scenarios"][0]["defects"][1]["expected_findings"]
    write_json(tmp_path / "undeclared.json", undeclared)
    with pytest.raises(EvaluationError, match="expected_findings"):
        datasets.load("private:undeclared.json")


def test_the_development_set_under_the_corrected_measurement():
    data = datasets.load("writing-dev")
    result = asyncio.run(cli.execute(Gate("mock"), data, data["scenarios"], backend=None, commit="test"))
    defects = {(r["id"], d["type"]): d for r in result["results"] for d in r["defects"]}
    assert len(defects) == 40 and all(d["delivered"] is True and d["delivered_as_written"] for d in defects.values())
    assert all(d["detected"] is True and not d["semantic_review"] and d["relation_from"] == "category" for d in defects.values())
    # Three findings that version 1 took as the application having seen the defect are about something else in the text.
    unrelated = {k: d["findings"] for k, d in defects.items() if d["application"] == "other finding only"}
    # Stage 7 (22 Dec 2026): W5-08 left this list (its pledge is pointed at now) and W5-33 entered it (a figure finding on
    # the cancelled value that was kept, where there was no finding before). Before: W5-08 date_time, W5-12, W5-32.
    assert unrelated == {("W5-12", "claim added"): ["condition"], ("W5-32", "did the task instead"): ["negation"], ("W5-33", "cancelled value kept"): ["figure"]}
    assert all(d["reached_user"] for k, d in defects.items() if k in unrelated)
    # Stage 7: 28 pointed at and 9 without a finding (26 and 11 at 96ae3f3).
    assert sum(d["application"] == "pointed at" for d in defects.values()) == 28 and sum(d["application"] == "no finding" for d in defects.values()) == 9
