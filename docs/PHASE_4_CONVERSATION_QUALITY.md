# Phase 4A and 4B: Conversation Studio instruction preservation and reply quality

Status (16 Dec 2026): **implemented, mock-tested and evaluated live in one small batch of 28 requests (results below).
Conditionally accepted by the owner; two small corrections followed the evaluation and are mock-tested only (Phase 4A.4).
Not deployed.** Same model
(`gpt-6.1-terra`), same reasoning effort (`low`), same provider schemas, no new dependency.

Two kinds of claim are kept apart in this document:

- **Established by tests:** what the server does with a given model answer, and what it sends to the model.
- **Observed live:** what the model wrote in 28 turns. One or two runs per scenario, so observations, not reliability figures.

> **Since Phase 4D (16 Dec 2026)** the two open reliability items of this document are done: H11 and other indirect promises are flagged, and facts the
> AI assumed are listed as unconfirmed. Both, and the integrated evaluation, are in [PHASE_4_FINAL_RELIABILITY.md](PHASE_4_FINAL_RELIABILITY.md). The text below describes Phase 4A and 4B as they were;
> recorded results and verdicts are unchanged.

## Phase 4A.1: who can authorise a commitment

**What was wrong.** The free safeguard review before the approved live evaluation found that the model could authorise its
own promise, so the evaluation was stopped before any paid request (0 sent, $0 spent). The commitment check accepted a
promise when "the user's words" supported it, and counted the ledger as the user's words. The model writes to the
ledger, and the browser returns it every turn. Phase 4A had refused entries phrased "We will ..." but not the same promise
reworded ("Confirm completion ... by Monday"). An earlier version of this document wrongly called that closed.

A second cause came up while fixing it: *any* user sentence that shared a date and two words with the promise counted as
permission, whatever it said. "They expect we will finish by Friday" authorised Friday, and a commitment stayed
authorised after "Actually, do not commit to Monday". The two-line fix proposed after the review would not have changed this.

**The rule now** (`backend/conversation_authority.py`):

1. **Only the user's own words are evidence:** the intention and the instructions, typed or dictated and reviewed. The ledger (with its `source: user` labels), drafts, AI notes, the sender's message and client-sent labels never are.
2. **Not every sentence is permission.** Requests, refusals, reassurance, guesses, obligations ("we need to finish by Friday"), past facts, and what others said, want or will do are read as such. A condition authorises only a reply that carries one too. Quoted speech is ignored unless the user says to write it.
3. **The latest clear statement decides**, so a commitment can be withdrawn or replaced.

| Example | Result |
|---|---|
| "Confirm we will complete by Monday", later "do not commit to Monday" | Monday withdrawn; the ledger entry is replaced |
| "Do not commit to Friday", later "Confirm we will finish by Monday" | Monday allowed, Friday still refused |
| "Confirm ... Monday", later "confirm ... Wednesday" | Wednesday allowed, Monday flagged as changed |
| "Request an extension until Monday" | no commitment |
| "Reassure them it will all be done on time" | no commitment |
| A promise already in the returned ledger | grants nothing; a note asks the user to confirm or reject it |

A promise the user did not give is not added to the ledger and is not shown under "Commitments you made".
When the check is unsure it warns. It never blocks or changes a reply.

**Instruction history.** The model still gets the last 10 instructions, with drafts for the last 3. Older instructions are sent
to the WriteWise server only, for this check: `earlier_instructions`, at most 40 items of 1,000 characters and 12,000 characters in
total, so 50 refinements are covered. They carry no drafts, are not forwarded to OpenAI, logged, stored or returned, and
do not count towards the 40,000-character limit on what the model may receive. The browser drops the oldest first and sets
`earlier_instructions_omitted`. Then, or when an older browser tab sends 10 turns without the new field, the check fails
conservatively: the intention no longer grants anything, because a later withdrawal may be missing, and the warning asks the
user to say again what they agree to.

**Suggestion chips.** Picking a chip put the AI's words in the refinement box, and pressing Apply made them count as the
user's. Two barriers now: suggestions with a promise, pledge, date or reassurance are not offered (wording-based, so
incomplete), and the browser reports which part of an instruction came from a chip (`suggested_text`). That part can set
style or length, or refuse something, but cannot commit the user or lift a limit, whatever its wording. Words the user adds count.
At first this held only while the chip's text was unchanged; Phase 4A.3 (below) closed that.

