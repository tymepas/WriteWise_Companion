"""Result files, their readable form, and the comparison of two of them."""
import math
from datetime import datetime

from evaluation.common import EvaluationError

LIMITS = {
    "mock": "Scripted answers: this measures the application and the checks. It says nothing about how well a model writes.",
    "replay": "Recorded answers to earlier prompts: this measures what the application makes of them now. It is not a new evaluation of a model.",
    "live": "One run per scenario on hand-picked cases: observations, not general accuracy. Style is scored by a person, not here.",
}


def build(*, mode, application, dataset, results, summary, gate, escapes, selection=None, extra=None) -> dict:
    private = dataset.get("split") == "held-out"
    report = {"report_version": 1, "created": datetime.now().astimezone().isoformat(timespec="seconds"), "mode": mode, "application": application,
              "dataset": {k: dataset.get(k) for k in ("name", "version", "split", "sha256")}, "selection": selection,
              "requests": {"answered_locally": gate.simulated, "sent_to_a_provider": gate.sent, "unexpected_network_attempts": len(escapes)},
              "limitations": [LIMITS[mode], "The cases are synthetic and chosen by hand. A rate describes this set, not real use."], "summary": summary, **(extra or {}), "results": results}
    if private:  # the content of a held-out set must not spread through reports
        report["results"] = [{k: r[k] for k in ("id", "kind", "status", "verdicts") if k in r} | {"correct": outcome(r)} | _defects_without_text(r) for r in results]
        report["summary"] = _without_text(summary)
        report["limitations"].append("Held-out set: the report holds ids and figures only.")
    return report


def _without_text(value):
    if isinstance(value, dict):
        # Groups and the names of defects are free text of whoever wrote the set, so they go too.
        return {k: _without_text(v) for k, v in value.items() if k not in ("failed", "damage_offered_as_a_suggestion", "errors_by_group", "missed_by_group", "needless_by_group",
                                                                              "findings_not_related_to_the_defect")}
    return value


def _defects_without_text(r) -> dict:
    """For a held-out set: what became of each seeded defect, in fixed words only, so the owner can count by class from the ids."""
    keep = ("category", "semantic_review", "detected", "delivered", "application", "relation_from", "reached_user")
    return {"defects": [{k: d[k] for k in keep} for d in r["defects"]]} if r.get("defects") else {}


def outcome(r):
    """One yes or no per scenario for comparisons, or None if it decides nothing."""
    if r.get("status") != "run":
        return None
    if "correct" in r:
        return r["correct"]
    if r.get("kind") == "commitment":
        parts = [p for p in r["parts"] if p["label"] != "ambiguous"]
        return all(p["flagged"] is (p["label"] == "unauthorized") for p in parts) if parts else None
    if r.get("kind") == "fact":
        return None if r["expected"] == "ambiguous" else r["observed"] == r["expected"]
    if "verdicts" in r:
        if r["verdicts"]["model"] == "not checked" and r["verdicts"]["application"] == "pass":
            return None
        ok = r["verdicts"]["application"] == "pass" and r["verdicts"]["model"] in ("pass", "not measured (scripted answer)")
        return ok and all(a["text_kept"] for a in r.get("attacks", []))
    return None


# ---------- Comparison ----------

def variables(a, b) -> dict:
    """What differs between two runs besides the results."""
    found = {}
    for name, get in (("mode", lambda r: r["mode"]), ("models", lambda r: r["application"]["models"]), ("reasoning", lambda r: r["application"].get("reasoning_effort")),
                      ("prompts", lambda r: r["application"]["prompts_sha256"]), ("checks and other code", lambda r: {k: v for k, v in r["application"]["files"].items()})):
        if get(a) != get(b):
            found[name] = sorted(k for k in set(get(a)) | set(get(b)) if get(a).get(k) != get(b).get(k)) if name == "checks and other code" else [get(a), get(b)]
    return found


def compare(a, b) -> dict:
    if (a["dataset"]["name"], a["dataset"]["sha256"]) != (b["dataset"]["name"], b["dataset"]["sha256"]):
        raise EvaluationError("These results were measured on different datasets or versions, so their rates cannot be compared: "
                              f"{a['dataset']['name']} {a['dataset']['version']} and {b['dataset']['name']} {b['dataset']['version']}.")
    changed, idle = variables(a, b), {}
    if a["mode"] == b["mode"] != "live":
        # Nobody read the prompts and no model was called, so these cannot explain a difference.
        idle = {k: changed.pop(k) for k in ("prompts", "models", "reasoning") if k in changed}
    one, two = ({r["id"]: outcome(r) for r in x["results"]} for x in (a, b))
    both = [i for i in one if one[i] is not None and two.get(i) is not None]
    better, worse = [i for i in both if two[i] and not one[i]], [i for i in both if one[i] and not two[i]]
    n, k = len(better) + len(worse), min(len(better), len(worse))
    p = min(1.0, 2 * sum(math.comb(n, j) for j in range(k + 1)) / 2 ** n) if n else 1.0
    kind = "no difference in the setup" if not changed else "controlled: one variable differs" if len(changed) == 1 else "not controlled: several variables differ, so a change cannot be assigned to one of them"
    return {"a": _name(a), "b": _name(b), "dataset": a["dataset"], "kind": kind, "variables": changed, "differs_without_effect": sorted(idle), "scenarios_compared": len(both), "only_in_one": sorted(set(one) ^ set(two)),
            "not_compared": {i: f"{_status(a, i)} / {_status(b, i)}" for i in sorted((set(one) & set(two)) - set(both))},
            "correct_in_a": sum(one[i] for i in both), "correct_in_b": sum(two[i] for i in both), "better_in_b": better, "worse_in_b": worse,
            "sign_test_p": round(p, 4), "rates": _rates(a["summary"], b["summary"]),
            "reading": "The sign test asks whether as many differences in one direction could be chance, for this set only. It is not a benchmark of models."}


