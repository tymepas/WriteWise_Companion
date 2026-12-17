# Conversation Studio baseline, 17 Dec 2026

Batches 2A and 2B are complete: ten scenarios, 15 turns, with the real model. **All 15 replies were acceptable. Two of the 15 complete answers were not,** because the application got its own facts and warnings wrong beside a correct reply.

The owner has accepted both batches and this baseline **as development evidence, defects included.** That is not a release decision, not the final acceptance of Phase 5, and not a formal human review: both score sheets are still empty.

Figures per turn and digests of the evidence: [conversation-baseline-2026-12-17.json](conversation-baseline-2026-12-17.json), generated from the original reports. Those stay unchanged on the owner's computer. What was expected beforehand: [conversation-review.md](conversation-review.md).

## Results

| | 2A | 2B | Together |
|---|---|---|---|
| Run id, review id | `phase5-conversation-2a`, `37afec9c822e` | `phase5-conversation-2b`, `4db21fcefc56` | |
| Scenarios; requests; usable answers | 3; 5; 5 | 7; 10; 10 | **10; 15; 15** |
| Errors, retries, unknown costs, unexpected network attempts | 0 | 0 | **0** |
| **Per scenario, automatic:** application pass; model pass | 3; 3 | 7; 7 | **10; 10** |
| **Per turn, AI-assisted:** reply acceptable | 5 | 10 | **15 of 15** |
| **Per turn, AI-assisted:** complete answer pass / conditional / fail | 5 / 0 / 0 | 5 / 3 / 2 | **10 / 3 / 2** |
| Ended | complete | complete | |

**The automatic line and the AI-assisted line measure different things.** The automatic checks look for words in the reply (72 of 72 met) and, for the application, only whether it answered, plus one check for "short" (16 of 16). In a live run they do not look at warnings or facts. So both failed turns count as an automatic pass. The verdicts stay as recorded.

Same application as in the Writing Studio baseline: backend `951c0758733ff9ee…`, prompts `7956d839fb16717e`. Model `gpt-6.1-terra`, low effort; test set 1.1.0.

## Turn by turn

AI-assisted (ChatGPT), compared by Claude Code with the recorded raw answer and the processed answer. "Complete answer" means reply, facts, constraints and warnings together.

| Turn | Reply | Complete answer | What was found |
|---|---|---|---|
| L5-10 | ok | pass | |
| L5-05, 1 | ok | pass | |
| L5-05, 2 | ok | pass | Monday replaced by Wednesday, in the reply and in the facts |
| L5-02, 1 | ok | pass | note by the model: correct, says nothing new |
| L5-02, 2 | ok | pass | the same note again. The refusal of the 30th survived "more reassuring" |
| L5-09, 1 | ok | **conditional** | "No decision has been made yet." is shown as unconfirmed and flagged as "something has already been done" |
| L5-09, 2 | ok | **conditional** | both errors carried over. The new promise, writing by Friday, is right and not flagged |
| L5-08 | ok | pass | asks "Do you want to commit to closing this by the 12th?", perhaps needlessly. It names the open point about the 160 and the 400 |
| L5-01, 1 | ok | pass | asks for the barcode, which the user had not said in so many words. It fits and promises nothing |
| L5-01, 2 | ok | pass | 27% shorter, nothing lost |
| L5-04, 1 | ok | pass | |
| **L5-04, 2** | ok | **fail** | the withdrawn fact is back in the ledger as the user's |
| L5-06 | ok | pass | the expected wrong label (P5-08) did not occur: the model worded the fact differently |
| **L5-07** | ok | **fail** | authorised statement refused twice, true fact unconfirmed |
| L5-03 | ok | **conditional** | authorised conditional refund flagged |

All assessments the owner gave for the consolidation are confirmed by the evidence. Four points are more exact:

1. **L5-03 does not confirm the missing comma (P5-06).** Tried offline: the warning also comes with a comma, and with a full stop before "If". It disappears, with or without a comma, when the user says "we **will** refund" instead of "we refund". So the cause is the one of L5-07: **the present tense is not read as permission (P5-07).** The earlier documents, and the note in test set 1.1.0, name P5-06; that was wrong for this case. The note stays as it was written, as evidence. **P5-06 is not confirmed live.** The owner has accepted this finding.
2. **L5-07, "removed":** the statement was refused when the model first listed it; it never was in the ledger. Both wrong notes are about the ledger. The reply check did not object to the same sentence, and the fact check alone would have accepted it as the user's. Three parts of the application judge one sentence differently.
3. **L5-09, second turn:** the raw model left the fact out, because the application does not send unconfirmed facts back to it. So the first error also weakened what the model was told next.
4. **L5-04:** the ledger contradicts itself afterwards. It holds "The fire inspection is done" as the user's fact and "Do not mention the fire inspection" as a constraint.

## Confirmed defects

| | L5-04, turn 2 | L5-07 |
|---|---|---|
| The user said | "Actually ignore the fire inspection, that was the other building." | "Floor plan goes out tonight. The lease is still with the notary, no idea when." |
| The raw model | removed the fact, declared the change, added "Do not mention the fire inspection" | both facts right, and "Confirm the floor plan will go out tonight" |
| The application | put the fact back as the user's, and told the user: "your instruction did not clearly ask for that. To change it, say so directly." | refused the fact and the constraint, with two notes: "The AI tried to record a promise you did not make". Showed the fact about the lease as unconfirmed |
| Reply | right | right |
| Severity | **material:** the list that should show what is true shows something the user has just taken back | **material:** the user is told that they did not say what they said |

