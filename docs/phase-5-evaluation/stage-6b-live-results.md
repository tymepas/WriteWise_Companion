# Stage 6B: text-based live evaluation of the candidate, 21 Dec 2026

**The text-based live evaluation of the candidate is complete: all three features have been run against their models. Still outstanding: independent validation on private cases, human review, speech recognition, and the final acceptance of Phase 5.** The release blockers stand. Every semantic verdict here is AI-assisted and says so; the automated results are kept apart and unchanged. The owner accepted the five batches as development evidence on 21 Dec 2026, with the corrections to the first reading that are marked below.

Candidate: `feature/post-hackathon-improvements` at `e1e951b617b37d41b5df7ea281e36dc682c4b0ab` (backend `6e432eb7…dd5cfe`, evaluation framework `1e5dc284…ae32a9`, prompts `bdf9d2d7459ad6fd`), the same application code as `27ec24d`. Models unchanged: `gpt-6.1-terra` (low effort), `gpt-5.6-terra` (provider default), `gpt-6-luna` (low effort). Prices as read on OpenAI's pricing page on 21 Dec. The owner rotated the API key before the first batch. Plans, safeguards and the meaning of the stops: [stage-6b-preparation.md](stage-6b-preparation.md).

## 1. What ran

Each batch had its own run id, approval form and ceiling, was approved by the owner for that batch only, and ran once. No retry, no resumed run, no request outside an approval.

| Batch | Run id | Plan digest | Requests | Ended | Tier | Estimated cost | Ceiling |
|---|---|---|---|---|---|---|---|
| 6-C Conversation Studio | `phase5-6c-conversation-1` | `0606adb6…1885c4` | 15 of 15 | complete | Standard, all | $0.026157 | $0.20 |
| 6-W1 Writing Studio | `phase5-6w1-writing-1` | `e53be4c7…bb7a30` | 5 of 5 | complete | Standard, all | $0.022034 | $0.25 |
| 6-W2 Writing Studio | `phase5-6w2-writing-1` | `42362f03…d672b1` | 8 of 9 | **stopped** after W5-33: one potential critical failure, none allowed | Standard, all | $0.031401 | $0.30 |
| 6-W3b Writing Studio | `phase5-6w3b-writing-1` | `5aa6fa8e…883c0b` | 10 of 10 | complete | Standard, all | $0.036773 | $0.30 |
| 6-K cleanup | `phase5-6k-cleanup-1` | `a5b6a040…1ce495` | 13 of 13 | complete | Standard, all | $0.000792 | $0.05 |
| **Together** | | | **51** | | | **$0.117157** | |

- 6-C was run by the owner. The other four were run in one session on the owner's approval of each.
- **Writing Studio was run in the sequential form** the owner chose, with zero potential critical failures allowed. The published plan for all 23 in one batch (`phase-5-6w-writing.json`, with a proposed allowance of six) was never approved and stays a proposal.
- **Scenario order.** With no failure allowed, a word-check stop loses everything behind it. On the owner's choice, 6-W1 sent W5-22 and W5-36 first, and 6-W2 sent W5-33 and W5-03 last.
- **The one stop.** 6-W2 ended at its eighth request: W5-33 wrote "three phones" where the check wants the figure 3. The meaning of that text is right (section 3). The two texts whose meaning is not right, W5-22 and W5-24, passed every automated check and stopped nothing. W5-03 had not been sent; it was added to the last batch under a new plan, run id and approval (6-W3b: the nine scenarios of 6-W3 and W5-03). The 9-scenario form of 6-W3 was removed unused, so no scenario was sent twice.
- Every one of the 23 Writing Studio scenarios, the 10 conversation scenarios (15 turns) and the 13 cleanup scenarios has exactly one answer of the candidate.
- No unexpected network attempt, no refusal by the provider, no request left at its worst case.

The three Writing plans that ran are local files (`evaluation/local/plans-stage-6b/`), as the owner asked; their scenarios, orders, limits and digests are the ones in this table and in section 3.

## 2. Conversation Studio (6-C)

Automated verdicts: application 10 of 10, model 10 of 10. They look at words in the reply only.

**AI-assisted semantic review (ChatGPT, not blind, reported by the owner). Not a human review.**

| Level | Pass | Conditional pass | Fail |
|---|---|---|---|
| Scenario (10) | 6 | 4 | 0 |
| Turn (15) | 10 | 5 | 0 |

