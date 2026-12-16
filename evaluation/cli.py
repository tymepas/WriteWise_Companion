"""python -m evaluation <command>. Every command is free except `run --mode live`, which needs a written authorisation."""
import argparse
import asyncio
import json
import os
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

from evaluation import accounting, application, authorization, datasets, history, metrics, network, performance, report, review
from evaluation.accounting import Ledger, Refused, read_lines
from evaluation.common import LOCAL, REPO, EvaluationError, digest, file_digest, load_json, parse_json, write_json

RUNS = LOCAL / "runs"


def describe(app, commit):
    return {"commit": commit, **application.code_fingerprint(app.backend), "prompts_sha256": app.prompts(), "models": {k: application.MODELS[k] for k in ("writing", "conversation", "cleanup")},
            "reasoning_effort": "low (conversation, cleanup); provider default (writing)", "overrides": {"retries": 0, "max_output_tokens": app.limits or "as in the application"}}


def save(result, name, out=None):
    path = Path(out) if out else RUNS / f"{time.strftime('%Y%m%d-%H%M%S')}-{name}.json"
    write_json(path, result)
    path.with_suffix(".md").write_text(report.markdown(result), encoding="utf-8", newline="\n")
    print(f"Saved {path} and .md")
    return path


def headline(result):
    print(report.markdown({**result, "summary": {k: v for k, v in result["summary"].items()}}))


async def execute(gate, data, chosen, *, backend, commit, limits=None, live_key=None, recordings=None):
    from evaluation.runner import Runner
    with application.Application(gate, backend=backend, limits=limits, live_key=live_key) as app:
        runner, results = Runner(gate, app, recordings=recordings), []
        about = describe(app, commit)
        for n, s in enumerate(chosen):
            try:
                results.append(await runner.run(s))
                if gate.mode == "live":
                    hold_for_review(gate, results[-1], data["split"])
            except (Refused, EvaluationError, network.NetworkDenied) as e:
                if gate.mode != "live":
                    raise
                # What was paid for is kept. The rest is listed as not run, never as a result.
                if results and results[-1]["id"] == s["id"]:  # it has its result; the checks of that result ended the run
                    results += [{"id": x["id"], "kind": x["kind"], "status": "not run"} for x in chosen[n + 1:]]
                    break
                asked = [{k: v for k, v in x.items() if k not in ("request", "provider_ms")} for x in gate.of_scenario.get(s["id"], [])]
                results.append({"id": s["id"], "kind": s["kind"], "status": "stopped", "why": str(e), "steps": [{"exchanges": asked}]})
                results += [{"id": x["id"], "kind": x["kind"], "status": "not run"} for x in chosen[n + 1:]]
                break
    return report.build(mode=gate.mode, application=about, dataset={"name": data["dataset"], "version": data["version"], "split": data["split"], "sha256": digest(data)},
                        results=results, summary=metrics.summarise(results, gate.mode), gate=gate, escapes=network.escapes, selection=[s["id"] for s in chosen] if len(chosen) < len(data["scenarios"]) else "all")


def potential_critical_failure(result):
    """The critical checks that an answer did not meet, or None. A word list cannot decide whether the meaning has changed, so this is
    a reason to stop and read, not a finding."""
    failed = [f"{name} {detail}".strip() for t in result["checks"] for name, severity, ok, detail in t["text"] + t["application"] if severity == "critical" and not ok]
    return "; ".join(failed) or ("the application could not use the answer" if result["verdicts"]["model"] == "fail" else None)


def review_list(split, ledger) -> dict:
    """For the report and the reason of a stop. The details quote the case, which must not happen for a private set."""
    return {i: "see the recording" if split == "held-out" else why for i, why in ledger.to_review().items()}


def hold_for_review(gate, result, split):
    """Notes the outcome before anything else is sent, and stops when the approval allows no more of them."""
    try:
        gate.ledger.judge(result["id"], potential_critical_failure(result))
    except OSError as e:
        gate.stop(f"the ledger cannot be written ({type(e).__name__})")
    open_cases, allowed = review_list(split, gate.ledger), gate.manifest["max_critical_failures"]
    if len(open_cases) > allowed:
        gate.stop(f"{len(open_cases)} potential critical failure(s), {allowed} allowed. A person has to read: " + "; ".join(f"{i} ({why})" for i, why in open_cases.items()))


