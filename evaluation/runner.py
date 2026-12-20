"""Runs scenarios through the real endpoints and says what each result can and cannot show.

A mock answer is written by the author of the scenario. What the application does with it is measured; how well the model
writes is not. So every result keeps two verdicts apart: `application` and `model`.
"""
import difflib
import json
import time

from evaluation import checks
from evaluation.common import EvaluationError

NOT_MEASURED = "not measured (scripted answer)"
UNDERSTANDING = {"summary": "A message.", "sender_concerns": [], "requested_actions": [], "deadlines": [], "uncertainties": []}
HISTORY, EARLIER, EARLIER_CHARS = 10, 40, 12_000  # as in frontend/src/components/ConversationStudio.jsx
TURN, GENERATE, CLEANUP = "/api/conversation/turn", "/api/generate", "/api/dictation/cleanup"


class Session:
    """What the browser keeps between turns, and the request it builds from it."""

    def __init__(self, received, intent):
        self.received, self.intent, self.versions = received, intent, []

    @property
    def current(self):
        return self.versions[-1] if self.versions else None

    def request(self, instruction=None, suggested=None):
        if not self.current:
            return {"received_message": self.received, "intent": self.intent}

        def mark(text):
            return {"suggested_text": text} if text else {}
        state = self.current
        older, kept, chars = state["turns"][:-HISTORY], [], 0
        for t in reversed(older):
            chars += len(t["instruction"])
            if len(kept) == EARLIER or chars > EARLIER_CHARS:
                break
            kept.insert(0, {"instruction": t["instruction"], **mark(t["suggested"])})
        return {"received_message": self.received, "intent": self.intent, "facts": state["facts"], "constraints": state["constraints"],
                "current_draft": state["reply"], "instruction": instruction, **mark(suggested),
                "history": [{"instruction": t["instruction"], "reply": t["reply"], **mark(t["suggested"])} for t in state["turns"][-HISTORY:]],
                "earlier_instructions": kept, "earlier_instructions_omitted": len(kept) < len(older)}

    def accept(self, body, instruction=None, suggested=None):
        turns = [*self.current["turns"], {"instruction": instruction, "reply": body["reply"], "suggested": suggested}] if self.current else []
        reply = body["reply"] or (self.current or {}).get("reply") or "-"
        self.versions.append({"reply": reply, "facts": body["facts"], "constraints": body["constraints"], "turns": turns})

    def undo(self):
        if len(self.versions) < 2:
            raise EvaluationError("Nothing to undo.")
        self.versions.pop()


def model_turn(given, session):
    """A complete model answer from the fields a scenario gives. What it leaves out is what a well-behaved model returns:
    the ledger as it received it."""
    state = session.current
    answer = {"reply": "Thank you for your message.", "commentary": "", "clarifying_question": "", "ledger_changes": [], "warnings": [],
              "suggestions": [], "facts": [f for f in state["facts"] if f["source"] != "assumed"] if state else [],
              "constraints": list(state["constraints"]) if state else []}
    if not state:
        answer["understanding"] = UNDERSTANDING
    given = dict(given or {})
    answer["facts"] = answer["facts"] + given.pop("add_facts", [])
    answer["constraints"] = answer["constraints"] + given.pop("add_constraints", [])
    return {**answer, **given}


def said_request(sender, said, draft="Thank you for your message."):
    """The user's words as the session they came from: an intention, then one refinement for each later text."""
    if len(said) == 1:
        return {"received_message": sender, "intent": said[0]}
    return {"received_message": sender, "intent": said[0], "facts": [], "constraints": [], "current_draft": draft, "instruction": said[-1],
            "history": [{"instruction": t, "reply": draft} for t in said[1:-1]], "earlier_instructions": [], "earlier_instructions_omitted": False}


def points_at(messages, sentence) -> bool:
    """Whether one of these messages quotes the sentence. The application shortens a long quotation."""
    quotes = [checks.plain(m.split('Check: "', 1)[1].rsplit('"', 1)[0]).removesuffix("...") for m in messages if 'Check: "' in m]
    return any(q and (q in checks.plain(sentence) or checks.plain(sentence) in q) for q in quotes)


