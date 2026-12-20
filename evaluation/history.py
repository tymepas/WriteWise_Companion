"""Recorded evaluations of earlier phases: read, never changed, and replayed through the current application.

What a replay can show depends on what was recorded and on what has changed since, so every record gets one of these labels:

exact          the model's raw answer is recorded and the code that handles it is byte for byte the evaluated code
reprocessed    the raw answer is recorded; the application has changed since
reconstructed  only the application's result was recorded, so the model's answer is rebuilt from it. What the old application had
               removed or relabelled is lost. This is a counterfactual, not what the model said
not replayable no text to replay, for instance a transcription without its audio

Whatever the label, an old answer was given to an old prompt. It does not say how the model would answer today.
"""
import hashlib
from collections import Counter

from evaluation.common import HERE_DATASETS, REPO, digest, load_json
from evaluation.runner import CLEANUP, TURN, UNDERSTANDING

DOCS = REPO / "docs"
CLEANUP_FILES = ("transcript_cleanup.py", "transcript_safety.py", "dictation.py")
CONVERSATION_FILES = ("conversation_studio.py", "conversation_instructions.py", "conversation_authority.py", "conversation_commitments.py", "conversation_facts.py")
EXPECTATIONS = HERE_DATASETS / "replay-expectations.json"
# What the reliability stages 1 to 5 changed in a replay, in a file of its own: the file above is the record of
# 16 Dec 2026 and stays as it was written. An entry here is read first; one that no longer fits falls back to the first file.
LATER_EXPECTATIONS = HERE_DATASETS / "replay-expectations-stages-1-5.json"


def _number(value):
    return int(value) if isinstance(value, str) and value.isdigit() else value


def _record(batch, r, *, provider, operation, request=None, raw=None, response=None, verdict=None, latency=None, usage=None, cost=None, missing=(), hashes=None, scenario=None):
    usage = usage or r
    return {"id": f"{batch}/{scenario or r['scenario']}", "batch": batch, "operation": operation, "provider": provider[0], "model": provider[1], "request": request,
            "raw_answer": raw, "app_response": response, "verdict": verdict, "latency_ms": latency if latency is not None else _number(r.get("latency_ms")),
            "input_tokens": _number(usage.get("input_tokens")), "cached_tokens": _number(usage.get("cached_tokens")), "output_tokens": _number(usage.get("output_tokens")),
            "reasoning_tokens": _number(usage.get("reasoning_tokens")), "cost_usd": cost if cost is not None else r.get("estimated_cost_usd"), "missing": list(missing), "hashes": hashes or {}}


NO_RAW = "the model's raw answer was not recorded"


def _build_day(batch, data):
    """Claude, 15 December 2026. The requests were not recorded: only instructions and results."""
    for r in data["results"]:
        call = r["call"]
        latency = call.get("latency_s") or call.get("provider_latency_s")
        yield _record(batch, r, scenario=f"step-{r['step']}", provider=("Anthropic", call["model"]), operation="conversation", response=r["response"], latency=int(latency * 1000),
                      usage={"input_tokens": call["input_tokens"], "output_tokens": call["output_tokens"], "cached_tokens": call["cache_read"]}, cost=call["cost_usd"],
                      verdict=None, missing=["the request was not recorded", NO_RAW, "no verdict per request in the file"])


def _stage_a(batch, data):
    for r in data["requests"]:
        speech = r["kind"] == "transcription"
        yield _record(batch, r, scenario=f"request-{r['request']}", provider=("OpenAI", "gpt-transcribe") if speech else ("Anthropic", "claude-fable-5-2"),
                      operation="transcription" if speech else "cleanup", verdict=r.get("result"), usage=r.get("provider_usage") or {}, latency=int(1000 * r["latency_seconds"]["provider_call"]) if isinstance(r.get("latency_seconds"), dict) and "provider_call" in r["latency_seconds"] else None,
                      response={"transcript": r["raw_transcript"]} if speech and r.get("raw_transcript") else None,
                      missing=["the audio was not kept"] if speech else [NO_RAW, "replayed as a fixed example in the frontend tests (frontend/e2e/stage-a-live.json)"])


def _stage_b(batch, data):
    for r in data["scenarios"]:
        yield _record(batch, r, scenario=r["id"], provider=("OpenAI", "gpt-transcribe"), operation="transcription", verdict=r.get("result"), response={"transcript": r["transcript"]} if r.get("transcript") else None,
                      missing=["the audio was not kept"])
    for r in data["request_log"]:
        if r["kind"] == "cleanup":
            yield _record(batch, r, scenario=r["id"], provider=("Anthropic", "claude-fable-5-2"), operation="cleanup", verdict=r.get("result"),
                          latency=int(1000 * r["provider_latency_seconds"]) if r.get("provider_latency_seconds") else None, missing=[NO_RAW, "only a summary of the result was recorded"])