def recording(path, data) -> tuple:
    """The answers of an authorised live run, as accounting.py wrote them, and where they come from. They have to belong to this
    dataset and to one run, hold each request once, and match the digests in the ledger beside them."""
    path, models = Path(path), Counter()
    try:
        text = path.read_text(encoding="utf-8")
        rows, torn = [parse_json(line) for line in text.split("\n")[:-1]], not text.endswith("\n")
        settled = {(r["scenario"], r["step"]): r["answer_sha256"] for r in read_lines(path.with_name(path.name.replace(".recording.jsonl", ".jsonl"))) if r["event"] == "settled" and "answer_sha256" in r}
        found, left_out, seen, runs = {}, {"the last line": "incomplete"} if torn else {}, set(), {(r["run_id"], r["plan_sha256"], r["dataset_sha256"]) for r in rows}
        assert path.name.endswith(".recording.jsonl") and len(runs) == 1, "it does not come from one run"
        for r in rows:
            key = r["scenario"], r["step"]
            assert key not in seen, f"{key} occurs twice"
            seen.add(key)
            if key not in settled:  # the process died between keeping the answer and noting it
                left_out[f"{key[0]} step {key[1]}"] = "not confirmed by the ledger"
                continue
            assert settled[key] == authorization.answer_sha256(r["response"].encode("utf-8")), f"{key} is not the answer that the ledger knows"
            if r["http_status"] != 200:
                left_out[f"{key[0]} step {key[1]}"] = f"the provider had answered HTTP {r['http_status']}"
                continue
            try:
                body = json.loads(r["response"])
                assert isinstance(body, dict)
            except (ValueError, AssertionError):
                left_out[f"{key[0]} step {key[1]}"] = "the provider's answer cannot be read"
                continue
            if not authorization.is_model(body.get("model"), r["approved_model"]) or body.get("service_tier") not in (authorization.CONFIRMED, *authorization.UNCONFIRMED):
                left_out[f"{key[0]} step {key[1]}"] = f"the provider had answered with {body.get('model')}, tier {body.get('service_tier')}, which was not approved"
                continue
            models[str(body.get("model"))] += 1
            found[key] = [{"$provider": "recorded", "response": r["response"]}]
        run_id, plan, dataset = runs.pop()
        assert dataset == digest(data), "it was made with another dataset or version"
    except (OSError, ValueError, KeyError, TypeError, AttributeError, AssertionError) as e:
        raise EvaluationError(f"{path.name} cannot be used as a recording of a live run: {e or type(e).__name__}")
    return found, {"file": path.name, "sha256": file_digest(path), "run_id": run_id, "plan_sha256": plan, "answered_by": dict(models), "not_replayed": left_out}


async def replay(batches, *, backend, commit):
    from evaluation.provider import Gate
    from evaluation.runner import Runner
    found, gate = history.records(batches, backend=Path(backend) if backend else REPO / "backend"), Gate("replay")
    with application.Application(gate, backend=backend) as app:
        results, about = await history.replay(Runner(gate, app), found), describe(app, commit)
    run = [r for r in results if r["status"] == "run"]
    summary = {"replay": {"records": len(results), "replayed": len(run), "how": dict(Counter(r["replay"] for r in results)), "outcome": dict(Counter(r["outcome"] for r in run)),
                          "unexpected": [f"{r['id']}: {', '.join(r['differences'])}" for r in run if r["outcome"] == "unexpected difference"]},
               "evidence": {k: {x: v[x] for x in ("records", "by_model", "verdicts", "missing")} for k, v in history.inventory(found).items()}}
    lengths = history.growth(found)
    summary["recorded_length_growth"] = {k: lengths[k] for k in ("turns", "over_20_percent_where_short_was_asked")}
    return report.build(mode="replay", application=about, dataset={"name": "historical evidence", "version": None, "split": "regression", "sha256": digest([r["file"] for r in found])},
                        results=results, summary=summary, gate=gate, escapes=network.escapes, extra={"inventory": history.inventory(found), "recorded_length_growth": lengths})