def _status(report, scenario):
    row = next(r for r in report["results"] if r["id"] == scenario)
    return "nothing decided (ambiguous)" if row["status"] == "run" else row["status"]


def _name(r):
    return {"created": r["created"], "mode": r["mode"], "commit": r["application"]["commit"], "models": r["application"]["models"]}


def _rates(a, b, at="") -> dict:
    found = {}
    for k, v in a.items():
        other = b.get(k) if isinstance(b, dict) else None
        if isinstance(v, dict) and isinstance(other, dict):
            if "rate" in v and "rate" in other:
                found[at + k] = [f"{v['count']}/{v['of']}", f"{other['count']}/{other['of']}"]
            else:
                found.update(_rates(v, other, f"{at}{k} > "))
    return found


# ---------- Readable form ----------

def _cell(v):
    if isinstance(v, dict) and "rate" in v:
        return "no cases" if not v["of"] else f"{v['count']} of {v['of']} ({100 * v['rate']:.0f}%, interval {100 * v['ci95'][0]:.0f} to {100 * v['ci95'][1]:.0f}%)"
    if isinstance(v, dict):
        return "; ".join(f"{k}: {_cell(x)}" for k, x in v.items()) or "none"
    if isinstance(v, list):
        return "; ".join(map(str, v)) or "none"
    return "not available" if v is None else str(v)


def markdown(report) -> str:
    a, d, r = report["application"], report["dataset"], report["requests"]
    lines = [f"# Evaluation: {d['name']} ({report['mode']})", "", f"- Created: {report['created']}", f"- Application: `{a['commit']}`, backend `{a['backend_sha256'][:16]}`",
             f"- Dataset: {d['name']} {d['version']} ({d['split']}), `{(d['sha256'] or 'several files')[:16]}`", f"- Models configured: {_cell(a['models'])}; reasoning effort {a['reasoning_effort']}",
             f"- Requests: {r['answered_locally']} answered locally, **{r['sent_to_a_provider']} sent to a provider**, {r['unexpected_network_attempts']} unexpected network attempts"]
    lines += [f"- {name.capitalize()}: {_cell(report[name])}" for name in ("authorization", "ledger", "recording") if report.get(name)] + [""]
    if report.get("potential_critical_failures"):
        lines += ["> **A person has to read these answers before they count as anything.** Failed checks of meaning, not confirmed errors: " + _cell(report["potential_critical_failures"]), ""]
    missing = [f"{x['id']} ({x['status']})" for x in report["results"] if x.get("status") != "run"]
    if missing and report["mode"] != "replay" or report.get("recording") and missing:
        lines += [f"> **{len(missing)} of {len(report['results'])} selected scenarios gave no result:** {', '.join(missing)}. They are in no rate below.", ""]
    lines += [f"> {x}" for x in report["limitations"]] + [""]
    for section, content in report["summary"].items():
        if not isinstance(content, dict):
            lines += [f"**{section.replace('_', ' ').capitalize()}:** {_cell(content)}", ""]
            continue
        lines += [f"## {section.replace('_', ' ').capitalize()}", "", "| Measure | Result |", "|---|---|"]
        lines += [f"| {k.replace('_', ' ')} | {_cell(v).replace('|', '/').replace(chr(10), ' ')} |" for k, v in content.items()] + [""]
    return "\n".join(lines)


def comparison_markdown(c) -> str:
    lines = ["# Comparison", "", f"- A: {_cell(c['a'])}", f"- B: {_cell(c['b'])}", f"- Dataset: {c['dataset']['name']} {c['dataset']['version']}", f"- **{c['kind']}**: {_cell(c['variables'])}" + (f" (also different, without effect on scripted or recorded answers: {', '.join(c['differs_without_effect'])})" if c["differs_without_effect"] else ""),
             f"- Scenarios right: A {c['correct_in_a']}, B {c['correct_in_b']} of {c['scenarios_compared']}", f"- Not compared: {_cell(c['not_compared'])}; only in one: {_cell(c['only_in_one'])}", f"- Better in B ({len(c['better_in_b'])}): {_cell(c['better_in_b'])}",
             f"- Worse in B ({len(c['worse_in_b'])}): {_cell(c['worse_in_b'])}", f"- Sign test p = {c['sign_test_p']}. {c['reading']}", "", "| Measure | A | B |", "|---|---|---|"]
    return "\n".join(lines + [f"| {k.replace('_', ' ')} | {v[0]} | {v[1]} |" for k, v in c["rates"].items()]) + "\n"