def _migration(batch, data):
    for r in data["requests"]:
        yield _record(batch, r, provider=("OpenAI", r["provider_model"]), operation=r["feature"], request=r["app_request"], response=r["app_response"],
                      verdict=r["evaluation"]["verdict"], latency=r["provider_latency_ms"], missing=[NO_RAW])


def _phase_4b(batch, data):
    seen = Counter()
    for r in data["requests"]:
        seen[r["scenario"], r["code"]] += 1
        n = seen[r["scenario"], r["code"]]
        yield _record(batch, r, scenario=f"{r['scenario']}-{r['code']}" + (f"-{n}" if n > 1 else ""), provider=("OpenAI", r["provider_model"]), operation="conversation", request=r["app_request"],
                      response=r["app_response"], verdict=r["evaluation"]["verdict"], missing=[NO_RAW], hashes=data["configuration"]["code_under_test"]["current"]["uncommitted_files_sha256_prefix"])


def _phase_4c(batch, data):
    seen = Counter()
    for r in data["requests"]:
        seen[r["scenario"]] += 1
        yield _record(batch, r, scenario=r["scenario"] + (f"-{seen[r['scenario']]}" if seen[r["scenario"]] > 1 else ""), provider=("OpenAI", r["provider_model"]), operation="cleanup",
                      request={"transcript": r["transcript"]}, raw=r["raw_model_answer"], response=r["app_response"], verdict=r["evaluation"]["overall"],
                      hashes=data["configuration"]["code_under_test"]["uncommitted_files_sha256_prefix"])


def _phase_4e(batch, data):
    for r in data["requests"]:
        e = r["evaluation"]
        yield _record(batch, r, provider=("OpenAI", r["provider_model"]), operation=r["operation"], request=r["app_request"], raw=r["raw_model_answer"], response=r["app_response"],
                      verdict=e.get("overall") or e, hashes=data["configuration"]["code_under_test"]["uncommitted_files_sha256_prefix"])


SOURCES = {
    "build-day-1": ("live-validation/2026-12-15-batch-1.json", _build_day), "build-day-2": ("live-validation/2026-12-15-batch-2.json", _build_day),
    "dictation-a": ("dictation-evaluation/stage-a-results-2026-12-16.json", _stage_a), "dictation-b": ("dictation-evaluation/stage-b-results-2026-12-16.json", _stage_b),
    "migration": ("openai-migration-evaluation/phase-3-6-results-2026-12-16.json", _migration), "phase-4b": ("phase-4-evaluation/phase-4-results-2026-12-16.json", _phase_4b),
    "phase-4c": ("dictation-evaluation/phase-4c-results-2026-12-16.json", _phase_4c), "phase-4e": ("phase-4-evaluation/integrated-results-2026-12-16.json", _phase_4e),
}


def _same_code(record, backend) -> bool:
    """Only when every file that handles the answer was recorded with a digest and still has it."""
    files = CLEANUP_FILES if record["operation"] == "cleanup" else CONVERSATION_FILES
    recorded = {k.removeprefix("backend/"): v for k, v in record["hashes"].items()}
    return all(f in recorded and hashlib.sha256((backend / f).read_bytes()).hexdigest().startswith(recorded[f]) for f in files)


def records(batches=None, backend=REPO / "backend") -> list:
    found = []
    for batch in batches or SOURCES:
        if batch not in SOURCES:
            from evaluation.common import EvaluationError
            raise EvaluationError(f"Unknown evidence {batch!r}. Known: {', '.join(SOURCES)}")
        file, read = SOURCES[batch]
        for r in read(batch, load_json(DOCS / file)):
            r["file"] = f"docs/{file}"
            r["replay"] = "not replayable" if not (r["request"] and r["app_response"]) else "reconstructed" if r["raw_answer"] is None else "exact" if _same_code(r, backend) else "reprocessed"
            found.append(r)
    return found


def inventory(found) -> dict:
    """What exists and what is missing, per batch."""
    table = {}
    for batch in dict.fromkeys(r["batch"] for r in found):
        rows = [r for r in found if r["batch"] == batch]
        known = lambda k: [r[k] for r in rows if r[k] is not None]
        table[batch] = {"file": rows[0]["file"], "records": len(rows), "by_model": dict(Counter(f"{r['provider']} {r['model']} ({r['operation']})" for r in rows)),
                        "verdicts": dict(Counter(str(r["verdict"]) if len(str(r["verdict"])) < 25 else "see file" for r in rows)), "replay": dict(Counter(r["replay"] for r in rows)),
                        "latency_recorded": len(known("latency_ms")), "tokens_recorded": len(known("input_tokens")), "cost_usd": round(sum(known("cost_usd")), 6) if known("cost_usd") else None,
                        "missing": sorted({m for r in rows for m in r["missing"]})}
    return table


# ---------- Replay ----------