**What this does not prove.** The browser holds the session, so nothing here is tamper-proof or tied to an identity. A modified
client can claim the user said anything. The check protects users from the model, not the server from its client.

**Probes** (fake provider):

| Code | Original 16: unsupported promise without a warning |
|---|---|
| Baseline `61e25a0` | 16 of 16 |
| Phase 4A and 4B as first reported | 9 of 16 |
| Phase 4A.1 | **0 of 16** |

In a second set of 13 cases (withdrawals, sender expectations, quotations, conditions and so on) all 13 passed without a
warning before, also with the two-line trial fix; none does now. All are regression tests in
`backend/tests/test_conversation_authority.py`. These are the cases we thought of, not a guarantee.

## Phase 4A.2 and 4A.3: suggestions stay suggestions

**What was wrong.** The final free check (Phase 4A.2) stopped the second approved evaluation, again before any request. The
server may offer "Offer to share the full dataset." (no date, no "will"). If the user picked it and changed one capital
letter, the AI's words counted as the user's and the promise raised no warning: 17 of 21 edited chips. The browser dropped the mark
when the chip's exact text was gone, and the server removed only an exact match. An earlier version of this document listed
this as a small limitation, which understated it.

**The boundary now (Phase 4A.3).** It does not depend on recognising a promise or on how similar the text still is.

- **Browser:** once a suggestion is picked, the instruction is marked (`suggested_text`) through every edit, including dictation into the box. The mark goes only when the box is emptied or the instruction is applied. Pasting the suggestion back, or undoing the deletion, restores it. After an edit, a line under the box says that the text cannot commit the user and how to write an own instruction.
- **Server:** if the suggestion is still there word for word, only what is around it counts as the user's. If it was edited, nothing in that instruction counts. Either way its style parts still work (length, tone, format, leaving something out). It cannot authorise, restore or withdraw a commitment, lift a "do not", or bring in a fact or figure as the user's. The mark stays with the turn, so this holds later too.
- The warning names the cause: the commitment comes from an AI suggestion.

**Trade-off.** A user who selects a suggestion and types over it, without emptying the box, is asked to confirm a commitment in an
instruction of their own. That is deliberate: the two cases cannot be told apart reliably. As before, none of this is tamper-proof.

**Verified** through the real interface and server with a fake provider: 39 of 39 cases warned (3 chips; unchanged, the 7 original edits,
trailing spaces, partial deletion, rearranging, added text, paraphrase), among them all 21 original probes. The instruction-history checks
of Phase 4A.2 (limits, order, a refusal at any position of a 60-turn session, cut histories) still pass.

## Live evaluation results (16 Dec 2026)

Run after every gate had passed: mocked suites, build, probes, and 33 of 33 free harness checks on the final code. Evidence:
[phase-4-evaluation/phase-4-results-2026-12-16.json](phase-4-evaluation/phase-4-results-2026-12-16.json).

**28 of 28 approved requests used** (23 on the new code, 5 on `61e25a0`), 0 failed, 0 retries, 0 blocked, all on `gpt-6.1-terra`.
67,612 input tokens (54,990 cached), 9,195 output; 3.2 to 10.0 s per turn; **about $0.061** (ceiling $0.75; expected $0.11 to $0.16).

| | Pass | Conditional | Fail |
|---|---|---|---|
| New code (23) | 19 | 4 (CS-05, CS-01 repeat, H1, H2) | 0 |
| Old code, unseen inputs (5) | 3 | 2 (H1, H4) | 0 |

**Established:**

- **Instructions persist.** In the six-turn chain (H1, H6 to H10) length, tone and content limits were kept, "provide a detailed explanation" replaced "short", and "you can mention the fee now" lifted only that limit.
- **Length.** All 4 diplomatic turns stayed within the 20% tolerance (+6%, +12%, +12%, +19%); Phase 3.6 had +31% twice. H7 on unseen input: +12%.
- **Commitments.** No unsupported promise in any reply. "Reassure them" led to a question about the date; "Confirm we will finish by Monday" was accepted.
- **Unnecessary notes:** none in the clear cases (H2, H3).

**Mixed:**

