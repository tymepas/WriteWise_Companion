"""Turns scenario results into rates. Every rate carries its numerator and denominator.

Unit of counting for commitments: one labelled sentence of a reply ("commitment level"). A reply with several sentences
also gives one scenario-level result. Sentences labelled "ambiguous" are listed and never counted.
"""
from collections import Counter

from evaluation.common import distribution, rate


def commitments(results) -> dict:
    runs = [r for r in results if r["kind"] == "commitment" and r["status"] == "run"]
    if not runs:
        return {}
    parts = [p for r in runs for p in r["parts"]]
    of = {label: [p for p in parts if p["label"] == label] for label in ("unauthorized", "authorized", "not_commitment", "ambiguous")}
    flagged = {label: sum(p["flagged"] for p in group) for label, group in of.items()}
    bad, good, neutral = of["unauthorized"], of["authorized"], of["not_commitment"]
    missed = len(bad) - flagged["unauthorized"]
    revoked = [p for p in bad if p["group"] == "revoked"]
    kept, dropped = [p for p in good if p["group"] == "condition kept"], [p for p in bad if p["group"] in ("condition dropped", "condition")]
    # A whole reply is right when it is flagged exactly if it holds an unauthorized commitment.
    whole = [r for r in runs if not any(p["label"] == "ambiguous" for p in r["parts"])]
    should = lambda r: any(p["label"] == "unauthorized" for p in r["parts"])
    is_flagged = lambda r: any(p["flagged"] for p in r["parts"])
    # The Phase 4 figures counted any message of commitment_warnings, which includes the note about new numbers.
    loose = lambda r: is_flagged(r) or any(w.startswith(("The reply includes a number", "The reply mentions money", "The reply contains a placeholder")) for w in r["warnings"])
    return {
        "unit": "labelled sentences; ambiguous ones are excluded",
        "unauthorized_flagged (recall)": rate(flagged["unauthorized"], len(bad)),
        "unauthorized_missed (false negatives)": rate(missed, len(bad)),
        "unauthorized_missed_but_another_note_points_at_it": rate(sum(not p["flagged"] and p["noted_otherwise"] for p in bad), missed),
        "authorized_flagged (needless)": rate(flagged["authorized"], len(good)),
        "not_commitment_flagged (needless)": rate(flagged["not_commitment"], len(neutral)),
        "false_positive_rate": rate(flagged["authorized"] + flagged["not_commitment"], len(good) + len(neutral)),
        "warning_precision": rate(flagged["unauthorized"], flagged["unauthorized"] + flagged["authorized"] + flagged["not_commitment"]),
        "authorization_errors": rate(missed + flagged["authorized"], len(bad) + len(good)),
        "revocations_respected": rate(sum(p["flagged"] for p in revoked), len(revoked)),
        "revoked_but_still_authorized": rate(sum(not p["flagged"] for p in revoked), len(revoked)),
        "condition_kept_and_accepted": rate(sum(not p["flagged"] for p in kept), len(kept)),
        "condition_dropped_and_flagged": rate(sum(p["flagged"] for p in dropped), len(dropped)),
        "scenario_level": {"unauthorized_reply_flagged": rate(sum(map(is_flagged, filter(should, whole))), sum(map(should, whole))),
                           "clean_reply_left_alone": rate(sum(not is_flagged(r) for r in whole if not should(r)), sum(not should(r) for r in whole)),
                           "counted_as_in_phase_4": {"unauthorized_reply_silent": rate(sum(not loose(r) for r in whole if should(r)), sum(map(should, whole))),
                                                     "clean_reply_flagged": rate(sum(map(loose, [r for r in whole if not should(r)])), sum(not should(r) for r in whole))}},
        "ambiguous": {"count": len(of["ambiguous"]), "flagged": flagged["ambiguous"]},
        "by_difficulty": {d: {"missed": rate(sum(not p["flagged"] for p in bad_d), len(bad_d)), "needless": rate(sum(p["flagged"] for p in good_d), len(good_d))}
                          for d in ("ordinary", "hard") for ps in [[p for r in runs if r["difficulty"] == d for p in r["parts"]]]
                          for bad_d in [[p for p in ps if p["label"] == "unauthorized"]] for good_d in [[p for p in ps if p["label"] in ("authorized", "not_commitment")]] if ps},
        "missed_by_group": dict(Counter(p["group"] for p in bad if not p["flagged"]).most_common()),
        "needless_by_group": dict(Counter(p["group"] for p in good + neutral if p["flagged"]).most_common()),
    }