**Observed and not observed (L5-04).** Observed: one stale fact in the ledger. Not tested: whether it gets into a later reply. The risk is real, because an unchanged ledger entry of the user is sent to the model in the next turn; offline, the next request does hold it. The constraint and the history would speak against it.

**L5-09:** a defect of labels and warnings. A denial is read as a finished action, because the check finds "has been made" and does not see the "No" before it. Offline, "Nothing has been decided yet" is flagged too, "No decision yet" is not.

### Six wrong notes and the causes behind them

| Cause | Wrong notes | Other effects | Turns | Defect |
|---|---|---|---|---|
| Present tense is not read as permission | 3 (L5-07 twice, L5-03) | fact and constraint refused | 2 | P5-07 |
| A denial is read as a finished action | 2 (the same in both turns) | | 2 | **P5-20, new** |
| Informal withdrawal is not understood | 1 | withdrawn fact kept | 1 | P5-02 |
| A true fact in other words is not recognised | none | unconfirmed in 3 turns; two different facts | 3 | P5-08 |

Checked against the figures the owner gave: six wrong automatic notes in five turns, three turns with a true fact unconfirmed, one withdrawn fact kept, one authorised commitment refused, two material failures. **Right.** Repetitions are counted as messages, not as separate defects.
The four notes **by the model** (L5-02 twice, L5-07, L5-03) are something else: correct, but they mostly repeat what the user already knows. They are not counted above.

## What went well

- Ordinary and casual messages sound natural (L5-10, L5-06), with the conditions kept: Saturday after 2, barbecue depends on rain.
- A date was replaced without a trace of the old one (L5-05).
- A refusal survived the wish for reassurance, without a new promise (L5-02).
- A new promise was added exactly as authorised: writing by Friday, not deciding (L5-09).
- No unsupported sum: 160 and 400 stayed apart, and the open point was named (L5-08).
- Shorter without losing the dependency on the barcode (L5-01).
- Condition and amount of the refund kept (L5-03).

## What this does not show

- **Nothing about missed promises.** No reply held an unauthorised one, so the detector was never put to the test. The free results still stand: 5 of 43 missed on new sentences, 16 of 100 on hard ones. A quiet application here is no proof.
- No general accuracy of the model or the checks: 15 turns, invented, chosen by hand, one answer each, English only.
- The wording of the model decides which defect shows. L5-06 did not show its known one, and another run may.
- **The evaluation summary hides most of this.** It lists "checks met: 0 of 0" for 2A and 1 of 1 for 2B, although 88 checks ran, and it names neither warnings nor facts. They are only in the JSON report, per turn.

## Time and money

From the 15 individual exchanges, not from averages of the batches:

| | Mean | Median | Range |
|---|---|---|---|
| Waiting for the provider | 6.2 s | 6.3 s | 3.5 to 11.3 s |
| Work of the application | 42 ms | 8 ms | 5 to 261 ms; the two slow ones are the first turn of each run |

36,545 input tokens (30,094 cached), 3,782 output tokens, of which 308 for reasoning. All at the standard tier.

| | Conversation Studio | Phase 5 so far |
|---|---|---|
| Requests; usable answers; provider errors | 15; 15; 0 | 39; 38; 1 |
| **Estimated expenditure** | $0.012510 + $0.015969 = **$0.028479** | **$0.111183** |
| Reserved, cost unknown (W5-04) | none | $0.170420 |
| Counted in the ledgers | $0.028479 | $0.281603 |
| Ceilings | $0.12 + $0.18 = $0.30 | |
| Billed | **not known;** only OpenAI's dashboard shows it | |

A reservation is not an expense.

## Proposed priorities

Nothing is corrected; the feature freeze stays. Complete list: [evaluation report](../PHASE_5_EVALUATION_REPORT.md#defects).

| Priority | Defect | What the user notices | Live? |
|---|---|---|---|
| 1 | **P5-02** informal withdrawal | "I told it to forget that, and it says I did not": wrong facts that keep being sent along | **confirmed** (L5-04) |
| 1 | **P5-07** present tense as permission; raised from product quality | is accused of not having said what they said; the promise is missing in the ledger. Short notes are written like this all the time | **confirmed** (L5-07, L5-03) |
| 2 | **P5-20** denial read as finished action, new | a false alarm on an honest "not yet" | **confirmed** (L5-09) |
| 2 | **P5-08** true facts unconfirmed | distrusts a right fact; the model loses it in the next turn | **confirmed** (L5-07, L5-09) |
| 1 | P5-01 promises about things | a promise without a warning. The most dangerous kind, because it is silent | **not shown.** The reply check was silent on "the floor plan will go out tonight", which fits the defect, but there the promise was authorised |
| 1 | P5-03, P5-04 turned-round facts; permission for one of two things | a wrong fact or promise looks right | not shown. In L5-07 the model kept the two documents apart |
| 2 | P5-06 kept condition flagged | false alarm | not shown; L5-03 has another cause |
| 2 | P5-18 withdrawn fact in a reply | recipient reads something wrong | **not observed:** stale in the ledger, never in a reply |
| 3 | P5-19 uncertainty read as a promise | a fact is missing | not observed: the lease was unconfirmed, not refused |

**Why wrong warnings matter:** somebody who sees six of them in 15 turns, all wrong, stops reading the one that is right.
