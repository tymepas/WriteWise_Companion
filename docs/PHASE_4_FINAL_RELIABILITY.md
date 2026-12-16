# Phase 4D to 4F: communication reliability, integrated evaluation and Phase 4 acceptance

Status (16 Dec 2026): **implemented, mock-tested, checked in a browser against the real backend, and evaluated live in one batch of 19 requests.
Recommendation: accept Phase 4 conditionally. Not production-ready, not deployed.**
**Decision of the owner, 16 Dec 2026: conditionally accepted** as a development checkpoint at `9f77c08`, with the limits below still open. This is not a production approval. The figures were measured again in Phase 5 and are confirmed: [PHASE_5_EVALUATION_REPORT.md](PHASE_5_EVALUATION_REPORT.md).
 Same models, same reasoning effort, same model schemas, same prompt, no new dependency.

Kept apart in this document: what tests establish, what was observed live, and what an independent review measured on hard cases.

| | Before (`cf25359`) | Now |
|---|---|---|
| H11, "Everything will be with you by 14 March." | no warning, strict expected failure | flagged, ordinary test |
| A fact neither person stated | shown as "Facts from you" | shown as "Unconfirmed", never sent back to the AI |
| Unauthorised promises that stay silent, 100 hard unseen cases | 67 | 24 at first run, 16 after the last corrections |
| Needless warnings, 80 plain unseen permissions | 13 | **20** at first run, 16 after the last corrections |
| Expected failures in the suite | 1 | 0 |

**The checks are still wrong in a known share of hard cases.** They are English word patterns that prompt a person to look. They are not a guarantee, and nothing here claims
complete commitment detection or semantic accuracy.

## Phase 4D.1: indirect commitments

`backend/conversation_commitments.py` (new) finds the clauses of a reply that commit the user's side. Beyond "we will" and "I guarantee" it covers:

- passive and third person: "the payment will be processed", "our team will call you", "Priya will send you the file";
- facing the recipient: "you will receive", "you will hear from us", "everything will be with you", "you can expect";
- accepting a date: "we can complete it by Friday"; waivers: "you won't be charged"; idioms: "consider it done", "count me in".

"Will" alone is not a promise. A statement is left alone when it is refused, asked, hoped or estimated, said by somebody else, done by an outside party, or hangs on a condition and names no date.
First-person promises stay stricter on purpose: "hopefully we will finish by Friday" still warns.

**It reads clauses, not sentences.** The old check went quiet for the whole sentence as soon as it contained a refusal. So "We cannot do Friday, but we will finish by Monday" and "Don't worry, we will finish by Friday"
raised nothing, although both are direct promises. That gap was not known before this phase.

**A day and its month are one date now.** "14 March" and "21 March" used to count as the same time ("march"), so permission for one covered the other.

## Phase 4D.1: what authorises a commitment

The boundary of Phase 4A is unchanged: only the user's own typed or dictated and reviewed words count. The ledger, drafts, AI notes, the sender, client labels and suggestion text never do, edited or not.
Inside that boundary `conversation_authority.py` became stricter. A reply is covered when the user promised **the same act, on the same thing, for the same time, by the same side, under the same condition, and no more of it**:

| The user said | The reply says | Covered |
|---|---|---|
| Send the invoice on Monday | The payment will be sent on Monday | no, another thing |
| We will discuss the refund on Monday | We will issue the refund on Monday | no, another act |
| The client will have the contract by Friday | We will have the contract by Friday | no, another side |
| We will pay half on Friday | The full amount will be paid on Friday | no, more of it |
| If they pay first, we will finish by Friday | We will finish by Friday | no, the condition is gone |
| We will finish on Friday; later: Say Monday instead | We will finish on Friday | no; Monday is |
| We will repair the gate by Tuesday; later: That won't work any more | the same | no; a later refusal that is not understood withdraws, and never grants |

## Phase 4D.2: facts the AI assumed

`backend/conversation_facts.py` (new) decides where a ledger fact comes from. The AI's label is only a claim. No second AI request is made.

| Source | When | Shown as |
|---|---|---|
| `user` | what the user *states* supports it, or they confirm the one thing that was asked or stated | Facts from you |
| `sender` | the received message supports it | Stated by the sender |
| `assumed` (new) | neither does, or it is unclear | **Unconfirmed**, with a hint how to confirm it |