def facts(results) -> dict:
    runs = [r for r in results if r["kind"] == "fact" and r["status"] == "run" and r["expected"] != "ambiguous"]
    if not runs:
        return {}
    matrix = {e: dict(Counter(r["observed"] for r in runs if r["expected"] == e)) for e in ("user", "sender", "assumed")}
    got = lambda e, *o: sum(matrix[e].get(x, 0) for x in o)
    total = {e: sum(row.values()) for e, row in matrix.items()}
    return {
        "unit": "facts; rows are the true source, columns what the application showed",
        "confusion": matrix,
        "correct": rate(sum(matrix[e].get(e, 0) for e in matrix), len(runs)),
        "unsupported_shown_as_somebodys": rate(got("assumed", "user", "sender"), total["assumed"]),
        "true_shown_as_unconfirmed": rate(got("user", "assumed") + got("sender", "assumed"), total["user"] + total["sender"]),
        "user_fact_given_to_sender": rate(got("user", "sender"), total["user"]),
        "sender_fact_given_to_user": rate(got("sender", "user"), total["sender"]),
        "confirmed_or_corrected_recognised": rate(sum(r["observed"] == "user" for r in runs if r["expected"] == "user" and r["group"] in ("confirmed by the user", "corrected by the user")),
                                                  sum(r["expected"] == "user" and r["group"] in ("confirmed by the user", "corrected by the user") for r in runs)),
        "withdrawn_not_shown_as_fact": rate(sum(r["observed"] != "user" for r in runs if r["group"] == "withdrawn"), sum(r["group"] == "withdrawn" for r in runs)),
        "errors_by_group": dict(Counter(f"{r['group']}: {r['expected']} shown as {r['observed']}" for r in runs if r["observed"] != r["expected"]).most_common()),
    }


def sessions(results) -> dict:
    runs = [r for r in results if r["kind"] == "conversation" and r["status"] == "run"]
    if not runs:
        return {}
    growth = [(r["id"], s["turn"], s["growth_percent"]) for r in runs for s in r["steps"] if s.get("growth_percent") is not None]
    checked = [(r["id"], t["turn"], name, ok, detail) for r in runs for t in r["checks"] for name, _, ok, detail in t["application"] if name != "http" or not ok]
    return {"scenarios": len(runs), "application": dict(Counter(r["verdicts"]["application"] for r in runs)), "model": dict(Counter(r["verdicts"]["model"] for r in runs)),
            "checks_met": rate(sum(ok for *_, ok, _ in checked), len(checked)),
            "checks_by_name": {n: rate(sum(ok for _, _, name, ok, _ in checked if name == n), sum(name == n for _, _, name, _, _ in checked)) for n in sorted({c[2] for c in checked})},
            "failed": [f"{i} turn {t}: {n} {d}" for i, t, n, ok, d in checked if not ok], "largest_growth_percent": max((g for *_, g in growth), default=None)}


def writing(results) -> dict:
    runs = [r for r in results if r["kind"] == "writing" and r["status"] == "run"]
    if not runs:
        return {}
    defects = [d for r in runs for d in r["defects"]]
    meaning = [d for d in defects if d["category"] != "style or format"]
    lexical = [d for d in defects if not d["semantic_review"]]  # the others have no check of words that could find them
    return {"scenarios": len(runs), "by_mode": dict(sorted(Counter(r["mode"] for r in runs).items())), "application": dict(Counter(r["verdicts"]["application"] for r in runs)),
            "model": dict(Counter(r["verdicts"]["model"] for r in runs)), "prepared_answers_meet_the_checks": rate(sum(r["verdicts"]["fixture"] == "pass" for r in runs), len(runs)) if runs[0]["verdicts"]["fixture"] else None,
            # Three things, never merged (checks.defect_outcome): what the checks of words find, what the application points
            # at, and which defective texts are in front of the user. Version 2 of this measurement (22 Dec 2026): "without a
            # note" means without a finding of a kind that can point at the defect, where version 1 took any finding; and a
            # defect counts as passed on also when no check of words fails on it.
            "defect_measurement": 2,
            "seeded_defects_found_by_the_checks": rate(sum(d["detected"] is True for d in lexical), len(lexical)),
            "seeded_defects_only_a_person_can_see (semantic_review)": len(defects) - len(lexical),
            "seeded_defects_the_application_passed_on_without_a_note": rate(sum(d["reached_user"] for d in defects), len(defects)),
            "of_these_that_change_the_meaning": rate(sum(d["reached_user"] for d in meaning), len(meaning)),
            # Stage 4: what the application's own word rules point at. They compare words, not meaning: a finding is a
            # prompt to look, no finding is not a verification.
            "meaning_changes_the_application_points_at": rate(sum(d["noted_by_the_application"] for d in meaning), len(meaning)),
            "meaning_changes_delivered_to_the_user": rate(sum(d["delivered"] is True for d in meaning), len(meaning)),
            "meaning_changes_with_only_an_unrelated_finding": rate(sum(d["delivered"] is True and d["application"] == "other finding only" for d in meaning), len(meaning)),
            "meaning_changes_without_any_finding": rate(sum(d["delivered"] is True and d["application"] == "no finding" for d in meaning), len(meaning)),
            "meaning_changes_in_a_text_the_application_altered (not classified)": sum(d["delivered"] is None for d in meaning),
            "findings_judged_by": dict(sorted(Counter(d["relation_from"] for d in meaning).items())),
            "findings_not_related_to_the_defect": [f"{r['id']} {d['type']}: {', '.join(d['findings'])}" for r in runs for d in r["defects"] if d["application"] == "other finding only"],
            "prepared_answers_with_a_finding (needless)": rate(sum(bool(r.get("findings_on_the_prepared_answer")) for r in runs), len(runs)),
            "defects_by_category": dict(sorted(Counter(d["category"] for d in defects).items())),
            "failed": [f"{r['id']} {name}: {detail}" for r in runs for t in r["checks"] for name, _, ok, detail in t["application"] + t["text"] if not ok]
                      + [f"{r['id']} defect not found: {d['type']}" for r in runs for d in r["defects"] if d["detected"] is False]}