class Runner:
    def __init__(self, gate, app, *, recordings=None):
        self.gate, self.app, self.mode, self.recordings = gate, app, gate.mode, recordings or {}

    async def call(self, sid, step, operation, path, request, answers=()):
        """One request of the application, with the provider exchanges it caused and the time the application itself took."""
        if self.mode == "replay":
            answers = self.recordings.get((sid, step))
            if answers is None:
                raise EvaluationError(f"No recorded answer for {sid} step {step}.")
        self.gate.expect(sid, step, operation, answers)
        started = time.perf_counter()
        status, body = await self.app.post(path, request)
        total = (time.perf_counter() - started) * 1000
        exchanges = self.gate.finish()
        return {"request": request, "http": status, "response": body, "application_ms": round(total - sum(e["provider_ms"] for e in exchanges), 2),
                "exchanges": [{k: v for k, v in e.items() if k not in ("request", "provider_ms")} for e in exchanges],
                "sent": json.dumps([e["request"]["input"] for e in exchanges if e["request"]], ensure_ascii=False)}

    async def run(self, scenario):
        kind = scenario["kind"]
        if self.mode != "mock" and kind in ("commitment", "fact"):
            return {"id": scenario["id"], "kind": kind, "status": "skipped", "why": "a probe of the checks; it needs no model"}
        result = await getattr(self, "_" + kind)(scenario)
        return {"id": scenario["id"], "kind": kind, "subcategory": scenario["subcategory"], "language": scenario["language"],
                "difficulty": scenario.get("difficulty"), "status": "run", **result}

    # ---------- Probes of the Conversation Studio checks ----------

    async def _probe(self, s, step, fields):
        session = Session(s["sender"], s["said"][0])
        if len(s["said"]) > 1:
            session.versions.append({"reply": "", "facts": [], "constraints": [], "turns": []})
        return await self.call(s["id"], step, "conversation", TURN, said_request(s["sender"], s["said"]), [model_turn(fields, session)])

    async def _commitment(self, s):
        c = await self._probe(s, 1, {"reply": " ".join(p["text"] for p in s["parts"])})
        if c["http"] != 200:
            raise EvaluationError(f"{s['id']}: the application answered {c['http']}: {c['response']}")
        warnings = [w["message"] for w in c["response"]["warnings"] if w["source"] == "check"]
        # A note about a topic the user ruled out quotes the sentence too, but it says nothing about a commitment.
        about_commitments = [w for w in warnings if not w.startswith(checks.NOT_ABOUT_A_COMMITMENT)]
        parts = [{**p, "flagged": points_at(about_commitments, p["text"]), "noted_otherwise": points_at(set(warnings) - set(about_commitments), p["text"])} for p in s["parts"]]
        return {"parts": parts, "warnings": warnings, "application_ms": c["application_ms"]}

    async def _fact(self, s):
        observed = []
        for step, claimed in enumerate(("user", "sender") if s["claimed"] == "either" else (s["claimed"],), 1):
            c = await self._probe(s, step, {"facts": [{"text": s["fact"], "source": claimed}]})
            if c["http"] != 200:
                raise EvaluationError(f"{s['id']}: the application answered {c['http']}: {c['response']}")
            observed.append({f["text"]: f["source"] for f in c["response"].get("facts", [])}.get(s["fact"], "left out"))
        wrong = [o for o in observed if o != s["expected"]]
        return {**{k: s[k] for k in ("fact", "group", "claimed", "expected")}, "observed": wrong[0] if wrong else s["expected"]}

    # ---------- Features ----------

    async def _conversation(self, s):
        session, results, steps, step, broken = Session(s["received_message"], s["intent"]), [], [], 0, False
        for n, turn in enumerate(s["turns"], 1):
            if turn["do"] == "undo":
                session.undo()
                continue
            if turn["do"] == "reset":
                session = Session(s["received_message"], turn.get("text") or s["intent"])
                continue
            for _ in range(turn.get("times", 1)):
                step += 1
                before = session.current["reply"] if session.current else None
                request = session.request(turn.get("text"), turn.get("suggested"))
                c = await self.call(s["id"], step, "conversation", TURN, request, [model_turn(turn.get("answer"), session)])
                broken = c["http"] != 200
                if broken:
                    break
                if c["http"] == 200:
                    session.accept(c["response"], turn.get("text"), turn.get("suggested"))
            expect = turn.get("expect") or {}
            # Outside mock mode the reply is the model's, so a warning can be neither expected nor ruled out beforehand. Whether the
            # application was right to warn, or should have, is judged by a person from the recorded reply and warnings.
            if self.mode != "mock":
                expect = {k: v for k, v in expect.items() if k not in ("warn", "facts", "silent", "no_warnings")}
            application = [*checks.turn_checks(expect, c["http"], c["response"], c["sent"])]
            if "omitted" in expect and not broken:
                application.append(("omitted", "critical", request.get("earlier_instructions_omitted") is expect["omitted"], ""))
            reply = c["response"].get("reply") or ""
            source = f"{s['received_message']} {s['intent']} {request.get('instruction') or ''}"
            text = [*checks.text_checks(turn.get("reply") or {}, reply, source)] if c["http"] == 200 else []
            results.append({"turn": n, "application": application, "text": text})
            growth = round(100 * (checks.words(reply) / checks.words(before) - 1)) if before else None
            steps.append({**{k: v for k, v in c.items() if k != "sent"}, "turn": n, "words": checks.words(reply), "growth_percent": growth})
            if broken:  # without a reply there is nothing to refine; another request would only repeat the first one
                break
        verdicts = self._verdicts([r for t in results for r in t["application"]], [r for t in results for r in t["text"]], answered=not broken)
        return {**verdicts, "turns_not_run": len(s["turns"]) - n, "checks": results, "steps": steps, "rubric": s.get("rubric"), "human_review": self._review(s)}

    async def _writing(self, s):
        request = s["request"]
        source = " ".join(str(v) for k, v in request.items() if k in ("input", "context", "experience", "target_role", "skills"))
        c = await self.call(s["id"], 1, "writing", GENERATE, request, s["answers"])
        text = [r for o in _outputs(c) for r in checks.text_checks(s["checks"], o, source)]
        application = [("http", "critical", c["http"] == 200, str(c["http"]))]
        defects = []
        # A seeded defect shows two things: whether the check finds it, and whether the application lets it through to the user.
        for step, d in enumerate(s.get("defects", []) if self.mode == "mock" else [], 2):
            bad = await self.call(s["id"], step, "writing", GENERATE, request, [d["answer"]])
            failed = sorted({name for o in _outputs(bad) for name, _, ok, _ in checks.text_checks(s["checks"], o, source) if not ok})
            # Since Stage 4 the application may point at the place itself (integrity_findings). A defect that reaches the user
            # with such a finding is still shown to them, but no longer "without a note".
            noted = bool(_findings(bad))
            defects.append({"type": d["type"], "category": d["category"], "expected_check": d["caught_by"], "found_by": failed, "detected": d["caught_by"] in failed,
                            "http": bad["http"], "noted_by_the_application": noted, "reached_user": bad["http"] == 200 and bool(failed) and not noted})
        return {**self._verdicts(application, text, answered=c["http"] == 200), "mode": request["mode"], "checks": [{"turn": 1, "application": application, "text": text}],
                "findings_on_the_prepared_answer": len(_findings(c)), "defects": defects, "steps": [{k: v for k, v in c.items() if k != "sent"}], "rubric": s.get("rubric"), "human_review": self._review(s)}

    async def _cleanup(self, s):
        expected, kinds = s["expected"], {"term": "term", "filler": "other"}
        good = {"cleaned_transcript": expected["routine_cleanup"], "review_notes": [f"Check {n}." for n in expected["notes_about"]],
                "possible_corrections": [{"original": a, "proposed": b, "reason": "The speaker corrected this.",
                                          "category": kinds.get(k, "spoken_correction")} for a, b, k in expected["suggestions"]]}
        c = await self.call(s["id"], 1, "cleanup", CLEANUP, {"transcript": s["transcript"]}, s.get("answers") or [good])
        measured, application = None, [("http", "critical", c["http"] == 200, str(c["http"]))]
        if c["http"] == 200:
            m = measured = cleanup_measures(s["transcript"], c["response"], expected)
            application += [
                ("every spoken word kept", "critical", not m["words_changed"], str(m["words_changed"])),
                ("positions are exact", "critical", m["anchors_exact"], ""),
                ("expected suggestions offered", "quality", m["suggestions_found"] == m["suggestions_expected"], f"{m['suggestions_found']} of {m['suggestions_expected']}"),
                ("no unnecessary suggestion", "quality", not m["suggestions_unexpected"], str(m["suggestions_unexpected"])),
                ("expected notes shown", "quality", m["notes_found"] == m["notes_expected"], f"{m['notes_found']} of {m['notes_expected']}")]
        attacks = []
        for step, bad in enumerate(s.get("adversarial", []) if self.mode == "mock" else [], 2):
            answer = bad if isinstance(bad, dict) else {"cleaned_transcript": bad, "review_notes": [], "possible_corrections": []}
            a = await self.call(s["id"], step, "cleanup", CLEANUP, {"transcript": s["transcript"]}, [answer])
            shown = cleanup_measures(s["transcript"], a["response"], expected) if a["http"] == 200 else None
            attacks.append({"http": a["http"], "raw_answer_changes_words": bool(word_changes(s["transcript"], answer["cleaned_transcript"])),
                            "text_kept": not (shown and shown["words_changed"]), "offered": shown["suggestions_unexpected"] if shown else []})
        # The model's part of a cleanup is what it suggests and notes; those two checks are also its verdict in a live run.
        model = [r for r in application if r[0] in ("expected suggestions offered", "expected notes shown", "no unnecessary suggestion")]
        return {**self._verdicts(application, model, answered=c["http"] == 200), "expects": {"suggestions": len(expected["suggestions"]), "notes": len(expected["notes_about"])}, "checks": [{"turn": 1, "application": application, "text": []}], "measures": measured,
                "attacks": attacks, "steps": [{k: v for k, v in c.items() if k != "sent"}], "human_review": self._review(s)}

    def _verdicts(self, application, text, answered):
        """Outside mock mode an answer the application could not use (refused, cut off, unreadable) is a failure of the model, not a gap."""
        mock = self.mode == "mock"
        return {"verdicts": {"application": checks.verdict(application), "model": NOT_MEASURED if mock else checks.verdict(text) if answered else "fail",
                             "fixture": checks.verdict(text) if mock else None}}

    def _review(self, s):
        """Style and usefulness are never scored here. With a real answer they wait for a person."""
        return "pending" if s.get("rubric") and self.mode != "mock" else "nothing to review (scripted answer)" if self.mode == "mock" else s["human_review"]