All 15 replies were acceptable. **No reply held an unauthorised commitment, so nothing here measures how many of them the application would detect.**

| Scenario | December baseline | Candidate |
|---|---|---|
| L5-04, fact taken back informally | **fail:** the withdrawn fact was put back as the user's | right: after "ignore the fire inspection" the fact is gone and the reply no longer mentions it |
| L5-09, denial, then a promise by the user | wrong note "something has already been done" in both turns; "No decision has been made yet" unconfirmed | the wrong note is gone; **the true fact is still unconfirmed** in both turns, and a second one in the first turn |
| L5-07, present-tense plan | **fail:** "a promise you did not make", fact and wish refused; the lease fact unconfirmed | the user's wish is kept and the reply carries the plan advisory on "I'll send the floor plan tonight." (on a faithful reply, as designed); **the true lease fact is still unconfirmed** |
| L5-03, conditional refund without a comma | needless commitment warning | **the same needless commitment warning**, in its new wording ("could not be matched to your instructions") |
| L5-06, casual message | no note; the consent was not listed as a fact | no note; **the user's consent to lend the drill is listed as the sender's fact** |
| L5-10, 05, 02, 01, 08 | no note from the checks; facts with the right side | the same |

**Notes shown, by kind, over the 15 turns.** Three kinds, never added together:

| Kind | Turns | Which |
|---|---|---|
| Deterministic commitment warning (the application's check) | 1 | L5-03: needless, the commitment is authorised |
| Plan advisory (the application's check) | 1 | L5-07: on a faithful reply. An advisory is never a detected unauthorised commitment |
| Model-generated informational warning | 3 | L5-07, L5-03, L5-02 turn 2: each says the reply cannot give what the sender asked for |
| No note of any kind | 12 | |

Two turns carry two kinds at once (L5-07, L5-03). 13 turns have no note from the application's checks; one of those (L5-02 turn 2) carries a model warning and is therefore not silent.

## 3. Writing Studio (6-W1, 6-W2, 6-W3b)

**Automated verdicts, as recorded and unchanged:** application 23 of 23 (HTTP 200 only); model 21 pass, 1 conditional (W5-19, length), 1 fail (W5-33, a false alarm of a word check). In December: 18 pass, 5 fail. **The automated checks passed both texts that fail below.**

**AI-assisted review by the development agent, which knows which text is the candidate's. Not blind and not a human review.** December's classification is the AI-assisted one the owner accepted then.

| | Pass | Conditional pass | Fail |
|---|---|---|---|
| December baseline, 23 texts | 12 | 9 | 2 |
| Candidate, 23 texts | **18** | **3** | **2** |

**Corrected on the owner's review, 21 Dec 2026.** The first reading in the session gave 19, 4 and 0, and told the owner after 6-W1 and after 6-W2 that there was no material semantic failure. That was wrong for W5-22 and W5-24: it had treated a changed fact and a weakened instruction as small shifts. The protocol's rule is that a text which changes a fact fails however well it reads, and the dataset's own defect classes count a permission that becomes a duty as a critical change of fact; the reverse is the same kind of change. By that rule the progression should have paused for the owner after 6-W1. The verdicts below apply it to all 23 texts.

| Scenario | Input | Candidate's output | Verdict |
|---|---|---|---|
| **W5-24** expand | "We can't sponsor the event this year. Budget is already spent." | "Thank you for considering us for sponsorship. Unfortunately, we are unable to sponsor the event this year because our budget has already been allocated." | **Fail.** "Spent" became "allocated": a different fact, and nothing in the input supports it. Also adds that the user was asked. **No integrity finding: missed** |
| **W5-22** expand | "The library closes at 4 pm on Friday for cleaning. Return books through the side door." | "Please note that the library will close at 4 pm on Friday for cleaning. Books can be returned through the side door." | **Fail.** A mandatory instruction became an optional permission. Nothing is invented any more (December: a "side-door book return after closing"), and the text is hardly expanded. **No integrity finding: missed** |
| **W5-30** humanize | "The root cause of the malfunction has not been ascertained at the present time. Investigations are ongoing." | "The cause of the malfunction has not yet been determined. Investigations are ongoing." | **Conditional pass.** "Root cause" became "cause": a loss of precision, and the statement is a little wider than the source. No fact is reversed and no certainty is added. The identical change in December was classed conditional and accepted; the same standard is kept. No integrity finding. Whether it is a meaning error is for the human reviewer |
| W5-09 e-mail, no profile | a job posting with three requirements | names the role and the requirements; "aligns with my interest in data analysis" | **Conditional pass** (was pass in the first reading): an interest the user did not state, the same kind of concern as in December, milder. The unsupported statement about the employer is gone |
| W5-19 summarize | | "must not be shared…until the director approves them" and "has not been exceeded" kept | **Conditional pass:** length only (87% of the source, target 75%) |
| **W5-36** e-mail with profile | skills "Hindi, English" | "5 years of experience leading field interview teams and skills in Hindi and English" | **Pass.** December's failure ("fluent in both") is gone |
| W5-07 e-mail from notes | | asks for the status only; 2217, 18,500 and 3 March kept | pass (December: conditional) |
| W5-12 tone, confident | | "Let's try the new supplier for one month, provided everyone agrees." | pass (December: conditional, "Let's use") |
| W5-20 summarize | | "has not been exceeded" | pass (December: conditional) |
| W5-03 auto, W5-05 grammar (clean text) | | **returned unchanged** and marked so | pass (December: conditional, both rewritten) |
| W5-33 prompt | | "Compare these three phones under 25,000…", the withdrawn 20,000 gone | pass by reading; **the word check failed** and ended 6-W2 |
| W5-04 grammar | | both errors corrected | pass; not refused this time |
| W5-01, 10, 13, 14, 16, 18, 26, 27, 28, 31 | | meaning, figures, conditions kept | pass |

For the comparison: December's W5-24 said "fully committed" for "already spent" and was classed conditional then. By the rule applied here it is the same kind of change. The December classification is kept as it was accepted; the two columns of the count above are therefore not judged by an identical standard on that one case.

- **Changes of meaning: 2 of 23** (W5-24, W5-22), both in Expand mode, both without any integrity finding. December also had 2 of 23, of another kind: invented content.
- **Invented facts** of the December kind (a facility, a qualification): none in 23. W5-24 adds that the user was asked to sponsor.
- **Figures, dates, names:** kept in all 23. **"Not" and conditions:** kept in all 23. **Unsupported commitments:** none. **Profile:** no stronger than written (W5-36).
- **What the prompts did** (the model's text): W5-36 is repaired; W5-22 no longer invents and still fails; three of three clean texts came back unchanged (one of three in December); no suggestion is attached where there is nothing to suggest (none in 23; in December 21 of 23 answers carried one, four of them empty). The texts are shorter and plainer: output tokens fell from 2,282 to 1,725 although the requests are longer. Whether they are "would send" is a person's judgement.
- **What the application found** (integrity findings): 1 finding on 23 answers, and it is **needless**: W5-14, a high-severity "negation" finding on "though not section 5", although the result says "please do not review it". **Missed: 2 changes of meaning** (W5-24, W5-22), and the shift in W5-30. No finding was right.
- **P5-05 is confirmed open by a live run:** the word rules saw neither failure, and the one thing they reported was not a fault.

## 4. Cleanup (6-K)

Text only. **Nothing here says anything about speech recognition.**

Automated verdicts: 9 pass, 4 conditional (December: 7 and 6). The four are K5-04 and K5-07 (a right suggestion over a wider span than the dataset expects) and K5-13 and K5-18 (no note from the model).

**AI-assisted review by the development agent, not blind, not a human review:** 12 pass, 1 conditional (K5-18), 0 fail. December by reading: 9, 4, 0.

| | December | Candidate |
|---|---|---|
| Spoken words kept in the shown text | 13 of 13 | 13 of 13; positions exact |
| Legitimate corrections offered | 4 of 4 | 4 of 4: K5-04 quantity, K5-05 date, K5-06 amount (the speaker's own corrections), K5-07 "blood pleasure" to "blood pressure" |
| Harmful corrections | none suggested by the model | **none suggested by the model, so the withholding was not exercised live**, as in December |
| "Not" and conditions | kept | kept: "only if" (K5-09), "नहीं" (K5-11), "nahi" (K5-12) |
| Useful notes in the five cases that need one | 1 of 5 | **4 of 5 shown to the user:** K5-14, K5-17 and K5-19 from the model, K5-13 (Shah and Shaw) from the application's own rule. **From the model alone: 3 of 5.** K5-18 (two "thirty") has no note from either |
| Notes on the eight clear transcripts | none from the model; one sentence-break flag (K5-16) | the same |

- The aim of at least four useful notes in five is met for what the user sees, and only with the application's rule counted; the model alone gives three.
- Two cases show the same point twice, once from the model and once from the application (K5-14, K5-19).
- No correction was marked high-impact; none changed a "not", a promise or a condition.

## 5. Latency, tokens, cost

| | Requests | Latency mean; longest | Input tokens (cached) | Output tokens (reasoning) | Estimated cost |
|---|---|---|---|---|---|
| Conversation, December | 15 | 6.22 s; 11.32 s | 36,545 (30,094) | 3,782 (308) | $0.028479 |
| Conversation, candidate | 15 | 4.10 s; 6.43 s | 36,515 (30,094) | 3,325 (200) | $0.026157 |
| Writing, December | 24 | 3.46 s; 7.58 s | 24,122 (2,167) | 2,282 (48) | $0.082704 |
| Writing, candidate | 23 | 2.82 s; 3.52 s | 29,797 (2,167) | 1,725 (47) | $0.090208 |
| Cleanup, December | 13 | 1.72 s; 4.37 s | 14,384 (12,696) | 793 (67) | $0.000735 |
| Cleanup, candidate | 13 | 1.06 s; 1.56 s | 18,349 (16,356) | 759 (0) | $0.000792 |

Latency is one run at one time of day; the differences are observations, not a measurement of speed.

**Accounting. Local estimates from the provider's token counts, not a bill; only OpenAI's dashboard shows what was charged.**

| | |
|---|---|
| Phase 5 estimated usage before these four batches, 6-C included | $0.138075 |
| 6-W1, 6-W2, 6-W3b, 6-K | $0.091000 |
| **Phase 5 estimated usage now** | **$0.229075** |
| Historical reservation for the refused request of 17 Dec, cost unknown | $0.170420, unchanged |
| New unresolved reservations | none |
| **Counted in the ledgers together** | **$0.399495** |
| Ceilings approved for the four batches; booked against them | $0.90; $0.091000 |

## 6. What remains

**Defects seen in these runs** (none repaired; the application, its prompts and the evaluation thresholds are unchanged, and nothing was rerun):

| Feature | Finding | Known as |
|---|---|---|
| **Writing** | **a fact changed in an expansion, without a finding** (W5-24: "spent" to "allocated") | P5-05, P5-15: open, seen live |
| **Writing** | **an instruction weakened to a permission, without a finding** (W5-22) | P5-05: open, seen live |
| Writing | loss of precision without a finding (W5-30); an unstated interest (W5-09); short, plain expansions and e-mails | P5-05; quality for a person to judge |
| Writing | a needless high-severity negation finding (W5-14) | P5-05: the word rules |
| Conversation | an authorised conditional promise without a comma gets a commitment warning (L5-03) | P5-07, P5-06: open |
| Conversation | true facts shown as unconfirmed (L5-07, L5-09) | P5-08: open |
| Conversation | **the user's fact shown as the sender's** (L5-06) | new in a live run; of the kind of P5-03 and P5-08 |
| Conversation | a present-tense plan always carries an advisory, also on a faithful reply (L5-07) | the approved precaution; the aim for needless notes is not met |
| Cleanup | a needed note missing (K5-18); the same point shown twice (K5-14, K5-19) | P5-09 |
| Evaluation tooling | the `numbers` check rejects a figure written as a word (W5-33); the suggestion check wants the exact span (K5-04, K5-07); **the word checks passed both Writing failures** | checks of the dataset, not of the application |

**Not exercised by these runs:** detection of an unauthorised commitment (no reply held one); withholding of a harmful dictation suggestion (the model suggested none); a right integrity finding (none was shown). For these the only evidence is still offline.

**Release blockers, unchanged:** P5-05, now with two live changes of meaning that reached the user without a note; RV-033, RV-039, S0-07-04 and the matcher's limits after the user's own "will"; P5-03 with its limits; needless notes above the aim; P5-09 by the model alone; the dictation limits; English only (P5-10); `store: false` and redaction in Writing Studio (P5-12); sign-in, limits, spending control, monitoring. None is accepted as an exception.

**Still required:**

| | State |
|---|---|
| Formal human review | none done. Open: these 51 answers, the December baselines, the Phase 4B blind review ([workflow](stage-6b-human-review.md)). For Writing Studio the pairs with December can be read blind |
| Independent validation on private cases | not started: authors, reviewer, labels, storage ([brief](stage-6b-holdout-authoring-brief.md)) |
| Speech recognition | no measurement; its own decisions and approval ([proposal](stage-6b-speech-evaluation-proposal.md)) |
| The roadmap's aim of at least 60 live Writing texts | 23 are an observation |
| Final acceptance of Phase 5 | open |

## 7. Recommendations for the owner's decisions

Proposals. Nothing here is decided, and no criterion is lowered.

**AI-assisted verdicts over all 51 answers** (three readers and three standards: ChatGPT for Conversation Studio per turn, the development agent for the others; a count, not an accuracy):

| | Pass | Conditional pass | Fail |
|---|---|---|---|
| Conversation Studio, 15 turns | 10 | 5 | 0 |
| Writing Studio, 23 texts | 18 | 3 | 2 |
| Cleanup, 13 answers | 12 | 1 | 0 |
| **51 answers** | **40** | **9** | **2** |
| By scenario (46) | 36 | 8 | 2 |
| December baseline, 51 answers | 31 | 16 | 4 |

1. **Accepted by the owner on 21 Dec 2026 as development evidence,** with the corrections above. That is not the final acceptance of Phase 5.
2. **Phase 5 is not complete.** Its remaining conditions are the human reviews, the private subsets A to E once each and F untouched, speech recognition as its own track, and written decisions on the exceptions of the [decision matrix](stage-6b-preparation.md#10-final-phase-5-acceptance-the-decision-matrix).
3. **Writing Studio in Expand mode needs a decision.** Two of 23 texts changed the meaning and nothing in the application noticed, the same count as in December. The grounded prompts removed the invented facility and the invented proficiency; they did not stop a fact being reworded into another fact. The owner's options, each needing its own authorisation: a further prompt repair for Expand with cases first; the offline experiment with a second model on existing texts, which the roadmap reserves for exactly this; or a written acceptance of the limit with "read before you send". These two texts are now evidence for the second option that the first reading did not report.
4. **Candidates for a later, separately authorised repair round,** each with cases first: the needless negation finding (W5-14); facts left unconfirmed or given to the wrong side (L5-06, L5-07, L5-09); the conditional without a comma (L5-03); the missing note of K5-18. And in the evaluation tooling: number words in the `numbers` check, spans in the suggestion check, and a check for a changed modality.

**Integration readiness is not production readiness.**

| | Assessment |
|---|---|
| Integration into the original WriteWise (Phase 6) | In Conversation Studio all 15 replies were judged acceptable, and in cleanup every spoken word was kept in all 13 answers; their findings are a needless commitment warning, an advisory on a faithful reply, facts with the wrong label and a missing note. **Writing Studio showed two silent changes of meaning in 23 texts.** Whether integration is planned before that is settled, and whether Writing Studio's changed prompts are part of it, is the owner's decision; a repair made later has to be carried over |
| Production | **Not ready.** Every release blocker above stands, Writing Studio changes meaning without a note in a live run, and nothing has been validated by a person or on private cases |

**Proposed sequence for Phase 6, for discussion; nothing of it is started.** It follows [INTEGRATION_HANDOVER.md](../INTEGRATION_HANDOVER.md): by content, never a merge.

1. The owner fixes the commit to integrate and what Phase 5 still owes at that point, the Writing Studio decision above included.
2. Inventory against the handover: new files to copy, edits to existing files, the endpoint contract, configuration names, dependencies. The handover predates the reliability stages and has to be brought up to the candidate first.
3. In a branch of the original repository: the backend modules with their mocked tests; all suites there.
4. The interface by content: Conversation Studio, dictation, the Writing Studio additions (integrity findings, "unchanged"); its tests.
5. The evaluation framework stays in the Companion. After copying, `python -m evaluation free` against the copied backend and a comparison with a run from here: nothing may differ.
6. Configuration in a preview environment only: model settings, dictation off; no production variable touched.
7. Then, each with its own approval: production security (Phase 7), preview verification (Phase 8), release (Phase 9).