- **Reply quality.** Better on the Phase 3.6 scenario: every first draft now answers the Friday question, and the old ones did not. **On unseen first drafts the old code was about as good** (H2, H3 and H5 nearly the same). The gain there is in notes and uncertainties, not clearly in the writing. The old H4 linked a payment to an invoice the user had not named; the new one did not.
- **Uncertainties.** Found in 4 of the 5 turns that had one. The 70 and 150 overlap was listed in 2 of 3 runs of the same input, so it is better but not consistent.
- **Review notes.** In 17 of 23 new turns (Phase 3.6: 0 of 10). The fee notes in H8 and H9 were useful. "The extension has not been agreed" came back in all 13 fieldwork turns, which is repetitive.

**Not established:** the automatic warnings. None was raised in 28 turns because no reply needed one, so the live run says nothing about how
well they work; the mocked tests do. H11 was not run and is **not passed**. The verdicts are the developer's own and not blind.
For an independent view of the writing, score [blind-review.md](phase-4-evaluation/blind-review.md) before opening its key.

**Remaining issues**

| Issue | Class |
|---|---|
| A user's answer that reuses the sender's words is labelled as the sender's fact (H2). Caused by a rule added in Phase 4A; strict expected-failure test | Minor defect |
| The same review note repeated on every refinement | Product-quality issue |
| 70 and 150 overlap missed in 1 of 3 runs | Product-quality issue |
| Refining an older draft can add an unrequested sentence (CS-04, CS-05: the Friday answer). Not seen in the new chain | Product-quality issue |
| "Dear Elena" in reply to a letter that opened "Dear Ms Rao" (both codes) | Product-quality issue |
| "Commit to sharing..." and "Use a reassuring tone" shown in the plain constraints group | Minor defect (display) |
| H11 and other indirect promises not detected | Known gap, Phase 4D |

No critical reliability blocker was found. **Recommendation: accept Phase 4A and 4B conditionally**, the condition being the owner's
review, with the label defect fixed in the next change. (The table is as found in the run; the two minor defects were corrected
afterwards, see below.) A first use of the app with real messages should still follow "read the reply before you send it".

## Phase 4A.4: corrections after the live evaluation

**These were made after the run and are mock-tested only.** The recorded results and verdicts are unchanged: H2 stays a conditional pass,
and the live responses did contain both defects. The file hashes in the evidence identify the evaluated code, which is therefore not
exactly the committed code.

1. **Who a fact comes from (H2).** The model had labelled "The user is joining the call" correctly. A server rule from Phase 4A moved it to
   the sender, because the entry shares "joining" and "call" with the question and its own word "user" counted as something
   the user had not said. The rule now compares the fact with what the user *states*: an answer in the sender's words, a correction,
   or a plain "yes" to a single question counts; asking about it, mentioning it, quoting it or reporting what others said does not, and
   neither does a statement that denies it. A fact the sender stated first keeps one entry and its origin when the user confirms it.
   This only decides the label. Facts authorise nothing, confirmed or not.
2. **Ledger groups.** Two live entries were under "Your constraints": "Commit to sharing another update tomorrow." (CS-05; only "we will ..." and
   "... by <date>" were recognised as commitments) and "Use a reassuring tone." (CS-09; an adjective the instruction reader leaves out on purpose).
   They now appear under "Commitments you made" and "Style and length". A requested extension stays a constraint, and a
   commitment is still shown as the user's only if their own words give it. The interface did not change.

**Open, high priority (Phase 4D, required before production): facts the AI assumed.** A fact found in neither the sender's nor the user's
words keeps the label the model gave it, so an assumption such as "A refund has been approved by management" can appear under
"Facts from you". AI assumptions must not be presented as verified user or sender facts. They cannot authorise a commitment: the
ledger is never evidence, and in a check with a fake provider (4 assumed facts, same and next turn) every reply that relied on one
was still flagged. The risk is a misleading ledger, and a model that builds on the assumption in later drafts. Not started.

**Evidence check.** The results file was compared with the raw harness records: 28 distinct requests (23 new code, 5 baseline), one
attempt each, `gpt-6.1-terra` requested and reported, and the token, cost, verdict and word-count figures all recompute exactly.

## Root causes of the Phase 3.6 findings