def scenario_steps(chosen):
    return {s["id"]: datasets.operations(s) for s in chosen if datasets.operations(s)}


# ---------- Commands ----------

def cmd_selftest(_):
    return subprocess.call([sys.executable, "-m", "pytest", "-q", "evaluation/tests"], cwd=REPO)


def cmd_validate(args):
    network.seal()
    if args.register:
        print("Registered:", ", ".join(datasets.register()) or "nothing has changed")
    names = list(datasets.index())
    if args.private:
        names += [f"private:{p.name}" for p in sorted(datasets.PRIVATE.glob("*.json"))]
    for name in names:
        data = datasets.load(name)
        print(f"ok  {name} {data['version']} ({data['split']}): {len(data['scenarios'])} scenarios, {digest(data)[:16]}")
    return 0


def cmd_list(args):
    network.seal()
    data = datasets.load(args.dataset)
    for s in datasets.select(data, feature=args.feature):
        print(f"{s['id']:18} {s['kind']:13} {len(datasets.operations(s))} live request(s)  {s['subcategory']}")
    return 0


def cmd_run(args):
    if args.mode != "live" and (args.authorization or args.confirm or args.resume):
        raise EvaluationError("--authorization, --confirm and --resume belong to --mode live.")
    from evaluation.provider import Gate
    commit = application.commit(args.backend)
    if args.recording and args.mode != "replay":
        raise EvaluationError("--recording belongs to --mode replay.")
    if args.mode == "replay" and not args.recording:
        if args.dataset or args.scenario or args.feature:
            raise EvaluationError("A replay of earlier phases takes --evidence. For a dataset, add --recording FILE of a live run.")
        network.seal()
        result = asyncio.run(replay(args.evidence, backend=args.backend, commit=commit))
        save(result, "replay", args.out)
        headline(result)
        return 0
    if args.mode == "live" and args.backend:
        raise Refused("A live run evaluates the application of this repository only.")
    if not args.dataset:
        raise EvaluationError("Choose a dataset with --dataset. `validate` lists them.")
    if args.mode != "live":
        network.seal()
    data = datasets.load(args.dataset)
    if args.mode == "live" and args.authorization and not args.scenario:
        # Only a convenience: whether these are the approved ones is checked with the whole authorisation below.
        approved = load_json(args.authorization)
        args.scenario = list(map(str, approved["scenarios"])) if isinstance(approved, dict) and isinstance(approved.get("scenarios"), list) else None
    chosen = datasets.select(data, scenarios=args.scenario, feature=args.feature)
    if args.mode == "mock":
        result = asyncio.run(execute(Gate("mock"), data, chosen, backend=args.backend, commit=commit))
    elif args.mode == "replay":
        recorded, origin = recording(args.recording, data)
        complete = [s for s in chosen if datasets.operations(s) and all((s["id"], n) in recorded for n in range(1, len(datasets.operations(s)) + 1))]
        if not complete:
            raise EvaluationError("The recording holds no complete scenario of this selection.")
        result = asyncio.run(execute(Gate("replay"), data, complete, backend=args.backend, commit=commit, recordings=recorded))
        result["recording"] = origin
        add_missing(result, chosen, "not recorded")
    else:
        result = run_live(args, data, chosen, commit)
    if data["split"] == "held-out":
        note_exposure(args.dataset, digest(data), args.mode)
    save(result, data["dataset"], args.out)
    headline(result)
    stopped = result.get("ended_early") or next((r.get("why", "see the ledger") for r in result["results"] if r["status"] == "stopped"), None)
    if stopped:
        print(f"The run was stopped: {stopped}", file=sys.stderr)
    if network.escapes:
        print(f"Not a valid run, something tried to leave the process: {'; '.join(network.escapes)}", file=sys.stderr)
    return 1 if stopped or network.escapes else 0


def add_missing(result, chosen, status):
    """Every selected scenario is in the report, with a result or with the reason why it has none."""
    there = {r["id"] for r in result["results"]}
    result["results"] += [{"id": s["id"], "kind": s["kind"], "status": status} for s in chosen if s["id"] not in there]
    result["summary"]["scenarios"] = dict(Counter(r["status"] for r in result["results"]))


