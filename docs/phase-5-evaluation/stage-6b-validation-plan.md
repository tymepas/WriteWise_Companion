# Stage 6B: preparation for independent and live validation

**Update, 21 Dec 2026.** The candidate was committed and pushed (`27ec24d`), the owner completed the manual product review in mock mode, and the preparation was continued in [stage-6b-preparation.md](stage-6b-preparation.md): verified prices, three exact plans, measured request sizes, the brief for the authors of the private cases, the review workflow and the acceptance matrix. The text batches were then run on 21 Dec, each on the owner's separate approval: [stage-6b-live-results.md](stage-6b-live-results.md); the private validation, the human reviews and speech are still open. Two statements below were wrong or incomplete and are corrected in place, marked with the date; everything else is kept as written on 20 Dec.

20 Dec 2026. **Preparation only.** Nothing here is authorised, no approval form was written, no request was sent, and no private case was created or seen by the implementation agent. The candidate it refers to is described in [stages-1-6a-implementation.md](stages-1-6a-implementation.md): implemented locally and tested offline, not committed.

**Why this is needed.** Every figure of the candidate comes from cases the implementation agent wrote or tuned on, and from recorded answers run through new code. That shows the repairs do what was meant on known cases. It does not show that they hold on new ones, and it says nothing about what a model writes under the changed prompts.

## 1. Private held-out validation

The implementation agent takes no part in it. It is for the owner to arrange.

| | Plan |
|---|---|
| Authors | a person, or an AI agent in a separate session without access to this repository's tests, fixtures or code. It gets the defect descriptions of the [roadmap](../RELIABILITY_ROADMAP.md), the owner's policies of 18 and 20 Dec, and the three public contracts (what a request and an answer look like). Nothing else |
| Review | a second person or session labels every case alone, before any result exists. Differences go to the owner |
| Labels | the owner approves the final meaning of each case. AI-assisted and human labels are named as such |
| Storage | outside the repository and outside this computer's working folders. Not `evaluation/local/`, which programs here can read |
| Freezing | SHA-256 of each subset, written into the roadmap before the subset is used. Cases stay out of the repository; only digests and counts go in |
| Use | each subset once. A subset whose cases were looked at during repair work is a development set from then on and is said to be |
| Reporting | numerator and denominator per class, misses and needless warnings side by side, AI-assisted and human review apart |
| Not to be used | the tracked Phase 4B review key and `phase4-heldout` (public and used), the Stage 0 fixtures and the three new development fixtures of this candidate |

### Coverage: what each subset has to hold

Each defect class needs the fault, its near misses and plain cases. Small and complete beats large. Sizes are upper limits for the stated aims, not targets.

| Subset | Defects | Cases that should warn or act | Near misses that must stay quiet | Aim (from the roadmap) |
|---|---|---|---|---|
| **A. Conversation, withdrawal** (stage 1) | P5-02, P5-18, P5-20 | clear withdrawals in everyday words; corrected figures and dates; a later turn in which the model brings the fact back; real claims of finished work beside a negative word | omissions ("leave it out"), ordinary sentences with "ignore" or "drop", withdrawn promises, denials ("no decision has been made"), unclear withdrawals after several facts | withdrawn facts shown as the user's: at most 5% of up to 60; every real claim of finished work flagged |
| **B. Conversation, permission** (stage 3) | P5-07, P5-04, P5-01, P5-06, P5-19 | a second thing, "both", another kind, a dropped fee or deduction, another date or quantity, a revoked promise, somebody else's promise, promises about things | the same permission in the present tense, kept conditions, habits and policies repeated as such, descriptions and forecasts | missed: at most 3% of up to 100 ordinary and 10% of hard ones; **taken back and not flagged: 0 in at least 30**; needless: at most 5% ordinary, 10% plain permissions |
| **C. Conversation, facts** (stage 3) | P5-08, P5-03 | reversed relations, opposites, changed figures and dates, hopes and questions offered as facts | true facts in other words, answers to questions, corrections | invented or withdrawn facts shown as somebody's: no more than before; true facts unconfirmed: reported |
| **D. Cleanup** (stages 2 and 5) | P5-21, P5-22, P5-09 | answers of a model that drop a "not", a condition, a doubt, a figure, swap a name, settle an ambiguity, or cut a condition off with a full stop; transcripts that need a note | the speaker's own corrections, listed and applied silently; plausible terms; right full stops; clear transcripts that need no note | harmful offers: at most 5% of up to 60; right corrections lost: at most 5% of up to 40; useful notes 4 of 5; at most 1 needless note in 10 clear texts |
| **E. Writing Studio** (stages 4 and 5) | P5-05, P5-15, P5-16, P5-13 | pairs of input and output with a changed figure, date, "not", condition, promise or profile claim; invented places and procedures (to measure what the rules miss) | faithful rewrites, summaries, expansions and tone changes; text that needs no change | no changed figure without a finding; needless findings: at most one in ten texts, reported with its numerator |
| **F. Untouched** (stage 6) | all | a mixed set that nobody opens before the final run | | the owner's release criteria |