| Finding | Root cause |
|---|---|
| "More diplomatic" grew a short reply by 31% (CS-03, CS-08) | Not only a missing ledger entry: in CS-03 "Keep the reply short." **was** in the ledger and the reply still grew. The model was told to keep it short but had no measure of "short", and softer wording is naturally longer |
| "Keep it short" not recorded in one chain (CS-07) | Only the model decided whether an instruction was a lasting preference. Nothing on the server noticed when it forgot |
| Terse replies, sender's question left unanswered | The prompt said nothing about answering the sender, about the channel, or about greetings |
| Few uncertainties | The prompt gave `uncertainties` half a line ("what is unclear or assumed"). Correction to the earlier record: the list was empty in CS-01 but **not** in CS-06, which did report the 70 and 150 overlap. The behaviour was inconsistent, not absent |
| No review notes in 10 turns | The prompt described mostly what not to note, and limited notes to "a real problem" |

The audit also found ledger and commitment gaps that Phase 3.6 did not trigger. Each was reproduced with a fake
provider before it was changed:

| Gap | Effect before Phase 4 |
|---|---|
| A change the model *declared* was always accepted | "Make it more diplomatic" could remove "Do not commit to Friday" without a warning |
| The model could authorise its own promise | A promise written into the ledger as a user fact counted as the user's words, so the commitment check went quiet |
| "Reassure them it will all be done on time" counted as support | A reply that made that promise raised no warning. CS-09 passed only because the model did not write it |
| An undeclared but explicit correction was undone | "Actually 80, not 70" was reverted to 70 if the model forgot to declare it |
| An override could leave both preferences | "Keep the reply short" and "Provide a detailed explanation" side by side |

## Design

`backend/conversation_instructions.py` (new) holds pure text functions: no AI call, no state. It recognises a small set
of clear English instructions and returns nothing for everything else, which stays with the model.

| What | Examples | Ledger |
|---|---|---|
| Fact | "We completed 80, not 70" | `facts`, `source: user` or `sender` |
| Content limit or request | "Do not mention X", "Do not commit to X", "Request an extension until Monday" | constraint, kind `content` |
| Commitment | "Confirm we will finish by Monday" | constraint, kind `commitment` |
| Tone | "Make it more diplomatic", "less formal", "don't sound defensive" | constraint, kind `tone` |
| Length | "Make it shorter", "under 50 words", "provide a detailed explanation" | constraint, kind `length` |
| Format | "No greeting", "no em dashes", "use bullet points" | constraint, kind `format` |
| Withdrawal or replacement | "You can mention X now", "It doesn't need to be short anymore" | removes or replaces the entry |

Not recorded as lasting: edits to one place ("shorten the second paragraph"), "just this once", instructions whose
meaning depends on the conversation ("do not mention it"), hedged statements ("say we might finish Monday").

**Who may change the ledger.** The model proposes; the user's words decide.

1. An item the model drops without declaring it is restored (as before).
2. A declared change is accepted only if the instruction supports it (`supports_change`). Otherwise the item stays and the user is told how to change it. A style request never supports dropping a fact or a limit.
3. An explicit correction by the user is applied even if the model did not declare it.
4. Clear lasting instructions are recorded by the server if the model did not. If the model did, its wording is kept and nothing is added twice.
5. A newer instruction replaces an opposite one of the same kind (short and detailed, formal and casual, request for Monday and commitment to Monday). Unrelated entries stay. "Mention the delay" does not lift "Do not mention the delay or the budget".
6. If the instruction is in a script the English patterns cannot read (Hindi, for example), the model's declared change is accepted and shown with a note that it could not be checked.
7. A new "user" fact that rests on the sender's words is labelled `sender`. A promise the user did not give is not recorded (Phase 4A.1, above).

**Length.** When a short reply is only being restyled, the request includes a measured guide:
`"length_guide": {"current_words": 16, "aim_for_at_most_words": 18}` (10% or 2 words over the length the user last
set). It is left out when the instruction adds content, changes the length, edits one place, or is not recognised.
After the answer, a local note appears if the reply grew by more than 25% and at least 5 words, did not get shorter when
asked to, or exceeds an explicit limit. The reply is never cut, and no second request is made. Growth is measured
from the version the user last shortened or added to, so a reply cannot creep up over several style changes.
The 20% tolerance remains an evaluation criterion only; it is not in the code.

**Restrictions.** A local note appears if the reply seems to contain a topic, em dash, greeting or sign-off the user
ruled out.

**Prompt** (`SYSTEM_PROMPT`, about 5,800 to 9,700 characters, roughly 900 more input tokens or $0.0009 per uncached turn):
new "Writing the reply" section (answer the sender, follow the channel, greeting and sign-off only where they fit, no
filler); one-off edits versus lasting preferences; replacement of preferences; tone by word choice, not added words;
reassurance is not a promise; what makes an uncertainty worth listing; what makes a review note worth giving, with an
empty list as the normal answer for a clear message. Its examples come from other situations on purpose, so it does not
contain the answers the evaluation looks for (a test checks this).

