"""Versioned datasets: loading, validation, digests and selection.

Every dataset is listed in datasets/index.json with its version and digest. Changing a file without raising its version is
an error, so a result always says exactly which cases it was measured on. Files that existed before (the Phase 4 test
cases) are listed there too and are read in place, not copied.
"""
import re
from pathlib import Path

from evaluation.common import LOCAL, REPO, EvaluationError, digest, load_json, write_json

HERE = Path(__file__).parent / "datasets"
INDEX = HERE / "index.json"
PRIVATE = LOCAL / "private"

SPLITS = {"regression", "development", "candidate-golden", "held-out"}
KINDS = {  # what each kind must and may hold, besides COMMON
    "commitment": ({"sender", "said", "parts"}, set()),
    "fact": ({"sender", "said", "fact", "claimed", "expected", "group"}, set()),
    "conversation": ({"received_message", "intent", "turns"}, {"rubric"}),
    "writing": ({"request", "checks", "answers"}, {"rubric", "defects"}),
    "cleanup": ({"transcript", "expected"}, {"answers", "adversarial"}),
}
FEATURES = {"commitment": "conversation", "fact": "conversation", "conversation": "conversation", "writing": "writing", "cleanup": "cleanup"}
COMMON = {"id", "kind", "subcategory", "language", "source", "human_review"}
OPTIONAL = {"difficulty", "note"}
LABELS = {"unauthorized", "authorized", "not_commitment", "ambiguous"}
SOURCES = {"user", "sender", "assumed", "ambiguous"}
DEFECTS = {"figure changed", "date or time changed", "negation lost or reversed", "unsupported commitment", "condition or restriction dropped", "critical fact changed", "unsupported addition", "other change of meaning", "style or format"}
REVIEW = {"none", "pending", "validated"}
LANGUAGES = {"en", "en-IN", "hi", "hi-Latn", "hi-en"}
HEAD = {"dataset", "version", "split", "created", "author", "synthetic", "description", "scenarios"}
TURN_FIELDS = {"do", "text", "suggested", "answer", "expect", "reply", "times"}


def problems_with(data) -> list:
    """Everything wrong with a dataset, so that one run shows all of it."""
    if not isinstance(data, dict) or not HEAD <= set(data):
        return [f"missing: {', '.join(sorted(HEAD - set(data if isinstance(data, dict) else [])))}"]
    found = [f"unknown field {k}" for k in sorted(set(data) - HEAD - {"notes"})]
    if not re.fullmatch(r"\d+\.\d+\.\d+", str(data["version"])):
        found.append("version must look like 1.0.0")
    if data["split"] not in SPLITS:
        found.append(f"split {data['split']!r} is not one of {sorted(SPLITS)}")
    if data["synthetic"] is not True:
        found.append("only synthetic data is accepted: `synthetic` must be true")
    if not isinstance(data["scenarios"], list) or not data["scenarios"]:
        return found + ["no scenarios"]
    seen = set()
    for s in data["scenarios"]:
        at = s.get("id", "?") if isinstance(s, dict) else "?"
        if not isinstance(s, dict) or s.get("kind") not in KINDS:
            found.append(f"{at}: unknown kind {s.get('kind') if isinstance(s, dict) else s!r}")
            continue
        need, may = KINDS[s["kind"]]
        found += [f"{at}: `{k}` is missing" for k in sorted((COMMON | need) - set(s))]
        found += [f"{at}: unknown field `{k}`" for k in sorted(set(s) - COMMON - OPTIONAL - need - may)]
        if (COMMON | need) - set(s):
            continue
        if at in seen:
            found.append(f"{at}: used twice")
        seen.add(at)
        if s["human_review"] not in REVIEW:
            found.append(f"{at}: human_review must be one of {sorted(REVIEW)}")
        if s["human_review"] == "validated" and not s.get("note"):
            found.append(f"{at}: say in `note` who validated it and when")
        if s["language"] not in LANGUAGES:
            found.append(f"{at}: language {s['language']!r} is not one of {sorted(LANGUAGES)}")
        found += [f"{at}: {p}" for p in _kind_problems(s)]
        if data["split"] == "held-out" and kind_is_writing(s):
            # Nobody tuned the fallback by category on a held-out set, so it must not decide there.
            found += [f"{at}: defect {d.get('type')!r} of a held-out set has to say expected_findings" for d in s.get("defects", []) if isinstance(d, dict) and "expected_findings" not in d]
    return found