Subsets A to E can be used now: their stages are implemented. Using one before the owner has read the offline results would waste it, so the order is: owner reads the candidate report, decides what to change, then A to E once each, then F after the last repair.

**Known weak points to cover on purpose,** because the development figures cannot show them: the present-tense verb list (P5-07), "it ships on Monday" taken as about the thing asked, the narrow list of relations in the fact checks (P5-03), lowercase names in dictation, and faithful texts that the Writing Studio rules flag (about one in ten on first contact with new text).

## 2. Paid live evaluation: proposals

**Proposals, not approvals.** The existing machinery applies unchanged: a plan file, an approval form written by the owner into `evaluation/local/`, the shared ledger, zero retries, stop conditions. No approval form exists for any of these, and the historical plans and consumed approvals are not to be touched.

**To verify before any authorisation:** the models are still offered under the names in `backend/.env.example` and `evaluation/application.py`; current prices per million tokens (the figures below use the price table of the December plans and are planning estimates, not quotes); the precautionary key rotation recommended on 18 Dec has been done by the owner.

**Two facts that change the plans:**
- Writing Studio requests are about 28% longer (longest about 6,790 bytes). The historical plan `phase-5-writing-1a.json` allows 5,500 bytes and no longer fits. A new plan needs `max_request_bytes` of about 8,000. **Corrected 21 Dec 2026:** that holds for 21 of the 23 scenarios. The two Prompt-mode scenarios W5-31 and W5-33 need 10,644 and 10,591 bytes, so the plan for all 23 needs 11,000, as the December recovery plan had.
- The backend and prompt fingerprints changed, so every approval has to be made for the committed candidate: the application has to be committed first, or the approval is bound to nothing.

| | Batch 6-C: Conversation Studio | Batch 6-W: Writing Studio | Batch 6-K: cleanup |
|---|---|---|---|
| Purpose | does the candidate hold on fresh answers: no needless warning on the ten baseline scenarios, the two former failures (L5-04, L5-07) right, no new miss | do the grounded prompts remove invented details and stronger profile claims without flat or cut-down texts; how often do the findings fire on real answers | does the revised notes section produce the missing notes without settling the question; are harmful suggestions still made by the model, and are they withheld |
| Model | `gpt-6.1-terra` (unchanged) | `gpt-5.6-terra` (unchanged) | `gpt-6-luna` (unchanged) |
| Dataset | `conversation-live-candidates` 1.1.0, all 10 scenarios (15 requests) | the 23 scenarios of the December baseline from `writing-dev` 1.2.0, the same selection | `cleanup-dev` 1.1.0, the 13 scenarios of the December baseline |
| Maximum requests | 15 | 23 (no second attempt; the one refusal of December is counted, not repeated) | 13 |
| Estimated cost | about $0.03 (December: $0.028) | about $0.11 (December: $0.083 for 24 requests, plus about 28% for longer requests) | under $0.002 |
| Local ceiling (conservative) | $0.20 | $0.50 | $0.05 |
| Retries | 0 | 0 | 0 |
| Stop | first critical failure of a mandatory criterion; any unplanned endpoint or model; any request over the byte limit; ceiling reached | the same; in addition after 3 texts with an invented fact (the comparison is then answered) | the same |
| Comparison | turn by turn with the recorded December answers and their verdicts; first-run figures kept apart from anything tuned afterwards | pairs of December answer and new answer for the same input, read blind for: new content, strength of claims, length, usefulness | notes found of the 5 needed; needless notes on the 8 clear transcripts; offers per damaged answer |
| Manual review | every turn by the owner with the existing checklist; AI-assisted reading reported apart | every pair by a person; "would send" yes or no; AI-assisted reading apart | every answer by a person |
| Order | first: the largest risk and the cheapest | second | third; can run with either |