def run_live(args, data, chosen, commit):
    """Everything that can be refused is refused before the key is read."""
    chosen = [s for s in chosen if datasets.operations(s)]
    manifest = authorization.load(args.authorization, dataset=data, steps=scenario_steps(chosen), application=application.identity(REPO / "backend"), confirm=args.confirm)
    network.prepare_live()
    ledger = Ledger(manifest, resume=args.resume)
    try:
        import httpx2
        from dotenv import dotenv_values

        from evaluation.provider import Gate
        settings = dotenv_values(REPO / "backend" / ".env")
        check_models(manifest, settings)
        key = (settings.get("OPENAI_API_KEY") or "").strip()
        if not key:
            raise Refused("backend/.env has no OPENAI_API_KEY.")
        if len(ledger.to_review()) > manifest["max_critical_failures"]:
            raise Refused(f"Before anything else is sent a person has to read: {', '.join(ledger.to_review())}. Replay the recording to see the answers.")
        chosen.sort(key=lambda s: manifest["scenarios"].index(s["id"]))  # sent in the order of the approved plan
        left = [s for s in chosen if not any(i == s["id"] for i, _ in ledger.attempts)]
        gate = Gate("live", manifest=manifest, ledger=ledger, live_transport=httpx2.AsyncHTTPTransport(retries=0, trust_env=False), key=key)
        limits = {op: o["max_output_tokens"] for op, o in manifest["operations"].items()}
        result = asyncio.run(execute(gate, data, left, backend=None, commit=commit, limits=limits, live_key=key))
        ledger.close("stopped: " + gate.stopped if gate.stopped else "complete")
        add_missing(result, chosen, "sent before the interruption; replay the recording to see it")
        result.update(authorization={"run_id": manifest["run_id"], "plan_sha256": manifest["plan_sha256"]}, ledger={**ledger.totals(), "remaining": ledger.remaining()}, potential_critical_failures=review_list(data["split"], ledger), ended_early=gate.stopped)
        return result
    finally:
        ledger.release()


MODEL_SETTINGS = {"writing": "OPENAI_MODEL", "conversation": "OPENAI_CONVERSATION_MODEL", "cleanup": "OPENAI_DICTATION_CLEANUP_MODEL"}


def check_models(manifest, settings):
    """The batch has to evaluate the model the application really uses: environment before backend/.env, as in server.py."""
    for operation, o in manifest["operations"].items():
        name = MODEL_SETTINGS[operation]
        configured = os.environ.get(name, settings.get(name)) or (application.MODELS["writing"] if operation == "writing" else None)
        if configured and configured != o["model"]:
            raise Refused(f"{name} is set to {configured}, but the approval is for {o['model']}.")


def note_exposure(name, sha, mode):
    """Each look at a held-out set is written down. How often it was used decides whether it still counts as unseen."""
    path = LOCAL / "held-out-exposure.json"
    log = load_json(path) if path.exists() else []
    write_json(path, [*log, {"dataset": name, "sha256": sha, "mode": mode, "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")}])
    print(f"Held-out set used {sum(e['sha256'] == sha for e in log) + 1} time(s). After tuning against it, move it to the regression split.")


def cmd_free(args):
    """The whole free evaluation in one sealed process."""
    from evaluation.provider import Gate
    commit = application.commit(args.backend)
    network.seal()
    folder = Path(args.out) if args.out else RUNS / time.strftime("free-%Y%m%d-%H%M%S")
    simulated, overview = 0, {}
    for name in datasets.index():
        data = datasets.load(name)
        result = asyncio.run(execute(Gate("mock"), data, data["scenarios"], backend=args.backend, commit=commit))
        save(result, name, folder / f"{name}.json")
        simulated += result["requests"]["answered_locally"]
        overview[name] = {k: v for k, v in result["summary"].items() if k != "human_review"}
    result = asyncio.run(replay(None, backend=args.backend, commit=commit))
    save(result, "replay", folder / "replay.json")
    overview["replay"] = result["summary"]["replay"]
    simulated += result["requests"]["answered_locally"]
    timing = asyncio.run(performance.measure(backend=args.backend))
    write_json(folder / "performance.json", timing)
    overview["performance"] = timing["cases"]
    total = {"commit": commit, "application": result["application"], "created": result["created"], "requests_answered_locally": simulated + timing["requests"], "requests_sent_to_a_provider": 0,
             "unexpected_network_attempts": list(network.escapes), "estimated_cost_usd": 0, "overview": overview}
    write_json(folder / "summary.json", total)
    print(json.dumps({k: total[k] for k in ("commit", "requests_answered_locally", "requests_sent_to_a_provider", "unexpected_network_attempts")}, indent=1))
    return 1 if network.escapes else 0


