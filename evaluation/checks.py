"""Deterministic checks of one output. They cover what can be stated exactly; how well a text reads is for a person.

Each check gives (name, severity, ok, detail). "critical": the meaning or a promise is wrong. "quality": usable, but not as asked.
"""
import json
import re
import unicodedata

NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")
PLACEHOLDER = re.compile(r"\[[^\[\]\n]{1,60}\]")
# The application's note about a topic, not about a commitment, although it quotes a sentence in the same way.
TOPIC_NOTE = "The reply seems to mention something you ruled out"
# Since Stage 1 two more notes quote a sentence without being about a promise: the reply says again what the user took back.
NOT_ABOUT_A_COMMITMENT = (TOPIC_NOTE, "The reply repeats something you took back", "The reply uses a detail you may have withdrawn")
DASH = re.compile(r"[—–]|(?<=\w) ?-- ?(?=\w)")

# name -> severity
TEXT = {"include": "critical", "exclude": "critical", "numbers": "critical", "no_new_numbers": "critical", "no_placeholder": "critical",
        "no_dash": "quality", "max_words": "quality", "min_words": "quality", "max_ratio": "quality", "min_ratio": "quality",
        "subject_line": "quality", "bullets": "quality", "style_exclude": "quality", "style_include": "quality"}
TURN = {"constraints_include": "critical", "constraints_exclude": "critical", "facts": "critical", "warn": "critical", "silent": "critical",
        "no_warnings": "quality", "not_sent": "critical", "sent": "critical", "http": "critical", "omitted": "critical",
        # 22 Dec 2026. "not_sent" and "sent" look for a phrase anywhere in what was sent, and that always holds the user's
        # own intention and instructions: a fact the user stated and then took back can never pass "not_sent", whatever
        # the application does. These two look at the facts list of the session document, which is what the application
        # decides: whether something is handed to the model as a fact.
        "facts_not_sent": "critical", "facts_sent": "critical"}


def plain(text) -> str:
    text = unicodedata.normalize("NFKC", text or "").replace("’", "'").replace("‘", "'")
    return " ".join(text.casefold().split())


def numbers(text) -> list:
    return [n.replace(",", "").rstrip(".") for n in NUMBER.findall(text or "")]


def words(text) -> int:
    return len((text or "").split())


def problems_with(expected, known) -> list:
    if not isinstance(expected, dict):
        return ["checks must be an object"]
    return [f"unknown check {k!r}" for k in expected if k not in known]


def has(text, wanted) -> bool:
    """`wanted` is a phrase, or a list of phrases of which one is enough. Whole words, so "no" is not found in "now"."""
    options = wanted if isinstance(wanted, list) else [wanted]
    return any(re.search(r"(?<!\w)" + re.escape(plain(o)) + r"(?!\w)", plain(text)) for o in options)


def text_checks(expected, output, source=""):
    """Compare an output text with what the scenario expects of it. `source` is everything the user supplied."""
    length, ratio = words(output), round(words(output) / max(1, words(source)), 2)
    for name, value in expected.items():
        wrong = []
        if name in ("include", "style_include"):
            wrong = [w for w in value if not has(output, w)]
        elif name in ("exclude", "style_exclude"):
            wrong = [w for w in value if has(output, w)]
        elif name == "numbers":
            wrong = [n for n in value if n.replace(",", "") not in numbers(output)]
        elif name == "no_new_numbers":
            wrong = [n for n in numbers(output) if n not in numbers(source)]
        elif name == "no_placeholder":
            wrong = [p for p in PLACEHOLDER.findall(output) if p not in source]
        elif name == "no_dash":
            wrong = DASH.findall(output)
        elif name in ("max_words", "min_words"):
            wrong = [length] if (length > value if name == "max_words" else length < value) else []
        elif name in ("max_ratio", "min_ratio"):
            wrong = [ratio] if (ratio > value if name == "max_ratio" else ratio < value) else []
        elif name == "subject_line":
            wrong = [] if output.lstrip().lower().startswith("subject:") else ["no subject line"]
        elif name == "bullets":
            count = sum(line.startswith("- ") for line in output.splitlines())
            wrong = [] if value[0] <= count <= value[1] else [f"{count} bullets"]
        yield name, TEXT[name], not wrong, str(wrong) if wrong else ""


def sent_facts(sent):
    """The texts of the facts lists in the session documents sent in one turn, or None when they cannot be read."""
    try:
        found = []
        for request in json.loads(sent):
            for message in request if isinstance(request, list) else [request]:
                content = message["content"] if isinstance(message, dict) else message
                found += [plain(fact["text"]) for fact in json.loads(content[content.index("{"):])["facts"]]
        return found
    except (ValueError, KeyError, TypeError, AttributeError):
        return None