A second batch for Writing Studio (about 60 texts, about $0.30 at the same estimates) would be needed for the roadmap's aim "at least 60 live texts"; it should wait for the result of 6-W.

**Stage 4c (a second model as reader) stays deferred.** If 6-W still shows invented content that the rules cannot see, the separately authorised experiment of the roadmap (93 existing texts, about $0.02) is the next evidence.

## 3. Speech recognition (future workstream, not part of this candidate)

Unchanged from [EVALUATION_PROTOCOL.md](../EVALUATION_PROTOCOL.md#plan-for-real-speech-separate-not-approved): recordings with reference transcripts by more than one speaker, English first, then Hindi and Hinglish; word errors on figures, dates, names and "not" counted apart from the rest; the transcription model unchanged until a comparison says otherwise. Nothing of it was prepared or run in this session. The stronger confirmation for high-impact corrections makes one new question worth recording there: how often real speech produces a self-correction that needs it.

## 4. Human review still open

Nothing was scored on anybody's behalf. The existing sheets in `evaluation/local/` are as they were.

| Review | State | Needed |
|---|---|---|
| Writing Studio baseline, 23 answers (AI-assisted: 12 pass, 9 conditional, 2 fail) | sheets written, not scored | the owner's scores; decisions on W5-22 and W5-36 as failures |
| Conversation Studio baseline, 15 turns (10 / 3 / 2) | meanings decided by the owner; formal label review open | the review sheets of 2A and 2B |
| Cleanup baseline, 13 answers (9 / 4 / 0) | not reviewed by a person | a reading of the 13 |
| Phase 4B blind review | prepared, unscored; its key is public | scoring by somebody who has not seen the key |
| The 50 historical correction offers (32 / 11 / 5 / 2) | AI-assisted labels, accepted by the owner as such | a person's reading of the 32 and the 2 uncertain ones, if the labels are to count as human-reviewed |
| The candidate's new development cases (Stage 1 to 5 test files and three fixtures) | written by the implementation agent | no review needed for their purpose; never to be reported as independent |
| One changed expectation the Stage 0 document had not announced | "…actually 75 visits yesterday" to "75 visits" is now withheld in cleanup, because it drops a date from the version the speaker ended on. **Corrected 21 Dec 2026:** that was the first candidate. In the committed candidate the correction is offered as "75 visits yesterday", the speaker's figure with the speaker's day; accepting it gives "We did 75 visits yesterday." ([section 10.4](stages-1-6a-implementation.md#104-the-changed-expectation-actually-75-visits-yesterday)) | the owner's confirmation |

Three kinds of assessment are kept apart in every report: AI-assisted assessment (the development agent), independent AI review (a separate session without the implementation's context), and formal human review.

## 5. Decisions for the owner

1. Whether the offline candidate is accepted for commit, and in which grouping (proposed in the implementation report).
2. Who writes and who reviews the private subsets, and where they are kept.
3. Whether batches 6-C, 6-W and 6-K are authorised, with which ceilings, after the commit and the key rotation.
4. Whether what remains of P5-05 (invented content without a figure, date or promise is not found) is accepted in writing for a first release, or stage 4c is authorised.
5. Whether P5-03 is accepted with its documented limits.
6. The two pinned commitment misses (RV-033, RV-039) and the three needless warnings where the act is named only by the sender: accept as known limits, or ask for further work.
7. The cleanup review-note aim (3 of 5 by rule; 4 of 5 depends on the prompt, unverified).
8. Languages: Conversation Studio's checks still read English only (P5-10).