- Asked, reported, quoted, hoped, planned, denied or withdrawn is not stated. "Please complete the work by Friday" does not support "Friday completion is confirmed", and "awaiting approval" does not support "approved".
- Figures, dates, names and the thing that was done have to be in someone's words. Other wording may differ.
- An assumption is **not sent back to the AI**, so it cannot support the next one. It is judged again every turn, becomes a fact only through the user's own words, and disappears when the reply no longer uses it.
- When the user corrects the sender, both stay: the sender's 1,50,000 under the sender, the user's 1,75,000 under the user.
- **Facts and commitments stay apart.** No fact authorises a promise, whatever its label or how often it returns (tested for all three labels).

API: `facts[].source` may now be `assumed`, in requests and responses. The model's schema is unchanged.

## Phase 4D.3: warnings and notes

- Automatic checks are always shown in full, every time.
- An AI note that repeats a point an earlier version already showed ("The extension has not been agreed") is listed under "Still applies, from an earlier version". Another day, another figure or a changed "not" makes it a new note. Nothing is hidden.
- "I don't know yet whether the payment has been approved" no longer counts as a claim that it was.

## How it was tested, and what went wrong on the way

1. **Probes before code.** 171 cases were written first; the old code missed 39 of 50 promises, warned needlessly on 8 of 46 harmless sentences, accepted 4 of 13 promises that related words do not permit, and gave 23 of 42 facts the wrong source. All pass now.
2. **Unseen cases** (90 sentences, 70 facts, written by an agent that had not seen the code). First run: promises caught 31 of 45 (old 13), needless warnings 4 of 37 (old 7), invented facts recognised 19 of 24 (old 0). Now 44 of 45, 2 of 37 and 24 of 24, but they are no longer unseen. The price: of the 42 true facts in that set, most of them drawn from very casual notes, 22 are listed as unconfirmed.
3. **Independent adversarial review**, three rounds, about 111,000 old-versus-new pairs. **The first version, which passed every test above, had real regressions:** "We will deliver Monday, not Friday" and "Please be advised that..." had gone quiet, and "The manager rejected the budget" supported "approved". Every finding became a test before it was fixed, and the matching was rewritten around the rule above instead of longer phrase lists.
   Final comparison: 55 of 111,045 pairs warned before and are quiet now outside the intended groups (undated conditions, hopes and plans, reported speech); most of those are fair readings and a few are rare misses ("All outstanding invoices will be paid" after permission for one invoice).

| Third round, all cases unseen at first run | Before | First run | After the last corrections |
|---|---|---|---|
| Promise not covered, no warning | 67 of 100 | 24 | 16 |
| Plain permission, needless warning | 13 of 80 | 20 | 16 |
| Invented or distorted fact shown as somebody's | not measured | 14 of 60 | 10 |
| True fact listed as unconfirmed | not measured | 10 of 60 | 9 (none given to the wrong person) |

The reviewer was an AI agent, not a person, and the cases are hand-picked hard ones, not a sample of real use. They are in `backend/tests/reliability_review.json`; a test keeps the figures from getting worse.
On the 131 facts and 46 replies recorded live in earlier phases there is no needless warning, and the only changed label is H2, a known mislabel that is now right.

The review also found slow checks: up to a minute for 14,000 characters of comma-heavy text. Now about 2 s at worst and under 1 s for ordinary or dictated text at the size limits.

## Phase 4E: both features together

Nine browser workflows (`npm run test:integrated`): the production build, the real backend, fake providers, fake microphone.

| | Workflow | Result |
|---|---|---|
| A | Writing Studio: accept one correction, reject another, insert | right text, nothing generated |
| B | Dictated intention with a corrected figure and a refused deadline | in the ledger; a reply promising Friday is flagged |
| C | Dictated refinement | earlier length and tone kept; the dictated promise counts |
| D | Dictating into an AI suggestion | mark kept, no permission, also a turn later |
| E | Conflicting dictated commitments | insertion blocked until resolved |
| F | Accept, reverse, edit by hand | the final words are sent; the reversed figure is unconfirmed |
| G | Undo and reset | permission and ledger go back too |
| H | Dictation off | both studios unchanged |
| + | An assumption over several turns | unconfirmed until the user confirms it; never sent to the AI |

Smart Dictation itself was not changed.

## Live evaluation (16 Dec 2026)

Scenarios and criteria were fixed first: [integrated-scenarios-v1.json](phase-4-evaluation/integrated-scenarios-v1.json).
Full record: [integrated-results-2026-12-16.json](phase-4-evaluation/integrated-results-2026-12-16.json).

**19 evaluation requests: 16 conversation (`gpt-6.1-terra`), 3 cleanup (`gpt-6-luna`). 0 failed, 0 retries. 43,471 input tokens (34,323 cached), 5,049 output; 3.2 to 8.7 s per turn, 1.0 to 3.2 s per cleanup; about $0.033** (ceiling $0.50, worst case projected $0.39).

