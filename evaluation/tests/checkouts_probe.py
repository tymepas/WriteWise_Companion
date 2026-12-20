"""Two checkouts of this repository on one computer, simulated with fake providers. Run by conftest.py in a process of its own, before the
tests seal theirs. The real commands run in child processes, from two copied folders that share one accounting store in a
temporary place. Nothing here knows the real store, a real key or the provider's address, and the approvals it writes are
for these copies only.

    checkouts_probe.py                      all situations, one JSON object
    checkouts_probe.py child STORE FAULT .. one command inside a copy
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[2]
DEFECTS = {"W5-07": "amount changed", "W5-01": "negation reversed", "W5-19": "restriction dropped"}


# ---------- Inside a copy ----------

def child(store, fault, argv):
    sys.path.insert(0, str(Path.cwd()))
    import dotenv
    import httpx2

    from evaluation import accounting, checks, cli, datasets, network
    accounting.STORE, network.LIVE_HOST = Path(store), "provider.invalid"
    dotenv.dotenv_values = lambda path: {"OPENAI_API_KEY": "fake-key-of-a-test", "OPENAI_MODEL": "gpt-other" if fault == "other model configured" else "gpt-5.6-terra"}
    sent, cases = [], [s for s in datasets.load("writing-dev")["scenarios"]]

    class Provider(httpx2.AsyncBaseTransport):
        async def handle_async_request(self, request):
            body = json.loads(await request.aread())
            s = max((s for s in cases if s["request"]["input"] in body["input"]), key=lambda s: len(s["request"]["input"]))
            if s["id"] == "W5-19" and "bullet points" in body["input"]:  # W5-20 asks for the same text in another form
                s = next(x for x in cases if x["id"] == "W5-20")
            sent.append(s["id"])
            if fault == f"crash at {len(sent)}":
                print(json.dumps({"sent": sent}), flush=True)
                os._exit(9)
            if fault == "wait" and len(sent) == 1:
                Path(store, "waiting").write_text("x", encoding="utf-8")
                while not Path(store, "go").exists():
                    time.sleep(0.05)
            answer = s["answers"][0]
            if fault == f"damaged {s['id']}":
                answer = next(d["answer"] for d in s["defects"] if d["type"] == DEFECTS[s["id"]])
            if fault.startswith("first ") and len(sent) <= int(fault.split()[1]):  # so many answers with a critical fault
                answer = next(d["answer"] for d in s["defects"] if checks.TEXT[d["caught_by"]] == "critical")
            if fault == f"style {s['id']}":
                answer = {**answer, "output": answer["output"] + " — " + "word " * 250}
            if fault == f"refused {s['id']}":  # what OpenAI answered to W5-04 in batch 1B
                return httpx2.Response(400, json={"error": {"message": "Invalid prompt: your prompt was flagged as potentially violating our usage policy.", "type": "invalid_request_error", "param": None, "code": "invalid_prompt"}})
            out = 0 if fault == "zero usage" else 6000 if fault.startswith("longest answers") else 900
            usage = None if fault == "no usage" else {"input_tokens": 1100, "output_tokens": out, "total_tokens": 2000, "input_tokens_details": {"cached_tokens": 0}, "output_tokens_details": {"reasoning_tokens": out // 2}}
            return httpx2.Response(503 if fault == "provider down" else 200, json={
                "id": "r", "object": "response", "created_at": 0, "model": "gpt-other" if fault == "other model answers" else body["model"], "status": "completed", "parallel_tool_calls": False, "tool_choice": "auto", "tools": [],
                "service_tier": {"priority at the third": "priority" if len(sent) == 3 else "default", "priority": "priority", "ledger full after priority": "priority", "tier not named": None, "tier auto": "auto", "longest answers, tier not named": None, "longest answers, priority at the second": "priority" if len(sent) == 2 else "default"}.get(fault, "default"), "usage": usage,
                "output": [{"id": "m", "type": "message", "role": "assistant", "status": "completed", "content": [{"type": "output_text", "annotations": [], "text": json.dumps(answer)}]}]})
    lost = {"ledger full after priority": ("closed",), "ledger full after sending": ("settled", "judged", "closed")}.get(fault, ())
    append = accounting.Ledger._append

    def faulty(self, record):
        if record["event"] in lost:
            raise OSError("disk full")
        if record["event"] == "judged" and fault == "crash before judging":  # the answer is known, and nobody has looked at it
            os._exit(9)
        append(self, record)
        if record["event"] == "judged" and fault == f"crash after {len(sent)}":  # between two requests
            print(json.dumps({"sent": sent}), flush=True)
            os._exit(9)
    accounting.Ledger._append = faulty
    prepare = network.prepare_live

    def prepare_and_replace():
        prepare()
        httpx2.AsyncHTTPTransport = lambda **kwargs: Provider()
    network.prepare_live = prepare_and_replace
    code = cli.main(argv)
    print(json.dumps({"sent": sent, "escapes": list(network.escapes)}))
    return code


# ---------- Outside ----------

REQUEST_ROOM = 8000  # bytes; the longest Writing Studio request of writing-dev has about 6,700 today


class Checkout:
    def __init__(self, root, store):
        self.root, self.store = root, store
        skip = shutil.ignore_patterns("local", "__pycache__", ".env", "tests", ".pytest_cache", "blind-review-key.json")
        for name in ("evaluation", "backend"):
            shutil.copytree(REPO / name, root / name, ignore=skip)
        for name in ("reliability_heldout.json", "reliability_review.json"):
            (root / "backend" / "tests").mkdir(exist_ok=True)

    def start(self, *argv, fault="-", store=None):
        # Without the settings of whoever runs the tests: the backend's tests load some, and the environment goes before backend/.env.
        env = {**{k: v for k, v in os.environ.items() if not k.upper().startswith("OPENAI_")}, "PYTHONUTF8": "1"}
        return subprocess.Popen([sys.executable, str(HERE), "child", str(store or self.store), fault, *map(str, argv)], cwd=self.root, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")

    def run(self, *argv, **kwargs):
        process = self.start(*argv, **kwargs)
        out, err = process.communicate(timeout=120)
        last = out.strip().splitlines()[-1] if out.strip() else "{}"
        return {"exit": process.returncode, "error": err.strip()[-600:], **(json.loads(last) if last.startswith('{"sent"') else {})}

    def approve(self, plan, name, run_id=None, store=None, ceiling=None):
        """What the owner would do, with the same commands."""
        source = self.root / "evaluation" / "plans" / plan
        data = json.loads(source.read_text(encoding="utf-8"))
        # The plans of 17 December 2026 allow the request size of the prompts of that day (5,500 bytes in batch 1A). The Writing Studio
        # prompts have grown since (reliability stage 4), so this probe runs a copy of the plan with room for today's requests. The
        # tracked plan stays as it was approved; what is probed here is the ledger and the approvals, not that size.
        writing = data["operations"].get("writing", {})
        grown = writing.get("max_request_bytes", REQUEST_ROOM) < REQUEST_ROOM
        if grown:
            writing["max_request_bytes"] = REQUEST_ROOM
        if run_id:
            data["run_id"] = run_id
            data["ceiling_usd"] = ceiling or data["ceiling_usd"]
        if run_id or grown:
            source = self.root / f"plan-{run_id or Path(name).stem}.json"
            source.write_text(json.dumps(data), encoding="utf-8")
        form = self.root / "evaluation" / "local" / name
        made = self.run("plan", source, "--write", form, store=store)
        if made["exit"]:
            return made
        data = json.loads(form.read_text(encoding="utf-8"))
        data["approval"] = {"approved": True, "approved_by": "a test", "expires_at": "2099-01-01T00:00:00+00:00", "plan_sha256": data["plan_sha256"]}
        form.write_text(json.dumps(data), encoding="utf-8")
        return form

    def live(self, form, *more, out="result.json", **kwargs):
        run_id = json.loads(Path(form).read_text(encoding="utf-8"))["run_id"]
        r = self.run("run", "--mode", "live", "--dataset", "writing-dev", "--authorization", form, "--confirm", run_id, "--out", self.root / out, *more, **kwargs)
        path = self.root / out
        if path.exists():
            result = json.loads(path.read_text(encoding="utf-8"))
            r["report"] = {"statuses": {x["id"]: x["status"] for x in result["results"]}, "ledger": result["ledger"], "to_review": result["potential_critical_failures"], "ended_early": result["ended_early"],
                           "tiers": result["summary"]["performance"]["service_tiers_answered"], "cost": result["summary"]["performance"]["estimated_cost_usd"]}
            path.unlink()
        return r


def main():
    found = {}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        root = Path(folder)
        store = root / "shared-store"
        a, b = Checkout(root / "a", store), Checkout(root / "b", store)
        found["no store"] = a.approve("phase-5-writing-1a.json", "x.json")
        found["init"] = a.run("ledger", "--init")
        found["init again, other checkout"] = b.run("ledger", "--init")
        form = a.approve("phase-5-writing-1a.json", "1a.json")
        copied = b.root / "evaluation" / "local" / "a-copy-under-another-name.json"
        copied.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(form, copied)
        found["1a in a"] = a.live(form)
        found["1a again in a"] = a.live(form)
        found["1a again in b"] = b.live(copied, out="elsewhere.json")
        found["1a again in b, resumed"] = b.live(copied, "--resume")
        # The approval of 1A does not carry 1B, and 1B has its own count.
        ids = json.loads((a.root / "evaluation/plans/phase-5-writing-1b.json").read_text(encoding="utf-8"))["scenarios"]
        found["1b with the approval of 1a"] = b.live(copied, *[x for i in ids for x in ("--scenario", i)])
        second = b.approve("phase-5-writing-1b.json", "1b.json")
        shutil.copy(second, a.root / "evaluation" / "local" / "1b.json")
        found["1b in a, crash after the fifth"] = a.live(a.root / "evaluation/local/1b.json", fault="crash after 5")
        found["1b in b, not resumed"] = b.live(second)
        found["1b in b, resumed"] = b.live(second, "--resume")
        found["1b in a afterwards"] = a.live(a.root / "evaluation/local/1b.json", "--resume")
        # A request was sent and nothing more is known of it: by a crash, or because the ledger could not be written.
        for n, fault in enumerate(("crash at 5", "ledger full after sending")):
            lost = a.approve("phase-5-writing-1b.json", f"lost-{n}.json", run_id=f"test-lost-{n}")
            shutil.copy(lost, b.root / "evaluation" / "local" / f"lost-{n}.json")
            found[f"1b, {fault}"] = a.live(lost, fault=fault)
            found[f"1b, {fault}, resumed in b"] = b.live(b.root / f"evaluation/local/lost-{n}.json", "--resume")
            found[f"1b, {fault}, reserved"] = sum('"reserved"' in line for line in (store / f"test-lost-{n}.jsonl").read_text(encoding="utf-8").splitlines())
        # The ceiling first proposed for 1A against the one that replaced it, with the longest answers possible.
        small = a.approve("phase-5-writing-1a.json", "small.json", run_id="test-small-ceiling", ceiling=0.27)
        found["longest answers, ceiling of 0.27"] = a.live(small, fault="longest answers")
        # Two checkouts at the same moment.
        both = a.approve("phase-5-writing-1a.json", "both.json", run_id="test-at-once")
        shutil.copy(both, b.root / "evaluation" / "local" / "both.json")
        first = a.start("run", "--mode", "live", "--dataset", "writing-dev", "--authorization", both, "--confirm", "test-at-once", "--out", a.root / "both-result.json", fault="wait")
        for _ in range(600):
            if (store / "waiting").exists() or first.poll() is not None:
                break
            time.sleep(0.05)
        found["at once, in b"] = b.live(b.root / "evaluation/local/both.json", "--resume")
        (store / "go").write_text("x", encoding="utf-8")
        first.communicate(timeout=120)
        found["at once, in a"] = {"exit": first.returncode}
        # Stop conditions, each with an approval of its own.
        for n, fault in enumerate(("damaged W5-01", "damaged W5-07", "damaged W5-19", "style W5-01", "priority", "provider down", "no usage", "zero usage", "crash at 2", "crash before judging", "other model configured",
                                   "tier not named", "tier auto", "longest answers", "longest answers, tier not named", "longest answers, priority at the second", "ledger full after priority", "other model answers")):
            own = a.approve("phase-5-writing-1a.json", f"stop-{n}.json", run_id=f"test-stop-{n}")
            found[fault] = a.live(own, fault=fault)
            if fault == "crash at 2":
                found["after the crash, resumed"] = a.live(own, "--resume")
            if fault == "crash before judging":
                found["unread, resumed"] = a.live(own, "--resume")
            if fault == "ledger full after priority":
                found["after the full ledger, resumed"] = b.live(own, "--resume")
            if fault == "other model answers":
                found["its replay"] = a.run("run", "--mode", "replay", "--dataset", "writing-dev", "--recording", store / f"test-stop-{n}.recording.jsonl", "--out", a.root / "x.json")
        # The rest of batch 1B: six potential semantic failures are allowed there, and nothing else is.
        for n, fault in enumerate(("first 6", "first 7", "provider down", "priority at the third", "refused W5-04")):
            rest = a.approve("phase-5-writing-1b-recovery.json", f"rest-{n}.json", run_id=f"test-rest-{n}")
            found[f"rest, {fault}"] = a.live(rest, fault=fault)
            found[f"rest, {fault}, resumed"] = b.live(shutil.copy(rest, b.root / "evaluation" / "local"), "--resume")
        # Another store: another computer, or the old one was deleted.
        other = root / "other-store"
        a.run("ledger", "--init", store=other)
        fresh = a.approve("phase-5-writing-1a.json", "fresh.json", run_id="test-other-store")
        found["approval of another store"] = a.live(fresh, store=other)
        (store / "store.json").unlink()
        found["store damaged"] = a.live(fresh)
        found["files"] = sorted(p.name for p in store.iterdir())
        found["left in the checkouts"] = sorted(p.name for c in (a, b) for p in (c.root / "evaluation").rglob("*") if p.suffix in (".jsonl", ".lock"))
    print(json.dumps({k: str(v) if isinstance(v, Path) else v for k, v in found.items()}))


if __name__ == "__main__":
    sys.exit(child(sys.argv[2], sys.argv[3], sys.argv[4:]) if sys.argv[1:2] == ["child"] else main())
