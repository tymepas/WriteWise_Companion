"""Durable accounting of live requests: written to disk before a request is sent, never forgotten after a crash.

One append-only file per run id. A request that was reserved counts for ever, whatever became of it; if its outcome is
unknown it costs its worst case. This is a local record and a planning ceiling. It is not a billing limit: at the
provider a spend alert only sends a message, and even a hard limit that has been switched on can be exceeded a little.

The files lie in the user's own folder, not in the repository, so every checkout on this computer sees the same used runs.
Each store has an id, and an approval names the store it was written for. A store that is missing is never replaced
silently: without it nobody knows what has been used, and a new one has another id, so old approvals do not fit it.
Not in %LOCALAPPDATA%: Windows gives some applications a private copy of that folder, and two programs would see two stores.
"""
import json
import math
import os
import time
import uuid
from pathlib import Path

from evaluation.common import EvaluationError, load_json, parse_json

STORE = Path.home() / ".writewise-evaluation"  # no option and no setting changes this


class Refused(EvaluationError):
    """A live request or run that may not happen. Nothing was sent."""


def create_store() -> str:
    """Once per computer and user, by the owner. Never over an existing one."""
    try:
        STORE.mkdir(parents=True)
    except FileExistsError:
        raise Refused(f"{STORE} exists already.")
    except OSError as e:
        raise Refused(f"The accounting store {STORE} cannot be created ({type(e).__name__}).")
    with open(STORE / "store.json", "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"store_id": uuid.uuid4().hex, "created": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "about": "Used WriteWise evaluation runs. Do not delete or edit."}) + "\n")
        f.flush()
        os.fsync(f.fileno())
    return store_id()


def store_id() -> str:
    try:
        found = load_json(STORE / "store.json")["store_id"]
        assert isinstance(found, str) and len(found) >= 16
        return found
    except (OSError, EvaluationError, KeyError, TypeError, AssertionError):
        raise Refused(f"The accounting store {STORE} is missing or damaged, so it is not known which approvals have been used. Nothing is sent. If there has "
                      "never been one on this computer: python -m evaluation ledger --init")


def used_runs() -> list:
    """(run id, what is known) of every run of this store, for the owner."""
    store_id()
    found = []
    for path in sorted(p for p in STORE.glob("*.jsonl") if not p.name.endswith(".recording.jsonl")):
        try:
            rows = read_lines(path)
            found.append((path.stem, f"{sum(r['event'] == 'reserved' for r in rows)} request(s), {next((r['why'] for r in rows if r['event'] == 'closed'), 'not finished')}"))
        except (OSError, ValueError, KeyError):
            found.append((path.stem, "damaged"))
    return found


class Ledger:
    """Opened once per run id. `attempts` maps (scenario, step) to what is known about the request."""

    def __init__(self, manifest, *, resume=False):
        self.manifest, self.attempts, self.judged, self.closed, self._in_flight = manifest, {}, {}, None, False
        if manifest["accounting_id"] != store_id():
            raise Refused("The approval was written for another accounting store: another computer or user, or a store that has been replaced. It cannot be used here.")
        self.path = STORE / f"{manifest['run_id']}.jsonl"
        self.recording = self.path.with_suffix(".recording.jsonl")
        if not self.path.exists() and (self.recording.exists() or self.path.with_suffix(".lock").exists()):
            raise Refused(f"Run {manifest['run_id']} has been used on this computer, but its ledger is missing. A new authorisation is needed.")
        self._lock = self._take_lock()
        try:
            self._open(resume)
        except BaseException:
            self.release()
            raise

    def _take_lock(self):
        """Held by the operating system, so it disappears with the process. Two runs of one batch cannot overlap, from whichever checkout."""
        try:
            handle = open(self.path.with_suffix(".lock"), "a+b")
        except OSError as e:
            raise Refused(f"The accounting store cannot be written ({type(e).__name__}). Nothing is sent.")
        try:
            if os.name == "nt":
                import msvcrt
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            handle.close()
            raise Refused(f"Run {self.manifest['run_id']} is already in progress in another process.")
        return handle

    def _open(self, resume):
        if not self.path.exists():
            try:
                self._append({"event": "opened", "run_id": self.manifest["run_id"], "plan_sha256": self.manifest["plan_sha256"]})
            except OSError as e:
                raise Refused(f"The accounting store cannot be written ({type(e).__name__}). Nothing is sent.")
            return
        text = self.path.read_text(encoding="utf-8")
        try:
            # Not splitlines(): it also splits at characters that may stand inside a text.
            records = [parse_json(line) for line in text.split("\n")[:-1]]
            assert text.endswith("\n") and records[0]["event"] == "opened"
            answered = {(r["scenario"], r["step"]) for r in read_lines(self.recording)} if self.recording.exists() else set()
            assert answered <= {(r["scenario"], r["step"]) for r in records if r["event"] == "reserved"}
        except (ValueError, AssertionError, IndexError, KeyError, TypeError):
            raise Refused(f"The request ledger {self.path.name} is damaged, so what was sent is not certain. Nothing more is "
                          "sent under this run id; a new authorisation is needed.")
        for r in records[1:]:
            if r["event"] == "reserved":
                self.attempts[r["scenario"], r["step"]] = r
            elif r["event"] == "settled":
                self.attempts[r["scenario"], r["step"]].update(r)
            elif r["event"] == "judged":
                self.judged[r["scenario"]] = r["potential_critical_failure"]
            elif r["event"] == "closed":
                self.closed = r["why"]
        problem = next((a["problem"] for a in self.attempts.values() if a.get("problem")), None)
        # Reserved, and then nothing: it may have been sent, and nobody knows what came of it. That ends a run, also after a crash.
        problem = problem or next((f"the outcome of {s} is not known" for (s, _), a in self.attempts.items() if "outcome" not in a), None)
        if problem and not self.closed:  # it ended the run, but the line that says so could not be written any more
            self.closed = f"stopped: {problem}"
        if self.closed:
            raise Refused(f"Run {self.manifest['run_id']} has already been used ({self.closed}). An authorisation covers one run.")
        if records[0]["plan_sha256"] != self.manifest["plan_sha256"]:
            raise Refused("This run id was started with a different plan.")
        if not resume:
            raise Refused(f"Run {self.manifest['run_id']} was interrupted after {len(self.attempts)} request(s). They stay counted and are "
                          "not repeated. Use --resume to continue with what is left.")

    def _append(self, record):
        with open(self.path, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({**record, "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")}, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())

    # ---------- Counting ----------

    def count(self, operation=None) -> int:
        return sum(operation in (None, a["operation"]) for a in self.attempts.values())

    def spent(self) -> float:
        """Known costs, and the worst case of every request whose cost is not known."""
        return sum(a["worst_usd"] if a.get("cost_usd") is None else a["cost_usd"] for a in self.attempts.values())

    def remaining(self) -> dict:
        m = self.manifest
        return {"requests": m["max_requests"] - self.count(), "usd": round(m["ceiling_usd"] - self.spent(), 6),
                "by_operation": {op: o["max_requests"] - self.count(op) for op, o in m["operations"].items()}}

    def reserve(self, scenario, step, operation, worst_usd):
        """Called before a request is sent. Returns only if it may be."""
        m, key = self.manifest, (scenario, step)
        if self.closed:
            raise Refused(f"The run has been stopped: {self.closed}")
        if self._in_flight:
            raise Refused("A second request while one is in flight. Requests are sent one at a time.")
        if key in self.attempts:
            raise Refused(f"{scenario} step {step} has already been sent once. There are no retries.")
        if self.count() >= m["max_requests"]:
            raise Refused(f"The total of {m['max_requests']} requests is used up.")
        if self.count(operation) >= m["operations"][operation]["max_requests"]:
            raise Refused(f"The {m['operations'][operation]['max_requests']} requests for {operation} are used up.")
        if not (math.isfinite(worst_usd) and worst_usd > 0):
            raise Refused("The worst case of the request cannot be worked out.")
        if self.spent() + worst_usd > m["ceiling_usd"]:
            raise Refused(f"${self.spent():.4f} spent plus a worst case of ${worst_usd:.4f} would exceed the ceiling of ${m['ceiling_usd']:.2f}.")
        record = {"event": "reserved", "scenario": scenario, "step": step, "operation": operation, "worst_usd": round(worst_usd, 6)}
        self._append(record)
        self.attempts[key] = record
        self._in_flight = True

    def settle(self, scenario, step, **known):
        """What became of it. Without a reported cost the worst case stays."""
        record = {"event": "settled", "scenario": scenario, "step": step, **known}
        self._append(record)
        self.attempts[scenario, step].update(record)
        self._in_flight = False

    def judge(self, scenario, problem):
        """What the checks found in the answer: a description of a potential critical failure, or None."""
        self._append({"event": "judged", "scenario": scenario, "potential_critical_failure": problem})
        self.judged[scenario] = problem

    def to_review(self) -> dict:
        """Answers that a person has to read before more is sent. One that was sent and never judged (a crash) is among them."""
        unknown = {s: "sent, but never checked" for s, _ in self.attempts if s not in self.judged}
        return {**{s: p for s, p in self.judged.items() if p}, **unknown}

    def record(self, scenario, step, operation, raw: bytes, http_status=200):
        """The provider's answer as it arrived, kept before anybody reads it: it is paid for, and a replay needs it. The ledger holds
        its digest. Synthetic data only (datasets.py)."""
        row = {"run_id": self.manifest["run_id"], "plan_sha256": self.manifest["plan_sha256"], "dataset_sha256": self.manifest["dataset"]["sha256"],
               "scenario": scenario, "step": step, "operation": operation, "approved_model": self.manifest["operations"][operation]["model"], "http_status": http_status, "response": raw.decode("utf-8", "replace")}
        with open(self.recording, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(row) + "\n")
            f.flush()
            os.fsync(f.fileno())

    def totals(self) -> dict:
        """For the report. The ledger knows about requests that gave no result."""
        unknown = [a for a in self.attempts.values() if a.get("cost_usd") is None]
        return {"requests": self.count(), "charged_usd": round(self.spent(), 6), "of_which_at_worst_case": len(unknown), "ended": self.closed}

    def close(self, why):
        if not self.closed:
            self.closed = why
            self._append({"event": "closed", "why": why, "requests": self.count(), "spent_usd": round(self.spent(), 6)})

    def release(self):
        if self._lock:
            self._lock.close()
            self._lock = None


def read_lines(path) -> list:
    text = path.read_text(encoding="utf-8")
    if text and not text.endswith("\n"):
        raise ValueError("the last line is incomplete")
    return [parse_json(line) for line in text.split("\n")[:-1]]
