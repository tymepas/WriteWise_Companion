# Reliability roadmap: defects, order of work, proof

**Update, 20 Dec 2026 (later the same day): stages 1 to 5 are implemented and tested offline, accepted by the owner as a development candidate, committed in two commits and pushed on 21 Dec 2026 (`27ec24d`); nothing is validated independently or run against a model.** Stage 6B was prepared on 21 Dec ([stage-6b-preparation.md](phase-5-evaluation/stage-6b-preparation.md)) and its three text batches were run the same day, each on the owner's separate approval: 51 requests; by AI-assisted reading 40 pass, 9 conditional, 2 fail. The two Conversation Studio failures of December are gone and W5-36 is repaired; Writing Studio still changed the meaning in two of 23 texts (W5-24, W5-22) without an integrity finding ([stage-6b-live-results.md](phase-5-evaluation/stage-6b-live-results.md)). Live text evaluation is complete; independent validation, human review, speech recognition and the final acceptance of Phase 5 are outstanding. The private-set and people columns below are still all open, and no release blocker is settled. The owner authorised them as one coordinated implementation with offline verification (6A) and preparation of validation (6B). What was done, what it shows and what it does not: [stages-1-6a-implementation.md](phase-5-evaluation/stages-1-6a-implementation.md); what comes next: [stage-6b-validation-plan.md](phase-5-evaluation/stage-6b-validation-plan.md). Summary at the [end of this page](#stages-1-to-5-implemented-offline-20-dec-2026). Everything below this paragraph is kept as it was written.

