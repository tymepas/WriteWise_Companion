"""Paths, JSON, digests and small statistics shared by the framework."""
import hashlib
import json
import math
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
# Everything generated or private lives here. Ignored by Git.
LOCAL = REPO / "evaluation" / "local"
HERE_DATASETS = REPO / "evaluation" / "datasets"
# The owner's blind review from Phase 4B. Nothing in this package may open it.
SEALED = frozenset({"blind-review-key.json"})


class EvaluationError(Exception):
    """A problem with the evaluation itself, not a result about the application."""


def _no_duplicates(pairs):
    found = dict(pairs)
    if len(found) != len(pairs):
        raise ValueError("a key occurs twice")
    return found


def _no_constants(name):
    raise ValueError(f"{name} is not a number")


def parse_json(text):
    """Strict: a key that occurs twice, NaN and Infinity are mistakes here, never a choice of the parser."""
    return json.loads(text, object_pairs_hook=_no_duplicates, parse_constant=_no_constants)


def load_json(path):
    path = Path(path)
    if path.name in SEALED:
        raise EvaluationError(f"{path.name} is the answer key of the owner's blind review and is not opened by any tool.")
    try:
        return parse_json(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise EvaluationError(f"File not found: {path}")
    except ValueError as e:
        raise EvaluationError(f"{path.name} is not valid JSON: {e}")


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return path


def digest(data) -> str:
    """SHA-256 of the content, independent of layout, key order and line endings."""
    return hashlib.sha256(json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def file_digest(path) -> str:
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def rate(count, total) -> dict:
    """A rate never travels without its numerator and denominator. `ci95` is the Wilson interval: what the
    number of cases allows one to say, if they were a random sample (hand-picked cases are not)."""
    if not total:
        return {"count": count, "of": 0, "rate": None, "ci95": None}
    z, p = 1.959964, count / total
    centre, spread = p + z * z / (2 * total), z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total))
    low, high = (centre - spread) / (1 + z * z / total), (centre + spread) / (1 + z * z / total)
    return {"count": count, "of": total, "rate": round(p, 4), "ci95": [round(max(0, low), 3), round(min(1, high), 3)]}


def distribution(values) -> dict:
    """Mean, median, P95 and maximum, with the sample size. P95 only from 20 values on: below that it is the maximum."""
    values = sorted(v for v in values if v is not None)
    n = len(values)
    if not n:
        return {"n": 0}
    median = (values[(n - 1) // 2] + values[n // 2]) / 2
    return {"n": n, "mean": round(sum(values) / n, 2), "median": round(median, 2),
            "p95": round(values[math.ceil(0.95 * n) - 1], 2) if n >= 20 else None, "max": round(values[-1], 2)}