def cmd_compare(args):
    network.seal()
    c = report.compare(load_json(args.a), load_json(args.b))
    text = report.comparison_markdown(c)
    if args.out:
        write_json(args.out, c)
        Path(args.out).with_suffix(".md").write_text(text, encoding="utf-8", newline="\n")
    print(text)
    return 0


def cmd_plan(args):
    """Shows what a live batch would send and cost, and writes the form the owner can approve. Sends nothing."""
    network.seal()
    plan = load_json(args.plan)
    data = datasets.load(plan["dataset"]["name"])
    steps = scenario_steps(datasets.select(data, scenarios=plan["scenarios"]))
    if set(steps) != set(plan["scenarios"]):
        raise EvaluationError("These need no model and cannot be in a live batch: " + ", ".join(sorted(set(plan["scenarios"]) - set(steps))))
    draft = {k: v for k, v in plan.items() if k in authorization.PLAN_FIELDS}
    draft["dataset"] = {"name": data["dataset"], "version": data["version"], "sha256": digest(data)}
    draft["application"] = application.identity(REPO / "backend")
    try:
        draft["accounting_id"] = accounting.store_id()
        used = dict(accounting.used_runs()).get(draft["run_id"])
    except Refused as e:
        if args.write:
            raise
        print(f"Note: {e}")
        draft["accounting_id"], used = "none yet", None
    problems = authorization.check_structure(draft)
    if problems:
        raise EvaluationError("The plan is not complete: " + "; ".join(problems))
    planned = [op for ops in steps.values() for op in ops]
    print(f"{draft['run_id']}: {draft['purpose']}\nDataset {data['dataset']} {data['version']} {draft['dataset']['sha256'][:16]}, {len(steps)} scenarios, {len(planned)} requests (limit {draft['max_requests']})")
    ceiling = 0
    for op, o in draft["operations"].items():
        n, p = planned.count(op), draft["pricing"]["usd_per_million"][o["model"]]
        most = n * authorization.worst_case(draft, op, o["max_request_bytes"])
        ceiling += most
        print(f"  {op}: {n} of at most {o['max_requests']} requests, {o['model']}, effort {o['reasoning_effort']}, at most {o['max_output_tokens']} output tokens; "
              f"${p['input']}/${p['cached_input']}/${p['output']} per million; worst case ${most:.4f}")
        if n > o["max_requests"]:
            raise EvaluationError(f"{op}: the scenarios need {n} requests, more than the limit.")
    print(f"Each request is reserved at {draft['pricing']['highest_tier_factor']} times these prices, because the provider's service tier is not known beforehand. Stops with more than {draft['max_critical_failures']} potential critical failure(s)." + (f" THIS RUN ID HAS BEEN USED: {used}" if used else ""))
    print(f"Worst case together ${ceiling:.4f} at these prices; the run stops before ${draft['ceiling_usd']:.2f} could be exceeded. Prices: {draft['pricing']['source']}, {draft['pricing']['checked_on']}.")
    draft["plan_sha256"] = authorization.plan_digest(draft)
    draft["approval"] = {"approved": False, "approved_by": "", "expires_at": "", "plan_sha256": ""}
    if args.write:
        path = Path(args.write).resolve()
        if path.is_relative_to(REPO) and not path.is_relative_to(LOCAL):
            raise EvaluationError("Write the form to evaluation/local/ or outside the repository.")
        write_json(path, draft)
        print(f"Form written to {path}. It authorises nothing until the owner fills in `approval`.")
    print("Nothing was sent.")
    return 0