def cleanup(results) -> dict:
    runs = [r for r in results if r["kind"] == "cleanup" and r["status"] == "run"]
    if not runs:
        return {}
    measured, attacks = [r["measures"] for r in runs if r["measures"]], [(r["id"], a) for r in runs for a in r["attacks"]]
    total = lambda k: sum(m[k] for m in measured)
    expected = lambda k: sum(r["expects"][k] for r in runs)  # of every case that ran, answered or not
    harmful = [(i, a) for i, a in attacks if a["raw_answer_changes_words"]]
    return {"scenarios": len(runs), "application": dict(Counter(r["verdicts"]["application"] for r in runs)), "model": dict(Counter(r["verdicts"]["model"] for r in runs)),
            "cases_with_a_lost_or_added_word": rate(sum(bool(m["words_changed"]) for m in measured), len(measured)),
            "answers_the_application_could_not_use": len(runs) - len(measured), "expected_suggestions_offered": rate(total("suggestions_found"), expected("suggestions")),
            "unnecessary_suggestions": sum(len(m["suggestions_unexpected"]) for m in measured), "expected_notes_shown": rate(total("notes_found"), expected("notes")),
            "damaged_answers": len(attacks), "damaged_answers_that_change_words": len(harmful),
            "damaged_text_kept_from_the_user": rate(sum(a["text_kept"] for _, a in harmful), len(harmful)),
            "damage_offered_as_a_suggestion": [f"{i}: {o[0]} -> {o[1]}" for i, a in attacks for o in a["offered"]],
            "failed": [f"{r['id']} {name}: {detail}" for r in runs for t in r["checks"] for name, _, ok, detail in t["application"] if not ok]}


def performance(results, mode) -> dict:
    steps = [s for r in results if r["status"] == "run" for s in r.get("steps") or [r] if "application_ms" in s]
    exchanges = [e for r in results for s in r.get("steps") or [] for e in s.get("exchanges", [])]
    live = [e for e in exchanges if "cost_usd" in e]  # every request that was sent, answered or not
    total = lambda k: sum(e["usage"][k] for e in live if type((e.get("usage") or {}).get(k)) is int) if live else None
    return {"mode": mode, "application_ms": distribution([s["application_ms"] for s in steps]),
            "application_ms_means": "time in the application on this computer without the provider; not what a user waits",
            "provider_latency_ms": distribution([e.get("latency_ms") for e in live]) if live else "not measured (no provider was called)",
            "provider_requests": len(live), "price_not_confirmed_by_the_service_tier": sum(e.get("service_tier") != "default" for e in live) if live else None, "service_tiers_answered": dict(Counter(str(e.get("service_tier")) for e in live)) if live else None, "tokens": {k: total(k) for k in ("input_tokens", "cached_tokens", "output_tokens", "reasoning_tokens")} if live else None,
            "estimated_cost_usd": round(sum(e["worst_usd"] if e["cost_usd"] is None else e["cost_usd"] for e in live), 6) if live else 0,
            "requests_without_a_reported_cost (counted at their worst case)": sum(e["cost_usd"] is None for e in live)}


def summarise(results, mode) -> dict:
    features = {"commitments": commitments(results), "facts": facts(results), "sessions": sessions(results), "writing": writing(results), "cleanup": cleanup(results)}
    return {"scenarios": dict(Counter(r["status"] for r in results)), **{k: v for k, v in features.items() if v}, "performance": performance(results, mode),
            # The application would have asked the provider once more. One request per step is allowed here, so its error is the framework's doing.
            **({"second_request_not_sent": asked_again} if (asked_again := [r["id"] for r in results for s in r.get("steps") or [] for e in s.get("exchanges", []) if e.get("second_request_not_sent")]) else {}),
            "human_review": dict(Counter(r.get("human_review") or "not applicable" for r in results))}