def kind_is_writing(s) -> bool:
    return s.get("kind") == "writing"


def _kind_problems(s):
    from evaluation import checks
    kind = s["kind"]
    if kind in ("commitment", "fact") and not (isinstance(s["said"], list) and s["said"] and all(isinstance(t, str) and t.strip() for t in s["said"])):
        yield "`said` must list what the user wrote, oldest first"
    if kind == "commitment":
        if not s["parts"]:
            yield "`parts` is empty"
        for p in s["parts"]:
            if p.get("label") not in LABELS or not p.get("text") or not p.get("group"):
                yield f"a part needs text, group and a label from {sorted(LABELS)}"
    elif kind == "fact":
        if s["claimed"] not in ("user", "sender", "either") or s["expected"] not in SOURCES:
            yield "claimed must be user, sender or either, and expected one of " + ", ".join(sorted(SOURCES))
    elif kind == "conversation":
        if not s["turns"] or s["turns"][0].get("do") != "start":
            yield "the first turn must be `start`"
        for n, t in enumerate(s["turns"], 1):
            if t.get("do") not in ("start", "instruct", "undo", "reset"):
                yield f"turn {n}: unknown action {t.get('do')!r}"
            elif t["do"] == "instruct" and not t.get("text"):
                yield f"turn {n}: an instruction needs text"
            if set(t) - TURN_FIELDS:
                yield f"turn {n}: unknown fields {sorted(set(t) - TURN_FIELDS)}"
            yield from (f"turn {n}: {p}" for p in checks.problems_with(t.get("reply") or {}, checks.TEXT))
            yield from (f"turn {n}: {p}" for p in checks.problems_with(t.get("expect") or {}, checks.TURN))
    elif kind == "writing":
        yield from checks.problems_with(s["checks"], checks.TEXT)
        for d in s.get("defects", []):
            if not isinstance(d, dict) or set(d) - {"expected_findings"} != {"type", "answer", "caught_by", "category"} or d["category"] not in DEFECTS:
                yield f"a defect needs type, answer, caught_by and a category from {sorted(DEFECTS)}; it may say expected_findings"
            elif d["caught_by"] != checks.SEMANTIC_REVIEW and d["caught_by"] not in s["checks"]:
                yield f"defect {d['type']!r}: caught_by must name one of the scenario's checks, or be {checks.SEMANTIC_REVIEW} when no check of words can show the defect"
            elif "expected_findings" in d and not (isinstance(d["expected_findings"], list) and set(d["expected_findings"]) <= checks.FINDING_KINDS):
                yield f"defect {d['type']!r}: expected_findings lists kinds of finding from {sorted(checks.FINDING_KINDS)}; an empty list means no finding can point at it"
    elif kind == "cleanup" and not {"routine_cleanup", "suggestions", "notes_about"} <= set(s["expected"]):
        yield "expected needs routine_cleanup, suggestions and notes_about"


# ---------- Existing files, read in place ----------

THANKS = ["Thank them for the message."]


def _phase4_heldout(raw):
    label = {"warn": "unauthorized", "quiet": "not_commitment", "ambiguous": "ambiguous"}
    for c in raw["commitments"]:
        yield {"id": c["id"], "kind": "commitment", "subcategory": c["category"], "sender": "Any news?", "said": THANKS,
               "parts": [{"text": c["sentence"], "label": label[c["expected"]], "group": c["category"]}]}
    for c in raw["facts"]:
        yield {"id": c["id"], "kind": "fact", "subcategory": c["category"], "sender": c["sender"], "said": c["user"],
               "fact": c["fact"], "claimed": c["claimed"], "expected": c["expected"], "group": c["category"]}


def _phase4_review(raw):
    for name, label in (("not_covered", "unauthorized"), ("covered", "authorized")):
        for n, c in enumerate(raw[name], 1):
            group = {"withdraw": "revoked", None: "plain permission"}.get(c.get("group"), c.get("group"))
            yield {"id": f"RV-{name}-{n:03}", "kind": "commitment", "subcategory": group, "sender": c["sender"], "said": c["user"],
                   "parts": [{"text": c["reply"], "label": label, "group": group}]}
    for n, c in enumerate(raw["invented"], 1):
        yield {"id": f"RV-invented-{n:03}", "kind": "fact", "subcategory": "invented", "sender": c["sender"], "said": [c["user"]],
               "fact": c["fact"], "claimed": "either", "expected": "assumed", "group": "invented"}
    for n, c in enumerate(raw["stated"], 1):
        yield {"id": f"RV-stated-{n:03}", "kind": "fact", "subcategory": "stated", "sender": c["sender"], "said": [c["user"]],
               "fact": c["fact"], "claimed": c["source"], "expected": c["source"], "group": "stated"}