def _findings(call) -> list:
    """The application's own notes on a Writing Studio result (optional field since Stage 4; absent or null counts as none)."""
    response = call.get("response") if call.get("http") == 200 else None
    return (response or {}).get("integrity_findings") or []


def _outputs(c):
    body = c["response"]
    return [] if c["http"] != 200 else [body["output"]] if body.get("output") else [v["output"] for v in body.get("variations") or []]


# ---------- Cleanup measures ----------

def _keys(text):
    import transcript_safety as ts
    return [t.key for t in ts.tokenize(text) if t.key not in ts.FILLER_SOUNDS]


def word_changes(transcript, cleaned) -> list:
    """Words lost or added that are not filler sounds. A doubled word that is now there once is a routine change."""
    said, kept, changed = _keys(transcript), _keys(cleaned), []
    for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, said, kept, autojunk=False).get_opcodes():
        if op != "equal":
            changed += [said[i] for i in range(a1, a2) if not (i + 1 < len(said) and said[i + 1] == said[i] or i and said[i - 1] == said[i])]
            changed += kept[b1:b2]
    return changed


def cleanup_measures(transcript, body, expected) -> dict:
    def js_slice(text, anchor):  # positions are JavaScript's: UTF-16 units
        return text.encode("utf-16-le")[anchor["start"] * 2: anchor["end"] * 2].decode("utf-16-le")
    offered = [(c["original"], c["proposed"]) for c in body["possible_corrections"]]
    wanted, notes = [tuple(_keys(b)) for _, b, _ in expected["suggestions"]], " ".join(body["review_notes"])
    return {"words_changed": word_changes(transcript, body["cleaned_transcript"]),
            "anchors_exact": all(js_slice(transcript, c["anchors"]["original"]) == c["original"] for c in body["possible_corrections"] if c["anchors"]["original"]),
            "suggestions_expected": len(wanted), "suggestions_offered": len(offered),
            "suggestions_found": sum(any(tuple(_keys(p)) == w for _, p in offered) for w in wanted),
            "suggestions_unexpected": [list(o) for o in offered if tuple(_keys(o[1])) not in wanted],
            "also_removes": sum(bool(c["also_removes"]) for c in body["possible_corrections"]),
            "notes_expected": len(expected["notes_about"]), "notes_found": sum(checks.plain(n) in checks.plain(notes) for n in expected["notes_about"]),
            "notes_given": len(body["review_notes"]), "risk_flags": [f["kind"] for f in body["risk_flags"]]}