def rebuilt_answer(record):
    """The model's answer as far as the application's result still shows it."""
    a = record["app_response"]
    if record["operation"] == "cleanup":
        return {"cleaned_transcript": a["cleaned_transcript"], "review_notes": a["review_notes"],
                "possible_corrections": [{"original": c["original"], "proposed": c["proposed"], "reason": c["reason"], "category": c.get("category", "other")} for c in a["possible_corrections"]]}
    answer = {"reply": a["reply"], "commentary": a["commentary"] or "", "clarifying_question": a["clarifying_question"] or "", "constraints": a["constraints"], "ledger_changes": a["ledger_changes"],
              "facts": [{**f, "source": "user" if f["source"] == "assumed" else f["source"]} for f in a["facts"]], "warnings": [w["message"] for w in a["warnings"] if w["source"] == "model"], "suggestions": a["suggestions"]}
    if a["turn_type"] == "initial":
        answer["understanding"] = a["understanding"] or UNDERSTANDING
    return answer


# Fields the response has gained since some of the evidence was recorded. Only these, only where the record lacks them, and
# `also_removes` only while it is empty. Any other new field counts as a difference.
NEW_FIELDS = {"constraint_kinds": "Phase 4A"}
NEW_ITEM_FIELDS = {"possible_corrections": {"id": "Phase 4C", "category": "Phase 4C", "anchors": "Phase 4C", "also_removes": "Phase 4C.2"}}


def _comparable(name, old, new):
    """The new list without the known new fields of its items."""
    allowed = NEW_ITEM_FIELDS.get(name)
    if not allowed or not isinstance(old, list) or not isinstance(new, list) or not any(isinstance(x, dict) for x in old):
        return new
    known = set().union(*(x for x in old if isinstance(x, dict)))
    return [{k: v for k, v in x.items() if k in known or k not in allowed or k == "also_removes" and v} for x in new]


def differences(old, new) -> dict:
    """Field by field, what the application shows now and did not then, and the other way round."""
    found = {}
    for k in sorted(set(old) | set(new)):
        before, after = old.get(k), _comparable(k, old.get(k), new.get(k))
        if before == after or k not in old and k in NEW_FIELDS:
            continue
        if isinstance(before, list) and isinstance(after, list):
            keys = {digest(x): x for x in before + after}
            b, a = {digest(x) for x in before}, {digest(x) for x in after}
            if b != a:
                found[k] = {"gone": [keys[d] for d in keys if d in b - a], "new": [keys[d] for d in keys if d in a - b]}
        else:
            found[k] = {"before": before, "now": after}
    return found


async def replay(runner, found) -> list:
    """Sends each recorded request again and answers it with the recorded answer. Nothing is generated."""
    expected, results = load_json(EXPECTATIONS)["records"] if EXPECTATIONS.exists() else {}, []
    later = load_json(LATER_EXPECTATIONS)["records"] if LATER_EXPECTATIONS.exists() else {}
    for r in found:
        row = {k: r[k] for k in ("id", "batch", "operation", "provider", "model", "replay", "verdict")}
        if r["replay"] == "not replayable":
            results.append({**row, "status": "not run", "why": "; ".join(r["missing"])})
            continue
        runner.recordings[r["id"], 1] = [r["raw_answer"] or rebuilt_answer(r)]
        c = await runner.call(r["id"], 1, r["operation"], CLEANUP if r["operation"] == "cleanup" else TURN, r["request"])
        diff = differences(r["app_response"], c["response"]) if c["http"] == 200 else {"http": {"before": 200, "now": c["http"]}}
        # Bound to the exact difference: an entry counts only while the replay shows precisely what it describes.
        known = next((e for e in (later.get(r["id"]), expected.get(r["id"])) if e and diff and e.get("diff_sha256") == digest(diff)), {})
        outcome = "same result" if not diff else known["classification"] if known else "unexpected difference"
        results.append({**row, "status": "run", "outcome": outcome, "why": known.get("why") if diff else None, "differences": diff, "diff_sha256": digest(diff) if diff else None,
                        "application_ms": c["application_ms"], "reply_words": len((c["response"].get("reply") or "").split()) or None,
                        "commitment_warnings": sum('Check: "' in w["message"] for w in c["response"].get("warnings", []))})
    return results


def growth(found) -> dict:
    """Length from one recorded draft to the next. The 20% tolerance is the one of Phase 4: it applies where the user had asked for a short reply
    and the new instruction asks for no addition, not to every reply. The instructions count too: the old application did not always record the wish."""
    rows = []
    for r in found:
        request, response = r["request"] or {}, r["app_response"] or {}
        if r["operation"] != "conversation" or not request.get("current_draft") or not response.get("reply"):
            continue
        before, after = len(request["current_draft"].split()), len(response["reply"].split())
        rows.append({"id": r["id"], "instruction": request["instruction"], "words": [before, after], "growth_percent": round(100 * (after / before - 1)),
                     "short_was_asked": any(w in c.lower() for c in (*request.get("constraints", []), *(t["instruction"] for t in request.get("history", []))) for w in ("short", "concise"))})
    return {"turns": len(rows), "rows": rows, "over_20_percent_where_short_was_asked": [x["id"] for x in rows if x["short_was_asked"] and x["growth_percent"] > 20]}