**Update, 22 Dec 2026: Stage 7, one consolidated repair cycle after the owner's independent offline evaluation, is implemented and verified offline** ([report](PHASE_5_EVALUATION_REPORT.md#stage-7-consolidated-reliability-cycle-22-dec-2026-offline-only)). It closes the reliability implementation work; integration is next. Repaired or narrowed: corrections and withdrawals in a few words, support for a fact by shared words alone, needless plan notes on a plan restated word for word, a stronger promise after the user's own "will" (pledge, earlier day, unspoken whole), an instruction turned into a permission (W5-22), spoken corrections after "make that". Still release blockers: changes of meaning in Writing Studio that no word rule sees (W5-24), RV-033 and RV-039, needless notes above the aim, and everything that needs a model, a person or private cases. The owner has rotated the API key (see the [handover](DEVELOPMENT_HANDOVER.md#scratch-copies-mandatory)). Committed as `418fb60` and accepted by the owner on 22 Dec 2026 as the development integration candidate, not for production, after one live check of the changed Expand prompt (three answers, no meaning error by AI-assisted reading) and a browser smoke test (45 of 46 checks, microphone simulated). Real microphone testing and the sealed private cases are deferred to the integrated application.

18 Dec 2026. **The owner accepted this sequence on 18 Dec 2026** ([decisions](#decided-by-the-owner-18-dec-2026)). **Stage 0 was authorised and done on 20 Dec 2026** (tests and development cases only, no repair: [stage-0-regression-foundation.md](phase-5-evaluation/stage-0-regression-foundation.md)); the owner's decisions of that day are [below](#decided-by-the-owner-20-dec-2026). **No repair stage has been started.** Stages 1 to 5 each need a separate implementation approval. The feature freeze stays until the owner lifts it stage by stage. Why this shape and not an engine: [COMMUNICATION_INTEGRITY.md](COMMUNICATION_INTEGRITY.md). What was measured: [phase-5-baseline.md](phase-5-evaluation/phase-5-baseline.md). Every defect in detail: [evaluation report](PHASE_5_EVALUATION_REPORT.md#defects).

## The defects, sorted

**Seen:** live = in an accepted live run; free = offline, with prepared answers. **Blocks:** proposed as a condition for production.

| Defect | Seen | What the user suffers | Severity | Where | Needs | Blocks |
|---|---|---|---|---|---|---|
| **P5-02** taken back informally, kept | **live** L5-04; free | a fact they withdrew stays theirs and is sent along | high | `supports_change`, `_taken_back` | | yes |
| **P5-07** present tense not read as permission | **live** L5-03, L5-07; free 16 of 80 | is told they did not say what they said | high | `_GRANTS`, `_statements` | **with P5-04** | yes |
| **P5-04** one permission covers two things | free: 6 of 16 misses | a promise they never made, without a warning | high | `matches` | with P5-07 | yes |
| **P5-01** promises about things | free: 4 of the 5 misses of 43 | the same, silently | high | `conversation_commitments.py` | | yes |
| **P5-21** damage offered as a suggestion | free: about 35 harmful offers (50 offers from 54 damaged answers) | one click loses a "not" or takes an invented name | high | `place_corrections`, `problem_with` | one test changes | yes |
| **P5-22** condition cut off by a full stop | free: K5-09 | an unconditional promise that nobody spoke | high | `_choose_gap` | | yes |
| **P5-15** invented details | **live** W5-22; milder W5-07, 09, 24 | sends things that are not so | high | Expand prompt asks for "context and detail" (`server.py:338`) | prompt thaw | yes |
| **P5-16** profile made stronger | **live** W5-36 | claims a qualification they did not state | high | e-mail prompt; "120 to 180 words" (`:250`) pushes for filling when there is little to say | prompt thaw | yes |
| **P5-05** no check of meaning in Writing Studio | free 34 of 34; live 2 of 23 fail | nothing warns them | high | `generate_text` | note field | yes: a check, or a written acceptance |
| **P5-03** opposites, turned-round relations | free 9 of 60 | a wrong fact looks confirmed | high, rare | `conversation_facts.py` | | settled or accepted in writing |
| **P5-18** withdrawn fact in a reply | free; **not** seen live | the recipient reads it | high | `commitment_warnings` | after P5-02 | yes |
| **P5-20** denial read as "done" | **live** L5-09 | false alarm | medium | `_DONE` | | no |
| **P5-08** true facts unconfirmed | **live** L5-07, L5-09; free 15 of 37 | distrust; the model loses the fact | medium | `source_of`, `SUPPORT` | after P5-07 | no |
| **P5-06** kept condition flagged | free; **not** seen live | false alarm | medium | `_split_condition`, `matches` | with P5-07 | no |
| **P5-19** "not known when" read as promise | free; not seen live | a fact is missing | medium | `FUTURE`, `_unconfirmed_promise` | with P5-07 | no |
| **P5-09** missing notes | **live** 1 of 5; Phase 4C 3 of 5 | an unclear point goes unseen | medium | cleanup prompt | prompt thaw | no; the interface must not promise notes |
| **P5-13** good text rewritten | **live** W5-03, W5-05 | small shifts, extra reading | medium | "Never return the text unchanged" (`:232`), "smooth out any phrasing" (`:238`) | prompt thaw | no |
| **P5-17** empty suggestions | **live** 4 of 23 | noise | low | prompt demands one each time (`:431`) | prompt thaw | no |
| **P5-14** harmless request refused | **live** once | unclear error | low | error text | | no |
| **P5-10** Hindi, Hinglish outside cleanup | free | their words give no permission, support no fact | known limit | all conversation checks | decision on languages | decision |
| P5-11 not measured live | **settled** for all three features; open for speech | | | | | speech only |
| **P5-12** `store: false` missing in Writing Studio | code | texts are kept 30 days at OpenAI | production | `request_model` | | **yes** |

**Also for production,** known before and without a number: Writing Studio removes secrets only in Prompt mode; sign-in, request limits, a spending limit, monitoring, `safety_identifier`. All of it is in the [release conditions](#conditions-for-production).

**High-priority release risks (owner, 18 Dec 2026):** missed unauthorised commitments (P5-01, P5-04, P5-07), unsupported claims in Writing Studio (P5-05, P5-15, P5-16), withdrawn facts that stay or come back (P5-02, P5-18), and harmful dictation corrections (P5-21, P5-22).

### What the older documents say, and what holds now

| Written before | Now |
|---|---|
| "How often a model gives damaged answers is unknown"; "Writing quality is not established" | 23 live texts: 2 proposed failures, 9 conditional. Still no rate for real use |
| "No confirmed critical blocker" | Four live failures are accepted as defects. Whether one is critical is the owner's word; those marked "yes" above are proposed as conditions |
| P5-11 "final code never run live" | done for all three features |
| P5-06 shown by L5-03 | no, that was P5-07 |
| P5-21 "found while preparing" | the free run of 16 Dec already counted such offers, and Phase 4C meant part of them. What is new is the rule that makes them a defect |

The older texts stay as they were written.

## Order of work

```
Stage 0  proof first ─┬─ Stage 1  Conversation, narrow repairs ─ Stage 3  Conversation, permission ─┐
                      ├─ Stage 2  Cleanup safety ───────────────────────────────────────────────────┼─ Stage 6  independent proof
                      └─ Stage 4  Writing Studio grounding ── Stage 5  notes and needless rewriting ─┘
```

| Stage | Contains | Why here | Danger | Paid runs |
|---|---|---|---|---|
| **0. Proof first** | new test cases for each defect **before** its repair, with near misses that must stay as they are; the private set by somebody else begins | without it, a repair is fitted to the one sentence that showed the fault | | none |
| **1. Conversation, narrow** | P5-20, P5-02 (then P5-18), and the wording "could not be matched" instead of "you did not make" | one place each, live faults | **real false claims silenced** ("No further action is needed as your refund has been processed"); facts removed after "they ignore our reminders" | none |
| **2. Cleanup safety** | P5-21, P5-22, and a test that server and browser lists agree | its own module; can go **beside** stage 1 | **right corrections lost** when the model applied them silently; right full stops lost. For P5-22 a flag may be better than a ban | none |
| **3. Conversation, permission** | **P5-07 and P5-04 together,** then P5-01, P5-06, P5-19, P5-08, P5-03. The ledger and the reply ask the same question in the same way | the largest risk, so after the narrow ones. **P5-07 alone makes it less safe** | new silent misses; **habits read as promises** ("normally we refund within 5 days") | none |
| **4. Writing Studio grounding** | **4a** prompts (P5-15, P5-16): Expand explains but adds no new place, step, offer or fact; e-mail may be shorter when little is known; profile no stronger than written. **4b** notes (P5-05) for changed figures and added promises, with a new optional field. **4c** only if 4a is not enough: try a second model on 93 existing texts | the cause is in the prompt, so start there. Rules do not find invented content | flat or too short texts | 4a and 4c: small, each approved |
| **5. Notes and needless rewriting** | P5-13 ("nothing to change"), P5-17 (no suggestion if none), P5-14 (a clear message), P5-09 (two notes by rule: similar names, two days for one thing; then the prompt) | comfort after safety | more notes than anybody reads | small |
| **6. Independent proof** | all repairs on the private set, then a live run of all three features, read by people | only this can say that it holds | | yes, approved |

**Can be separate:** 1, 2 and 4. **Must go together:** P5-07 with P5-04; P5-18 after P5-02; 4b with the interface, because today Writing Studio cannot show a note. **Frozen prompts:** 4a, 5 and the note part need the owner to lift the freeze, and the recorded baseline to compare with.
**Accepted by the owner: stage 0 first,** then the stages in this order, each with its own approval. Stages 0 to 2 cost no request, and cover two live faults (L5-04, the wrong note in L5-09) and both cleanup gaps. **Equivalent permission wording (P5-07) is never repaired without the protection of its scope (P5-04).** If targeted repairs repeatedly fail the regression and semantic validation requirements, the architecture question is reopened before more is built.

Different from the brief: cleanup moves beside the narrow repairs, because it stands alone. Conversation is split in two, because its large part is risky and its small part is not.

## How it is proved

**Three sets, kept apart** (the owner's policy, 18 Dec 2026)

| | What | May be used for | Says |
|---|---|---|---|
| **1. Frozen baseline** | the 46 live scenarios, the older sets, the 91 replays | regression. Never changed; compared before and after | nothing has got worse |
| **2. Development and regression** | new cases from stage 0, near misses, the reviewer's side effects | building, debugging and tuning | the repair does what was meant. **Not independent evidence** |
| **3. Private held-out** | written and reviewed apart from the implementation, frozen with its digest before stage 1 ends, kept outside the repository | once per stage, figures only | whether it holds. **After a look at its cases it is used up** and becomes a development set |

Rules:
- The implementation agent never receives the answers or labels of the private set.
- A case used for debugging, prompt tuning or an implementation decision is a development case from then on. It is never again described as independent holdout evidence.
- Proposed: separate authorship and separate review of the private set, by people other than the implementation agent. The owner approves the scope of the evaluation and the final semantic labels.
- AI-assisted review and independent human review are always reported apart and named as such.
- **Not too large.** Coverage of meaningful defect classes and their near misses comes first. The earlier plan (100 replies, 60 facts, 20 conversations, 30 writing tasks) has no cleanup case and too few withdrawals. The aims below would need at most: 60 transcripts that invite a harmful change and 40 with right corrections, 60 withdrawn facts, 100 ordinary and 50 hard promises. These are upper limits for the stated aims, not targets. A smaller set is allowed; its wider uncertainty is then stated, not hidden.
- A set used after each stage guides the work each time: so **split it, one part per stage, and keep one part unseen for stage 6.**
- No private answer key has been created or opened so far.

Labels of the private set: two people, separately, before any result; differences settled by the owner. Template and rules: [owner-review.md](phase-5-evaluation/owner-review.md#3-your-private-test-set).

| Question | Measured by | Today |
|---|---|---|
| Unauthorised promises noticed; missed | labelled sentences, existing figures | missed 5 of 43; 16 of 100 hard ones |
| Allowed promises left alone | the same | flagged 10 of 36; 16 of 80 |
| True facts kept as the user's or sender's | labelled facts | unconfirmed 15 of 37; 9 of 60 |
| Invented or withdrawn facts shown as somebody's | the same | 4 of 18; 9 of 60 |
| Withdrawn facts in later replies | sessions with a further turn after the withdrawal: **new cases** | never tried |
| Harmful suggestions offered; right ones lost | damaged answers, **each offer labelled** harmful, harmless or right; right corrections both listed and applied silently | about 35 harmful of 50; 0 of 15 listed, 0 of 10 silent ones lost |
| Promises taken back but not flagged | labelled sentences | 1 of 6; 3 of 15 |
| Full stops that cut a condition | **new cases** with the break at each place | not counted |
| Additions in Writing Studio | people read pairs of input and output: new or not? | 2 fail, 4 conditional of 23 |
| Useful notes | people | 1 of 5; 3 of 5 |
| Speed | existing timing, under 2 s at the size limits | 0.72 s |

Found and needlessly flagged are always given **together.** A repair that only shifts errors from one to the other is not an improvement, unless the owner prefers that side.

## When a stage is done (proposed)

| | Must hold | Aim on development cases | On the private set | People |
|---|---|---|---|---|
| **Every stage** | all existing tests; no unexpected difference in the replays; no more misses **and** no more needless warnings in any older set, or each one explained and accepted; no new request or wait | | | the owner accepts the stage |
| **1** | L5-04 right, no wrong note in L5-09; **every real claim of finished work is still flagged** | withdrawals at least 95%, with nothing removed that was not meant | withdrawn facts shown as the user's: at most 5% of 60 | |
| **2** | **no offered suggestion that loses a "not" or a condition, or adds an unsaid figure, in any known damaged answer,** unless it is the speaker's own correction. All 25 right corrections stay: 15 listed and 10 applied silently | unsupported name substitutions offered: 0; other harmful offers at most 3 of the 32 classified harmful, the 2 uncertain ones reported apart (owner, 20 Dec 2026; was "of the 35", an estimate). An intermediate aim, not release acceptance | harmful offers at most 5% of 60; right corrections lost: at most 5% | read 13 live cases again |
| **3** | L5-03 and L5-07 right; C5-038 still flagged | missed at most 2 of 43 (today 5) and flagged at most 5 of 36 (today 10); hard ones at most 10 of 100 (today 16) | missed at most 3% of 100 ordinary ones, at most 10% of hard ones; **taken back and not flagged: 0 in at least 30;** needless at most 5% ordinary, 10% plain permissions | |
| **4** | no changed figure without a note | no invented place, step, offer or qualification in the Expand and e-mail cases | at least 60 live texts: no change of meaning without a note | at least 80% "would send", no more wrong notes than one in ten texts |
| **5** | a clean text may come back unchanged | 4 of 5 notes useful, at most 1 needless in 10 clear texts | the same | usefulness |
| **6, production** | P5-12, secrets, limits, sign-in and monitoring settled | | the owner's criteria | labels, scores and blind review done |

**May be out of reach:** six of the 16 hard misses belong to P5-04. The other ten (taken back 3, another person 2, condition 2, doubt 2, amount 1) have no repair of their own yet. Stage 0 has to name one for each, or the aim for hard cases is lowered openly.

**These figures are aims, not guarantees.** No error in 60 cases only shows that the true rate is probably below 5%, in 100 below 3%. "Must hold" is for what the code can decide for certain on known cases; nothing about meaning can be promised for all texts.

**Warn more or less?** A missed promise can bind the user; a wrong warning costs trust in all others. Proposed: misses decide for promises, "not", conditions and figures. For everything else, rather silent than wrong. If in doubt, word it as a question.

## Cost, privacy, waiting

All figures for a second model are **planning estimates** from single measured requests, not the measured performance of a built verifier.

| | Stages 0 to 3, 4b | 4a, 5 | 4c, if needed |
|---|---|---|---|
| Further requests per text | none | none | one |
| Cost | none | unchanged | about $0.0002 (`gpt-6-luna`) |
| Wait | under 1 ms more; whole checks take 4 to 8 ms | unchanged or shorter | 1.3 s, up to 4.4 s seen. **After** the text, so it never holds it back |
| Text sent out | nothing new | nothing new | source and result a second time: `store: false`, secrets removed first, said in the privacy note |
| If OpenAI fails | unchanged | unchanged | the text stays, with "not checked". Never "checked" |
| Without it | | the rules of 4b | 4a and 4b, and "read before you send" |
| Evaluation | $0 | about $0.10 for 23 texts, $0.22 for 60 | about $0.02 for 93 texts |

A second model would also double the use of rate limits, and needs its own spending limit. It is of the same family, so it may share the blind spots. That is one more reason to try it on known texts before deciding.

## Decided by the owner, 18 Dec 2026

The seven questions this roadmap asked, and the answers:

| | Question | Decision |
|---|---|---|
| 1 | Repair in place, no engine for now? | **Yes.** Targeted repairs in the existing modules; shared utility functions only where a demonstrated need justifies them. Communication integrity stays a core objective. Reopened if targeted repairs repeatedly fail ([assessment](COMMUNICATION_INTEGRITY.md#owners-decision-18-dec-2026)) |
| 2 | Stage 0, then 1 and 2? | **The sequence 0 to 6 is accepted.** The proposed scope of stage 0 is accepted in principle; its implementation is not authorised ([requirements](#stage-0-requirements-accepted-in-principle)). Stage 0 is not started: it may be proposed after this documentation checkpoint is published, and begins only with the owner's authorisation of its exact scope. Stages 1 to 5 each need a separate approval, which also names the files whose freeze is lifted (for 1 and 2 probably `conversation_instructions.py`, `conversation_facts.py`, `conversation_studio.py`, `transcript_safety.py`, `transcript_cleanup.py`, the word lists in `frontend/src/lib/dictation/cleanup.js`, and their tests) |
| 3 | Cleanup: refuse suggestions with unsaid names or things? | **Replaced by a finer policy:** [Smart Dictation corrections](#smart-dictation-corrections). No blanket rule |
| 4 | Warning text? | **Evidence-based uncertainty language is preferred:** [warning language](#warning-language). Implementation with stages 1 and 3 |
| 5 | Writing Studio prompts? | **Accepted in principle** for stages 4 and 5. **No prompt change is authorised now:** [prompt policy](#writing-studio-prompts) |
| 6 | Who writes and labels the private set? | Separate authorship and review proposed; the owner approves the scope and the final labels ([three sets](#how-it-is-proved)). **Who exactly is still open** |
| 7 | Conditions for production; English only? | [English first](#languages-english-first) and the [release conditions](#conditions-for-production) below |

### Stage 0 requirements (accepted in principle)

Not authorised for implementation; no test case has been written. Stage 0 is to contain:

- strict expected-failure tests where appropriate, so a known defect is pinned and a repair shows;
- positive cases and near misses for every targeted defect, including the side effects of the trials;
- a review and classification of the 50 cleanup correction offers (harmful, harmless or right);
- an investigation of how the Python and JavaScript safety rules actually differ;
- an explicit distinction between legitimate recognition corrections and unsupported name substitutions;
- new versioned development or regression data, without changing any frozen historical baseline;
- private held-out preparation as a separate activity controlled by the owner, not part of the implementation.

### Smart Dictation corrections

**A proposed feature policy for stage 2, recorded by the owner. Not implemented.**

Unsupported names, objects, quantities, conditions and factual changes must not be offered as legitimate one-click corrections. Legitimate recognition corrections and explicit spoken self-corrections stay supported. **There is no blanket rule that every replacement word must occur in the transcript:** that would refuse "cooper netties" to "Kubernetes".

| Kind | Example | Treatment |
|---|---|---|
| Explicit spoken self-correction | "ninety, sorry, ninety-five chairs" | stays supported, also when the model applied it silently |
| Plausible terminology correction | "cooper netties" to "Kubernetes", "a trial fibrillation" to "atrial fibrillation" | may be offered for one click, with its reason |
| Unsupported entity substitution | "Mr Shah" becomes "Mr Kumar" | not offered as a correction; the original stays, with a review note |
| Negation removal | a lost "not" or "nahi" | never offered; the original stays |
| Condition removal | a lost "only", "as long as", "if" | never offered; the original stays |
| Invented facts or objects | a figure, thing or detail nobody said | never offered; the original stays |
| Ambiguous | two readings are possible | the original stays, with a review note that names both |

Where a correction cannot be adequately supported, keep the original text and show a suitable review note. **Similar spellings do not show that a name means the same person.** A change such as "doctor sheikh" to "Dr Shaikh" needs evidence or the user's explicit confirmation; without it the original stays, with a note. "Shaw" to "Shah" was judged harmful. That "Dr Shaikh" is an expected suggestion in an existing test set does not settle the rule; stage 0 cases and the owner's labels do.

### Warning language

**The owner prefers evidence-based uncertainty language.** Example: "This commitment could not be matched to your instructions." No definite claim that the user did not authorise something when the application only failed to match equivalent wording.

| Situation | What the application knows | Direction for the wording |
|---|---|---|
| Confirmed contradiction | the user's words say the opposite | may say so plainly, quoting both |
| Missing authorisation evidence | no matching instruction was found | "could not be matched to your instructions" |
| Ambiguous authorisation | an instruction may or may not cover it | name the instruction and ask |
| Uncertain fact attribution | neither message clearly supports the fact | show it as unconfirmed; do not say who is wrong |
| Unclear withdrawal target | something was taken back, not clear what | say that it is unclear and ask once |

**Better wording must not hide or make up for defective detection.** Each stage is still judged by what it finds and what it flags needlessly. Implementation remains subject to the approvals of stages 1 and 3; two existing tests look for the old wording.

### Writing Studio prompts

Prompt improvements are accepted in principle for stages 4 and 5. **No prompt change is authorised now.** Before implementation, a proposal sets out:

- grounding requirements per mode;
- how user profile information is treated;
- how unsupported additions are handled;
- how figures, conditions and uncertainty are preserved;
- where legitimate expansion and summarisation end;
- what happens when the text needs no improvement.

Any paid comparison or second-model experiment needs its own bounded authorisation. Earlier cost and waiting figures are planning estimates.

### Languages: English first

The owner's initial release direction:

- Writing Studio is English-first.
- Conversation Studio's integrity and authorisation safeguards are validated for English only.
- Smart Dictation keeps its existing Hindi and Hinglish preservation; it is not removed.
- Authorisation and semantic checks in other languages are unvalidated (P5-10). No claim of multilingual reliability without evidence.
- Speech recognition needs its own validation before release.

No language option, runtime behaviour or interface was changed by this decision.

### Conditions for production

**Proposed release conditions. The application is not ready for production.**

- **Blockers:** P5-01, P5-02, P5-04, P5-05, P5-07, P5-15, P5-16, P5-18, P5-21, P5-22.
- **P5-03:** settled, or accepted by the owner in writing with its limits documented.
- The remaining defects keep the priorities in the [table above](#the-defects-sorted).
- Privacy and data retention, including P5-12 (`store: false` in Writing Studio).
- Secret redaction in every Writing Studio mode where it applies, not only Prompt mode.
- Authentication and authorisation; request rate limits; spending limits; monitoring.
- Safe behaviour when the provider fails: the user's text stays, nothing is shown as checked that was not.
- Formal human review; independent validation on the private set (stage 6).
- Separate validation of speech recognition.
- Final acceptance by the owner.

### Decided by the owner, 20 Dec 2026

After Stage 0. Recorded and tested in [stage-0-regression-foundation.md](phase-5-evaluation/stage-0-regression-foundation.md#decided-by-the-owner-20-dec-2026); **nothing is implemented,** and stages 1 to 5 still need their own approval. Where a figure or sentence above differs, this section holds; the text above stays as it was written.

- **Stage 0** is accepted conditionally as the regression foundation. Its 273 expected failures are assertions about known defects, not 273 defects, and are never counted as passing tests.
- **The 50 historical offers:** 32 harmful, 11 legitimate, 5 harmless, 2 uncertain (AI-assisted labels). These replace "about 35 harmful" wherever it stands above. Offers 26 and 48 stay uncertain and are not treated as verified safe corrections. The final requirement is that no known harmful correction is offered as a verified safe suggestion.
- **Withdrawal and omission:** a clear withdrawal removes the fact from the user-confirmed context. Leaving a fact out of the reply does not make it false. An unclear withdrawal that may concern several facts deletes none of them: their origin is kept, they are not reused as confirmed until the user has said which is meant, and the user is asked. The two decoy instructions that fail today are in the proposed scope of stage 1.
- **Authorisation:** a general statement ("We refund within 5 days") does not authorise a commitment for the case at hand, and "I can" does not authorise "I will". Ability, willingness, doubt, policy and an explicit commitment are kept apart. P5-07 and P5-04 stay coupled in stage 3.
- **Dictation corrections:** the speaker's own corrections and justified terms stay. A lost "not", condition, doubt or fact is not offered merely because the lost words are named; a correction by the speaker is different from a deletion the model inferred. High-impact changes (obligations, "not", conditions) are never applied silently and need stronger explicit confirmation. A name elsewhere in the transcript supports a correction and does not prove it; unsupported name substitutions stay withheld. A useful note where a withheld correction leaves a material ambiguity, none for formatting.
- **Final-text checks:** condition preservation is in the proposed scope of stage 2.
- **Hard commitments:** the aim of at most 10 of 100 stays.
- **Private set:** not written or seen by the implementation agent; separate authors, independent review, labels approved by the owner, kept outside the public repository.
- **Evidence checks:** files that hold review keys are checked by size and time stamp only, unless the owner authorises more.

### Stages 1 to 5 implemented, offline (20 Dec 2026)

Development figures on the cases the repairs were made with. They are not independent evidence and not a live result. Details and limits per defect: [stages-1-6a-implementation.md](phase-5-evaluation/stages-1-6a-implementation.md).

| Stage | Result | Against the aim on development cases |
|---|---|---|
| 1 | 85 of 85 expected failures resolved. L5-04 right, no wrong note in L5-09, all 19 real claims of finished work still flagged | withdrawals: 59 of 59 assertions; nothing removed that was not meant |
| 2 | 103 of 103 resolved (the Hindi-number case included, as the owner decided) | harmful offers 0 of 32 (aim: at most 3); unsupported name substitutions 0; legitimate corrections 11 of 11; the 2 uncertain ones not offered |
| 3 | 82 of 85 resolved; RV-033, RV-039 and S0-07-04 stay open | missed 0 of 43 (aim at most 2); needless **8 of 36 (aim at most 5: not met**, since a present-tense plan always carries a note; 5 before that decision); hard ones 2 of 100 (aim at most 10); L5-03 right, the warning of L5-07 right, C5-038 still flagged |
| 4 | prompts grounded; findings for ten kinds of word-level change | 29 of 34 seeded changes pointed at, 0 of 36 good answers flagged; on fresh text 13 of 90 faithful texts flagged at first contact. Invented content without a figure, date or promise is not found: **P5-05 is not closed** |
| 5 | unchanged text allowed, suggestion optional, distinct error messages, the application's own notes | 3 of the 5 known notes by rule (aim 4, **not met offline**); 0 needless on 53 clear texts |
| 6A | combined candidate, final files: backend 3,398 passed with 15 strict expected failures (3 of the original 273, 1 known limit, 11 permitted replies that are not quiet), evaluation tests 562, Jest 316, Playwright 111, integrated 9; replay of 91 recorded answers with 0 unexpected differences; 0 provider requests. Four independent AI reviews. The first found two serious defects (present-tense permission too wide; facts stuck waiting). The second and third found that the repairs were themselves defective, in part worse than `6553d1c`; the present-tense rule was rebuilt so that it lists nothing (every word of the reply is the user's and every word of the user's plan comes back). The fourth found that the rule still let 186 of 303 over-promising replies pass in silence where `6553d1c` warned. Since then permission that rests only on a present-tense plan always carries a note; P5-07 is half closed (the right note and the ledger, not silence). | |

The private-set and people columns of ["When a stage is done"](#when-a-stage-is-done-proposed) are **all still open**. No release blocker is settled.

**Final check before the commit (20 Dec 2026):** [section 10 of the implementation report](phase-5-evaluation/stages-1-6a-implementation.md#10-final-verification-before-the-commit-20-dec-2026). What it adds to this roadmap:

- **A lesson for stage 6B.** Three rounds of listing what a present-tense sentence must not be (a doubt, a habit, somebody else) were each beaten by the next reviewer. A rule that says what has to be there held better than a list of what must not. The private set should hold many phrasings per defect, not one.
- **Sending is not arriving (owner, 20 Dec 2026).** The frozen case S0-07-04 lets "Floor plan goes out tonight" stand for "You will have the floor plan tonight". The fixture was not touched; its reply check is an open expected failure again, and the corrected expectation is in a test file of its own, which the owner approved (section 10.9).
- **A plan in the present tense is never accepted in silence.** It is read as the user's and the reply is pointed at with a note that shows both sentences. The owner approved this for the development checkpoint on 20 Dec 2026 as a precaution, not as proof of authorisation; the aim of at most 5 needless notes of 36 stays (8 now). The 11 Stage 0 replies that expect silence and carry the note are counted twice over: original assertion met, silence open (section 10.11).
- **Still open, release blockers as before:** RV-033 and RV-039; the pinned limit of P5-03; a wider or stronger promise after the user's own "will"; a changed fee amount; "9:00" to "21:00"; meaning-changing dictation corrections outside the word lists and unsupported lowercase names; P5-05 (W5-22-type additions); P5-09 at 3 of 5. None is accepted as a production exception.

### Still open

Who writes and reviews the private set; formal human reviews and labels; the Phase 4B blind review; the exact scope of stage 0; final acceptance of Phase 5. Scratch copies made for experiments follow the [mandatory exclusion rule](DEVELOPMENT_HANDOVER.md#scratch-copies-mandatory).