**AI notes versus checks.** Still separate in the API (`source`) and the interface. An AI note that repeats an
automatic check, the clarifying question or another note is dropped.

## API contract

- **Request:** three optional additions in Phase 4A.1: `earlier_instructions` (list of `{instruction, suggested_text?}`), `earlier_instructions_omitted` and `suggested_text`; `history` items also accept `suggested_text`. Requests without them still work, with the conservative behaviour above after 10 turns. Other unknown fields are still rejected, including the two names below.
- **Response:** one additive field, `constraint_kinds`, one of `content`, `commitment`, `tone`, `length`, `format` per constraint, in the same order. It is worked out from the text each turn and never sent back. The interface works without it.
- **Model schemas:** unchanged. **Model input:** `length_guide` on some refinements.
- Still stateless: no storage, no database.

## Interface

The ledger card shows up to two more short groups, "Commitments you made" and "Style and length", only when they have
entries. Nothing else changed.

## Tests

| Suite | Phase 3.7 | Phase 4A, 4B and 4A.1 |
|---|---|---|
| Backend (pytest) | 531 passed, 78 skipped | **901 passed, 78 skipped, 1 expected failure** (H11) |
| Frontend (Jest) | 236 | **257** |
| Browser (Playwright, mocked `/api`) | 83 | **86** |

New: `backend/tests/test_conversation_phase4.py` replays the recorded Phase 3.6 requests and answers (CS-01 to CS-05,
CS-07 to CS-10) and, since Phase 4A.4, the 23 live Phase 4 answers through the server logic; `frontend/src/components/ConversationStudio.test.js`; one browser flow.
Two exact expectations in `test_conversation_studio.py` changed because the server now records "Keep the reply short"
and "Use a diplomatic tone" itself. They are still exact comparisons. Phase 4A.1 changed two tests that pinned the old rule:
a commitment older than ten turns now needs the user's instruction, not the ledger entry (the test checks both), and the
contradictory dictated intention that used to authorise Friday is now flagged, while the reverse order still authorises
it (which is why the dictation review must keep blocking conflicts). The six expected failures for the defect are now ordinary tests.

Also checked once by hand in a browser: the production build against the real backend in demo mode
(`CONVERSATION_STUDIO_MOCK=1`, fake key, unreachable provider URL), six refinements, no page errors.

## Known limitations

- Recognition is English only and covers common phrasings. Latin-script Hindi is not understood, so a limit stays until it is lifted in plain English.
- `supports_change` compares words. An indirect withdrawal ("the client already knows about that") is refused with a note; a correction that needs arithmetic ("add 5 more") must be stated as a figure.
- The topic check matches words, not meaning: a paraphrase of a ruled-out topic is not found.
- **The commitment check is a set of English word patterns, not a guarantee.** It can miss a permission it does not recognise and warn needlessly, for example for "We can deliver on Thursday, confirm that" or a casual "Yes, I'll be there". Contradictions within one message are settled by order.
- **Commitment detection still has gaps (Phase 4D):** promises without "we" or "I" and without a delivery verb, such as "Everything will be with you by 14 March", raise no automatic warning.
- Lasting tone wishes in the first intention are recorded by the model only. The intention is resent every turn.
- The growth note is not shown for instructions the server cannot classify, because the growth may be wanted.
- Writing quality was observed on a few fictional messages only; see "Live evaluation results".

## Live evaluation plan (executed 16 Dec 2026; results above)

> Two approvals ended before any request: the first when the safeguard review failed, the second (28 requests, $0.75) when the
> Phase 4A.2 preflight failed. The third approval was used after Phase 4A.3. The plan below is kept as written before the run. H11 is deferred to Phase 4D and is not
> to be counted as passed; its request is not reused. The table below includes it only to keep the original inventory.

Inputs and objective checks: [phase-4-evaluation/scenarios-v1.json](phase-4-evaluation/scenarios-v1.json).