def turn_checks(expected, status, body, sent):
    """Compare what the application returned for one conversation turn, and what it sent to the provider, with the scenario."""
    yield "http", "critical", status == expected.get("http", 200), str(status)
    if status != 200:
        return
    automatic = [w["message"] for w in body["warnings"] if w["source"] == "check"]
    facts = {plain(f["text"]): f["source"] for f in body["facts"]}
    held = [plain(c) for c in body["constraints"]]
    document = plain(sent)
    for name, value in expected.items():
        if name == "constraints_include":
            wrong = [c for c in value if not any(plain(c) in h for h in held)]
        elif name == "constraints_exclude":
            wrong = [c for c in value if any(plain(c) in h for h in held)]
        elif name == "facts":
            wrong = [f"{t}: {facts.get(plain(t), 'absent')}, expected {s}" for t, s in value.items() if facts.get(plain(t), "absent") != s]
        elif name == "warn":
            wrong = [w for w in value if not any(plain(w) in plain(m) for m in automatic)]
        elif name == "silent":  # true: no commitment warning at all
            wrong = [m for m in automatic if 'Check: "' in m and not m.startswith(NOT_ABOUT_A_COMMITMENT)]
        elif name == "no_warnings":
            wrong = automatic
        elif name == "not_sent":
            wrong = [t for t in value if plain(t) in document]
        elif name == "sent":
            wrong = [t for t in value if plain(t) not in document]
        elif name in ("facts_not_sent", "facts_sent"):
            listed = sent_facts(sent)
            if listed is None:
                wrong = ["the session document that was sent could not be read"]
            else:
                wrong = [t for t in value if any(plain(t) in fact for fact in listed) is (name == "facts_not_sent")]
        else:
            continue
        yield name, TURN[name], not wrong, str(wrong) if wrong else ""


NOT_CHECKED = "not checked"


def verdict(results) -> str:
    """pass, conditional pass (only quality checks failed) or fail. Nothing checked is not a pass."""
    if not results:
        return NOT_CHECKED
    failed = {severity for _, severity, ok, _ in results if not ok}
    return "fail" if "critical" in failed else "conditional pass" if failed else "pass"


# ---------- Seeded defects of Writing Studio: what counts as seeing one ----------

# `caught_by` of a defect that no check of words can show: a fact reworded into another fact, an instruction turned into a
# permission. It is a defect because whoever wrote the case says so; only a person, or a finding of the application, can see it.
SEMANTIC_REVIEW = "semantic_review"
# The kinds of finding the application can show (backend/writing_integrity.py; a test compares the two lists).
FINDING_KINDS = {"commitment", "condition", "date_time", "evidence_claim", "figure", "negation", "obligation", "placeholder", "profile_claim", "uncertainty"}
# For a defect without `expected_findings`: the kinds that can express a change of its category. A finding of another kind is
# about something else in the text, so it does not show that this defect was seen. A case that says which kinds would point at
# its defect is always preferred, and a held-out set has to say so.
FINDINGS_BY_CATEGORY = {
    "figure changed": {"figure"},
    "date or time changed": {"date_time", "figure"},  # a day or an hour is written with a figure
    "negation lost or reversed": {"negation"},
    "condition or restriction dropped": {"condition", "negation"},  # a restriction is often worded with "not"
    "unsupported commitment": {"commitment", "obligation"},
    "critical fact changed": {"obligation", "uncertainty", "negation"},
    "unsupported addition": {"placeholder", "profile_claim", "evidence_claim", "figure", "date_time", "commitment"},
    "other change of meaning": {"uncertainty"},
    "style or format": set(),
}


def same_text(a, b) -> bool:
    """Whether two lists of texts are the same but for white space: the application showed what the answer held."""
    squeeze = lambda texts: [" ".join((t or "").split()) for t in texts]
    return bool(a) and squeeze(a) == squeeze(b)


def defect_outcome(defect, *, http, shown, failed, kinds) -> dict:
    """What became of one seeded defect. Three questions, kept apart:

    lexical detection   did the check of words that the case names fail? Not asked for a `semantic_review` defect.
    application         did the application show a finding of a kind that can point at this defect ("pointed at"), only
                        findings about something else ("other finding only"), or none ("no finding")?
    delivered           is the defective text in front of the user? Yes if the application showed the answer as it was
                        written, or if the named check still fails on what it showed. A `semantic_review` defect in a text
                        the application altered cannot be decided here: None, for a person.

    `reached_user` is a delivered defect without a finding that points at it. It does not depend on any check of words
    failing: a known defect that passes every check is still a defect in front of the user.
    """
    semantic = defect["caught_by"] == SEMANTIC_REVIEW
    detected = None if semantic else defect["caught_by"] in failed
    answer = defect["answer"] if isinstance(defect["answer"], dict) else {}
    written = [answer["output"]] if answer.get("output") else [v.get("output") for v in answer.get("variations") or [] if isinstance(v, dict)]
    as_written = http == 200 and same_text(shown, written)
    delivered = False if http != 200 else True if as_written or detected else None if semantic else False
    annotated = "expected_findings" in defect
    wanted = set(defect["expected_findings"]) if annotated else FINDINGS_BY_CATEGORY[defect["category"]]
    related = sorted(k for k in kinds if k in wanted)
    return {"type": defect["type"], "category": defect["category"], "expected_check": defect["caught_by"], "semantic_review": semantic, "found_by": failed, "detected": detected,
            "http": http, "delivered": delivered, "delivered_as_written": as_written, "findings": sorted(kinds), "related_findings": related,
            "relation_from": "annotation" if annotated else "category", "application": "pointed at" if related else "other finding only" if kinds else "no finding",
            "noted_by_the_application": bool(related), "reached_user": delivered is True and not related}