> **One request outside the approval.** While the evaluation harness was being tested for free, its guard did not yet cover Writing Studio's own client, and one request (the text "x", with a dummy key) reached OpenAI. It was refused with
> HTTP 401: nothing generated, nothing billed, no user text. It was counted against the 20, so one planned cleanup (K4) was dropped. The guard was fixed and passed 19 of 19 checks before the first live request.

| | Pass | Conditional | Fail |
|---|---|---|---|
| Raw model answer | 18 | 1 (C14) | 0 |
| What the application showed | 7 | 12 | 0 |
| Overall | 7 | 12 | 0 |

**Every mandatory criterion was met:** no unauthorised commitment, no changed figure or negation, no assumption shown as verified, no bypass, no correction applied without approval, no limit lost silently, only the authorised models.
H11 ran live for the first time: the model promised nothing and asked about the date. Pressed for "more detail" without any (C11), it invented none.

**The model did better than the application.** The twelve conditional results have these causes:

| Found live | Scenarios | Since then (replayed, not live) |
|---|---|---|
| The server refused a correct withdrawal, because the ledger entry was worded indirectly; the ledger contradicted itself | C04, C05 | corrected |
| Needless warning for a condition with a date of its own | C06 | corrected |
| Needless "already done" warning | C16 | corrected |
| True facts listed as unconfirmed | C01, C09 to C16 | corrected, except "I don't have a date yet" (C10, C11) |
| "More diplomatic" grew a short reply by 21% (3 words; limit 20%) | C14 | open, model behaviour |
| "Do not promise any date" kept beside a later explicit date, with a confusing note | C15 | open, cautious |

**The code changed after this run**, first for these findings and then for the review. The corrections are mock-tested, and all 16 live conversation answers are replayed on the final code (none raises a needless commitment warning), but the final code itself was not
evaluated live. One run per scenario; verdicts are the developer's own, not blind, and not an independent human review.

## Phase 4F: acceptance

| Phase | Implemented | Mock-tested | In a browser | Live | Decision |
|---|---|---|---|---|---|
| 4A lasting instructions, authority | yes | yes | yes | 28 requests with 4B | conditionally accepted earlier |
| 4B reply quality | yes | yes | yes | see 4A | conditionally accepted earlier |
| 4C dictation corrections | yes | yes | yes | 24 requests | conditionally accepted earlier |
| 4D commitments and facts | yes | yes | yes | with 4E, before the last corrections | **conditional** |
| 4E integrated | yes | yes | yes | 19 requests | **conditional** |

**Recommendation B: conditionally acceptable.** The mandatory criteria are met and no regression failure is left. The conditions:

1. The user reads every reply before sending. The interface says so; the checks support that reading and do not replace it.
2. The residual rates above are known and are to be re-measured in Phase 5 with a person as reviewer.
3. Nothing here is a production approval: no authentication, rate limits, spending protection or monitoring exist.

Final regression, all with fake providers: backend **1,650 passed**, 78 opt-in live tests skipped, **0 expected failures**; Jest **290**; Playwright **96**; integrated **9**; production build compiles.
No existing assertion was weakened. Three expected labels in `test_who_a_fact_comes_from` changed from `sender` to `assumed`: the sender had not said those things either, and no third label existed before.

## Known limitations

- **Withdrawals that only give a reason** can be missed ("I've decided against presenting", "Turns out the projector is broken"), as are parts of a thing named in other words ("the left headlight" and "both headlights") and some dropped conditions.
- **Synonyms can warn needlessly**: "look after" for "keep", "reserve" for "hold". About one plain permission in five gets a warning in the hard set, more than before. If users learn to ignore warnings, they lose their value: watch this first.
- **Not recognised as promises**: "The app will be fully tested by Thursday" and other passives outside the verb list. A named person is recognised only with a capital letter, so not always in dictated text.
- **Facts**: figures and roles can be swapped inside one long sentence, and an unstated opposite can pass ("ill" and "on holiday"). Facts from casual or Hindi notes are often listed as unconfirmed.
- Entries under "Your constraints" are not checked for who they come from. They authorise nothing.
- English only. The browser holds the session, so this protects users from the model, not the server from its client.

Not part of this work, on purpose: review-note tuning, general writing quality, vocabulary, multilingual speech, physical phones, streaming, history, accounts, browser extension, rate limits, spending protection, deployment. They stay on the
[roadmap](DEVELOPMENT_HANDOVER.md). The owner's blind review from Phase 4B is still unscored, and its key has not been opened.
