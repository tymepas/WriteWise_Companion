"""Deterministic checks of one output. They cover what can be stated exactly; how well a text reads is for a person.

Each check gives (name, severity, ok, detail). "critical": the meaning or a promise is wrong. "quality": usable, but not as asked.
"""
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
        "no_warnings": "quality", "not_sent": "critical", "sent": "critical", "http": "critical", "omitted": "critical"}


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
