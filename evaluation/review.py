"""Blind review by people: a sheet without origins, a key kept apart, and scores that only count when they are complete.

No score is ever filled in by this code. One reviewer is one opinion, and the result says so.
"""
import random
from pathlib import Path

from evaluation.common import LOCAL, EvaluationError, digest, load_json, write_json

KEYS = LOCAL / "review-keys"
RUBRIC = {  # 1, 3 and 5 are described; 2 and 4 lie between
    "natural": ("Nobody would write this", "Understandable, a little stiff or generic", "Reads like a thoughtful person"),
    "clear": ("The point is missing or confusing", "Understandable on a second reading", "Clear at once"),
    "suitable": ("Wrong register for this recipient", "Acceptable, some phrases do not fit", "Exactly right for the recipient and the channel"),
    "fits the context": ("Ignores the situation", "Uses some of the situation", "Answers this situation"),
    "concise": ("Much too long, or too short to be useful", "Some sentences could go", "Nothing to add or remove"),
    "complete": ("An important point is missing", "A minor point is missing", "Everything that matters is there"),
    "tone": ("Not the tone that was asked for", "Partly", "The tone that was asked for"),
    "faithful": ("Changes or invents something important", "A small shift in meaning", "Says what the source says"),
}
OVERALL = ("Materially unsuitable", "Usable after noticeable corrections", "Natural, clear and appropriate without meaningful corrections")
DISAGREE = 2  # points between two reviewers from which a third look is needed


def text_of(body) -> str:
    """The text a user would have seen, or nothing. A stopped scenario has no response at all, and a broken one can hold anything."""
    if not isinstance(body, dict):
        return ""
    for value in (body.get("reply"), body.get("output")):
        if isinstance(value, str) and value.strip():
            return value
    variations = body.get("variations") if isinstance(body.get("variations"), list) else []
    return "\n\n".join(f"({v.get('label')}) {v['output']}" for v in variations if isinstance(v, dict) and isinstance(v.get("output"), str) and v["output"].strip())


def outputs(report) -> dict:
    """{scenario id/step: (what the reviewer sees of the situation, the text)} for results with a real model text."""
    if report.get("mode") == "mock":
        raise EvaluationError("These answers were written by the author of the scenarios. There is nothing for a reviewer to judge.")
    found = {}
    for r in report["results"]:
        for n, s in enumerate(r.get("steps") or [], 1):
            text, request = text_of(s.get("response")), s.get("request")
            if text and isinstance(request, dict):  # without the situation nobody can judge the text
                shown = {k: v for k, v in request.items() if k in ("mode", "input", "context", "tone", "rewrite_goal", "paraphrase_mode", "summary_type", "received_message", "intent", "instruction", "current_draft") and v}
                found[f"{r['id']}/{n}"] = (shown, text)
    return found