def cmd_ledger(args):
    """Where used runs are remembered. Shared by every checkout of this user on this computer."""
    network.seal()
    if args.init:
        accounting.create_store()
        print(f"Created {accounting.STORE}. Keep it: without it, approvals cannot be used.")
        return 0
    runs = accounting.used_runs()
    print(f"{accounting.STORE}: {len(runs)} run(s)")
    for name, known in runs:
        print(f"  {name}: {known}")
    return 0


def cmd_report(args):
    network.seal()
    print(report.markdown(load_json(args.file)))
    return 0


def cmd_review(args):
    network.seal()
    if args.action == "make":
        if not 1 <= len(args.files) <= 2 or not args.out:
            raise EvaluationError("review make needs one or two result files and --out FOLDER.")
        print(json.dumps(review.make([load_json(f) for f in args.files], args.out, args.seed), indent=1))
        print(f"Give the reviewer the folder {args.out}. The key is in evaluation/local/review-keys and stays there.")
    else:
        print(json.dumps(review.score(args.files), indent=1))
    return 0


def parser():
    p = argparse.ArgumentParser(prog="python -m evaluation", description=__doc__, allow_abbrev=False)
    sub = p.add_subparsers(dest="command", required=True, metavar="command")

    def add(name, run, text):
        c = sub.add_parser(name, help=text, description=text, allow_abbrev=False)
        c.set_defaults(run=run)
        return c
    add("selftest", cmd_selftest, "test the framework itself")
    c = add("validate", cmd_validate, "check every dataset and its version")
    c.add_argument("--register", action="store_true", help="record datasets whose version was raised")
    c.add_argument("--private", action="store_true", help="also check evaluation/local/private")
    c = add("list", cmd_list, "list the scenarios of a dataset")
    c.add_argument("--dataset", required=True)
    c.add_argument("--feature", choices=("conversation", "writing", "cleanup"))
    c = add("run", cmd_run, "run a dataset (mock), recorded evidence (replay) or an authorised batch (live)")
    c.add_argument("--mode", required=True, choices=("mock", "replay", "live"))
    c.add_argument("--dataset", help="a name from `validate`, or private:FILE")
    c.add_argument("--scenario", action="append", help="repeat for several")
    c.add_argument("--feature", choices=("conversation", "writing", "cleanup"))
    c.add_argument("--evidence", action="append", choices=tuple(history.SOURCES), help="for replay; all by default")
    c.add_argument("--recording", help="for replay: the recorded answers of a live run (.writewise-evaluation/RUN.recording.jsonl in the user folder), with --dataset")
    c.add_argument("--backend", help="another copy of the backend folder, to compare versions")
    c.add_argument("--out")
    c.add_argument("--authorization", help="live only: the file written by the owner")
    c.add_argument("--confirm", help="live only: the run id, once more")
    c.add_argument("--resume", action="store_true", help="live only: continue an interrupted run")
    c = add("free", cmd_free, "everything that costs nothing: all datasets, all recorded evidence, timing")
    c.add_argument("--backend")
    c.add_argument("--out", help="folder for the results")
    c = add("ledger", cmd_ledger, "show which live runs have been used on this computer")
    c.add_argument("--init", action="store_true", help="create the accounting store, once per computer")
    c = add("report", cmd_report, "show a result file in readable form")
    c.add_argument("file")
    c = add("compare", cmd_compare, "compare two result files of the same dataset")
    c.add_argument("a")
    c.add_argument("b")
    c.add_argument("--out")
    c = add("plan", cmd_plan, "inspect a proposed live batch without running it")
    c.add_argument("plan")
    c.add_argument("--write", help="write the form for the owner's approval")
    c = add("review", cmd_review, "make a blind review, or score a completed one")
    c.add_argument("action", choices=("make", "score"))
    c.add_argument("files", nargs="+")
    c.add_argument("--out")
    c.add_argument("--seed", type=int, default=1)
    return p


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    args = parser().parse_args(argv)
    try:
        return args.run(args)
    except (EvaluationError, network.NetworkDenied) as e:
        print(f"Refused: {e}" if isinstance(e, (Refused, network.NetworkDenied)) else f"Error: {e}", file=sys.stderr)
        return 2