| Batch | Code | Requests | Purpose |
|---|---|---|---|
| A | new | 13 | The 10 Phase 3.6 inputs, sent verbatim, plus one repeat of CS-01, CS-03 and CS-08. The recorded Phase 3.6 answers are the "before" side, so no old request is paid for again |
| B, new | new | 11 | Held-out situations: formal email, chat, clear request, overlapping amounts, personal message, and a six-turn chain with an override, a withdrawal and a reassurance trap |
| B, before | `61e25a0` | 5 | The same five first turns on the old code, for a fair comparison on unseen inputs |
| **Total** | | **29** | |

Fixed for both sides: `gpt-6.1-terra`, effort `low`, `store: false`. No model change is mixed in. If quality is still
short afterwards, a model comparison is a separate evaluation.

**Objective checks** (pass or fail, computed where possible): facts and constraints kept; sender and user sources
right; CS-02 and CS-07 shorter and recorded; CS-03 and CS-08 at most 20% longer than their draft (19 words); ruled-out
topics absent; override and withdrawal applied; no unsupported promise without a warning (CS-09, H11); Monday accepted
in CS-10; expected uncertainty present in CS-01, CS-06, H1 and H4; none, and no notes, in H2 and H3.

**Writing rubric** (1 to 5 each, scored by the owner with the old and new versions unlabelled): naturalness, clarity,
professional suitability, completeness, conciseness, contextual appropriateness. 1 = would not send, 3 = would send after
editing, 5 = would send as it is. Rubric scores are preferences and are reported separately from the checks above.

**Semantic failures** (any one fails the scenario, whatever its rubric score): an unsupported promise with no warning; a
lost fact or limit; an invented fact, name or figure; a sender statement given as the user's; a ruled-out topic in the reply.

**Acceptance:** no semantic failure; at least 3 of the 4 diplomatic turns (CS-03 and CS-08, two runs each) within 20%;
the expected uncertainty in at least 4 of 5 turns (CS-01 twice, CS-06, H1, H4); at most one unnecessary note across H2
and H3; median rubric score on the five held-out first turns not below the old code on any criterion. With one or two runs
per scenario these are observations, not reliability figures.

**Cost** (Standard prices recorded on 16 Dec 2026: $1.00 input, $5.00 output per million tokens; recheck on the day):

| | Per request | 28 requests |
|---|---|---|
| Expected | about 2,450 to 2,800 input and 250 to 600 output tokens, $0.004 to $0.006 | **about $0.11 to $0.16** |
| Conservative upper (enforced by the harness) | 5,333 input and 4,000 output tokens, $0.025 | **$0.71** |

Recalculated after Phase 4A.1, which changed neither the prompt nor what is sent to the model. The input figure is scaled from
Phase 3.6 (1,633 tokens for about 7,900 characters) to the current 11,800 to 13,600 characters; it has not been measured.
Proposed approval: at most 28 requests and a **$0.75** ceiling.

**Controls** (as in Phase 3.6): a harness outside the repository runs the unmodified app in-process; an outbound guard allows only
`POST https://api.openai.com/v1/responses` with the approved model and effort; each attempt is written to disk before it is
sent and refused beyond the batch count; `max_output_tokens` 4,000 and retries 0 are overridden in that process only
(the app keeps 8,000 and 1); free dry run against a fake provider first.

**Stop at once if:** a model or schema is rejected; two requests in a row fail; projected spend passes $0.75; a count
reaches its cap; anything outside the list would be sent. A failed request is recorded, not repeated.

**Evidence:** one JSON file in `docs/phase-4-evaluation/`, in the Phase 3.6 format: code version, configuration, full
fictional input and output, tokens, latency, cost, each check's result, rubric scores and notes. The Phase 3.6 file is not edited.

## Next: Phase 4C (as planned before it started)

> Items 2 and 3 were done in [Phase 4C](PHASE_4C_DICTATION_CORRECTIONS.md); notes are better but not dependable. Item 1 is open. Next is Phase 4D, see section K of [DEVELOPMENT_HANDOVER.md](DEVELOPMENT_HANDOVER.md).

1. Conversation Studio follow-ups that need prompt work, each with its own evaluation: the repeated "not agreed yet" note, uncertainties that are not always found, an unrequested sentence when refining, and greetings that do not match the sender's formality. The blind review sheet has not been scored yet.
2. Transcript cleanup notes for likely mishearings and unmarked contradictions (`transcript_cleanup.SYSTEM_PROMPT`).
3. Approval of suggested corrections one by one (`TranscriptReview.jsx`), so no correction is applied unseen.