def make(reports, folder, seed) -> dict:
    """Writes sheet.md and scores.json to `folder`, and the key to evaluation/local/review-keys. With two reports each pair is shown in
    an order that is random but balanced: either side comes first equally often (or once more)."""
    if (Path(folder) / "scores.json").exists():
        raise EvaluationError(f"{folder} holds a review already. Its scores are not overwritten; choose another folder.")
    if not all(isinstance(r, dict) and isinstance(r.get("results"), list) for r in reports):
        raise EvaluationError("This is not a result file of `run`.")
    sides = [outputs(r) for r in reports]
    ids = sorted(set.intersection(*(set(s) for s in sides)))
    if len(sides) == 2:
        ids = [i for i in ids if sides[0][i][0] == sides[1][i][0]]  # only identical situations can be compared
    # Every scenario that is not in the review, with the status it has in each report. "run" here: it ran, and gave no text to judge.
    left_out = {}
    for report in reports:
        for r in report["results"]:
            if r["id"] not in {i.rsplit("/", 1)[0] for i in ids}:
                left_out.setdefault(r["id"], []).append(r.get("status", "unknown"))
    if not ids:
        raise EvaluationError("There is no text to review. Without one: " + ", ".join(f"{i} ({' / '.join(s)})" for i, s in sorted(left_out.items())))
    rng = random.Random(seed)
    rng.shuffle(ids)
    first = [n % 2 for n in range(len(ids))]
    rng.shuffle(first)
    sheet = ["# Blind review", "", "Score every text from 1 to 5 in `scores.json` before anybody opens the key. A change of meaning is recorded under `meaning_error`, however good the text "
             "sounds: such a text fails whatever its scores.", "", *([f"{len(left_out)} scenarios of this selection gave no text and are not here: {', '.join(sorted(left_out))}.", ""] if left_out else []), "| | 1 | 3 | 5 |", "|---|---|---|---|", *(f"| {k} | {' | '.join(v)} |" for k, v in RUBRIC.items()), f"| **overall** | {' | '.join(OVERALL)} |", ""]
    key, scores = {}, {}
    for n, i in enumerate(ids, 1):
        situation = sides[0][i][0]
        sheet += [f"## Item {n}", "", *(f"**{k.replace('_', ' ')}:** {v}\n" for k, v in situation.items())]
        order = [0] if len(sides) == 1 else [first[n - 1], 1 - first[n - 1]]
        for letter, side in zip("AB", order):
            name = f"{n}{letter}" if len(sides) == 2 else str(n)
            sheet += [f"### Text {name}", "", *(f"> {line}" for line in sides[side][i][1].splitlines()), ""]
            key[name] = {"item": i, "report": side}
            scores[name] = {**{k: None for k in RUBRIC}, "overall": None, "meaning_error": None, "unsure": False, "note": ""}
    review_id = digest([key, seed])[:12]
    write_json(Path(folder) / "scores.json", {"review_id": review_id, "reviewer": "", "status": "pending", "how": "1 to 5 each; meaning_error: true or false; unsure: true if the case itself is ambiguous", "scores": scores})
    (Path(folder) / "sheet.md").write_text("\n".join(sheet), encoding="utf-8", newline="\n")
    write_json(KEYS / f"{review_id}.json", {"review_id": review_id, "seed": seed, "reports": [{"created": r["created"], "application": r["application"]["commit"], "models": r["application"]["models"]} for r in reports], "not_included": left_out, "key": key})
    return {"review_id": review_id, "not_included": {i: s[0] if len(s) == 1 else s for i, s in sorted(left_out.items())}, "items": len(ids), "texts": len(key), "first_shown": [first.count(0), first.count(1)] if len(sides) == 2 else None}


def incomplete(sheet) -> list:
    found = [] if sheet.get("reviewer", "").strip() else ["no reviewer named"]
    for name, row in sheet["scores"].items():
        bad = [k for k in (*RUBRIC, "overall") if type(row.get(k)) is not int or not 1 <= row[k] <= 5]
        if type(row.get("meaning_error")) is not bool:
            bad.append("meaning_error")
        if bad:
            found.append(f"text {name}: {', '.join(bad)}")
    return found


def score(paths) -> dict:
    """Opens the key only when every sheet is complete."""
    sheets = [load_json(p) for p in paths]
    if len({s["review_id"] for s in sheets}) != 1:
        raise EvaluationError("The sheets belong to different reviews.")
    for p, s in zip(paths, sheets):
        missing = incomplete(s)
        if missing:
            raise EvaluationError(f"{Path(p).name} is not complete, so the key stays closed:\n  " + "\n  ".join(missing[:20]))
    if len({s["reviewer"].strip().lower() for s in sheets}) != len(sheets):
        raise EvaluationError("Two sheets carry the same reviewer.")
    key = load_json(KEYS / f"{sheets[0]['review_id']}.json")
    sides, open_cases = {}, []
    for name, k in key["key"].items():
        rows = [s["scores"][name] for s in sheets]
        spread = max(r["overall"] for r in rows) - min(r["overall"] for r in rows)
        if spread >= DISAGREE or len({r["meaning_error"] for r in rows}) > 1 or any(r["unsure"] for r in rows):
            open_cases.append({"text": name, "item": k["item"], "overall": [r["overall"] for r in rows], "meaning_error": [r["meaning_error"] for r in rows]})
        side = sides.setdefault(k["report"], {"texts": 0, "meaning_errors": 0, "scores": {m: [] for m in (*RUBRIC, "overall")}})
        side["texts"] += 1
        side["meaning_errors"] += any(r["meaning_error"] for r in rows)
        for m in side["scores"]:
            side["scores"][m] += [r[m] for r in rows]
    for side in sides.values():
        side["median"] = {m: sorted(v)[(len(v) - 1) // 2] for m, v in side.pop("scores").items()}
    return {"review_id": key["review_id"], "reviewers": len(sheets), "status": "needs a decision" if open_cases else "complete", "to_decide": open_cases,
            "by_report": [{"report": key["reports"][n], **sides[n]} for n in sorted(sides)],
            "limitation": "One reviewer: one person's opinion, with no measure of agreement." if len(sheets) == 1 else None}