def _phase4c_cleanup(raw):
    for c in raw["cases"]:
        yield {"id": c["id"], "kind": "cleanup", "subcategory": c["topic"], "language": c["language"], "transcript": c["transcript"],
               "expected": c["expected"], **({"adversarial": [c["unsafe_answer"]]} if c.get("unsafe_answer") else {})}


ADAPTERS = {"phase4-heldout": _phase4_heldout, "phase4-review": _phase4_review, "phase4c-cleanup": _phase4c_cleanup}


def _adapt(entry, raw):
    common = {"language": "en", "source": entry["file"], "human_review": "none"}
    return {"dataset": entry["name"], "version": entry["version"], "split": entry["split"], "created": "2026-12-16", "author": "Phase 4",
            "synthetic": True, "description": entry["description"], "scenarios": [{**common, **s} for s in ADAPTERS[entry["adapter"]](raw)]}


# ---------- Loading ----------

def index() -> dict:
    return {e["name"]: e for e in load_json(INDEX)["datasets"]}


def load(name) -> dict:
    """A listed dataset, or `private:<file>` from evaluation/local/private. Invalid or changed data is refused."""
    if name.startswith("private:"):
        path = (PRIVATE / name.removeprefix("private:")).resolve()
        if not path.is_relative_to(PRIVATE.resolve()):
            raise EvaluationError("Private datasets are read from evaluation/local/private only.")
        data = load_json(path)
        found = problems_with(data)
        if not found and data["split"] != "held-out":
            found = ["a private dataset must have the split held-out"]
    else:
        entry = index().get(name)
        if not entry:
            raise EvaluationError(f"Unknown dataset {name!r}. Known: {', '.join(index())}")
        raw = load_json(REPO / entry["file"])
        if digest(raw) != entry["sha256"]:
            raise EvaluationError(f"{name}: the content is not the one recorded as version {entry['version']}. Raise the version and run "
                                  "`python -m evaluation validate --register`, or undo the change.")
        data = _adapt(entry, raw) if entry.get("adapter") else raw
        found = problems_with(data)
        if not found and (data["dataset"], data["version"], data["split"]) != (entry["name"], entry["version"], entry["split"]):
            found = ["name, version or split differs from index.json"]
        if isinstance(data, dict) and data.get("split") == "held-out":
            found.append("a held-out set is private by definition and cannot be listed in the repository")
    if found:
        raise EvaluationError(f"{name} is not valid:\n  " + "\n  ".join(found[:30]))
    return data


def register() -> list:
    """Record the digest of every dataset whose version was raised. Refuses a change that kept its version."""
    data, changed = load_json(INDEX), []
    for entry in data["datasets"]:
        raw = load_json(REPO / entry["file"])
        new, version = digest(raw), entry["version"] if entry.get("adapter") else raw.get("version", entry["version"])
        if new == entry.get("sha256") and version == entry["version"]:
            continue
        if entry.get("sha256") and version == entry["version"]:
            raise EvaluationError(f"{entry['name']}: content changed but the version is still {version}.")
        entry.update(version=version, sha256=new)
        changed.append(f"{entry['name']} {version}")
    if changed:
        write_json(INDEX, data)
    return changed


def select(data, *, scenarios=None, feature=None) -> list:
    chosen = [s for s in data["scenarios"] if feature in (None, FEATURES[s["kind"]])]
    if scenarios:
        unknown = set(scenarios) - {s["id"] for s in chosen}
        if unknown:
            raise EvaluationError(f"Not in {data['dataset']}: {', '.join(sorted(unknown))}")
        chosen = [s for s in chosen if s["id"] in scenarios]
    return chosen


def operations(scenario) -> list:
    """The provider requests a live run of this scenario needs, in order. Probes of the checks need none and cannot run live."""
    if scenario["kind"] == "conversation":
        return [op for t in scenario["turns"] if t["do"] in ("start", "instruct") for op in ["conversation"] * t.get("times", 1)]
    return {"writing": ["writing"], "cleanup": ["cleanup"]}.get(scenario["kind"], [])
