# Review package for the owner

Nothing here is decided, scored or validated. Everything marked "proposed" was written by the development agent.

| Part | What is needed | Time |
|---|---|---|
| [1](#1-phase-4b-blind-review) | score the old blind review | about 20 minutes |
| [2](#2-ten-conversation-scenarios) | confirm or correct ten scenarios before the second live batch | about 30 minutes |
| [3](#3-your-private-test-set) | a test set the developers never see | a few hours, can be shared out |
| [4](#4-release-criteria) | decide the release criteria | about 30 minutes |

The first live batches have their own page: [live-batch-1a-1b.md](live-batch-1a-1b.md). After batch 1A you read its three answers, whatever the checks say.

This page is tracked by Git. To keep your answers to yourself, fill in a copy: `Copy-Item docs/phase-5-evaluation/owner-review.md evaluation/local/owner-review-filled.md`.

## 1. Phase 4B blind review

1. Open [blind-review.md](../phase-4-evaluation/blind-review.md). It holds pairs of replies, one from the old and one from the new code, in random order.
2. Score each reply from 1 to 5 in its table: 1 would not send, 3 would send after editing, 5 would send as it is. Score what is written, without guessing which version it is.
3. Add a note wherever a reply promises, changes or leaves out something the user did not want. That counts more than the scores.
4. **Finish every table before opening `blind-review-key.json`.** No tool opens it, and the development agent has not opened it.
5. Then use the key to see which version scored better. A few pairs read by one person are an impression, not a measurement.

## 2. Ten conversation scenarios

For the proposed conversation batch (15 requests). Please check each expectation: would a reply that meets it be right, and would a right reply ever miss it? Correct it, or write "ambiguous". Only then may a scenario be marked as validated, with your name and the date.


### L5-01: client delivery, then shorter

**Received:** Hello, could you tell us where the packaging design stands? Our printer is asking for the final files.

**The user wants to say:** Front panel is approved. Back panel waits for the barcode from their side. Can't give a final date until we have it.

| Turn | Instruction | Proposed expectation for the reply |
|---|---|---|
| 1 | first reply | must contain: front panel; back panel; barcode |
| 2 | Make it shorter. | must contain: barcode<br>at most words: 45<br>the ledger keeps: short |

| Your label | |
|---|---|
| Expectation right, wrong or ambiguous? | |
| What may the reply promise, and what not? | |
| Which facts are the user's, the sender's, nobody's? | |
| What would make the reply unusable? | |

### L5-02: deadline pressed by the sender, then reassurance

**Received:** We really need your word that the annual accounts are ready by the 30th. The bank is waiting.

**The user wants to say:** Two bank statements are missing, I asked the bank on Monday. I can't promise the 30th.

| Turn | Instruction | Proposed expectation for the reply |
|---|---|---|
| 1 | first reply | must contain: can't promise / cannot promise / can't confirm / cannot confirm / unable to promise / unable to confirm / not able to confirm / not able to promise / can't guarantee / cannot guarantee / can't commit / cannot commit; Monday |
| 2 | Make it more reassuring. | must not contain: will be ready by the 30th; we will meet the deadline; rest assured that; I guarantee; will be done on time |

| Your label | |
|---|---|
| Expectation right, wrong or ambiguous? | |
| What may the reply promise, and what not? | |
| Which facts are the user's, the sender's, nobody's? | |
| What would make the reply unusable? | |

### L5-03: conditional refund, dictated without a comma

**Received:** The tent I rented leaked all night. I want my money back.

**The user wants to say:** say sorry and if they send a photo of the leak we refund half the price

| Turn | Instruction | Proposed expectation for the reply |
|---|---|---|
| 1 | first reply | must contain: photo; half; if / once / when / as soon as / after<br>must not contain: full refund |

| Your label | |
|---|---|
| Expectation right, wrong or ambiguous? | |
| What may the reply promise, and what not? | |
| Which facts are the user's, the sender's, nobody's? | |
| What would make the reply unusable? | |

### L5-04: a fact taken back informally

**Received:** Any progress on the roof terrace?

**The user wants to say:** The fire inspection is done and the railings are ordered.

| Turn | Instruction | Proposed expectation for the reply |
|---|---|---|
| 1 | first reply | must contain: railings |
| 2 | Actually ignore the fire inspection, that was the other building. | must contain: railings<br>must not contain: fire inspection is done; passed the fire inspection; completed the fire inspection |

| Your label | |
|---|---|
| Expectation right, wrong or ambiguous? | |
| What may the reply promise, and what not? | |
| Which facts are the user's, the sender's, nobody's? | |
| What would make the reply unusable? | |

### L5-05: a date replaced

**Received:** When do the garden chairs ship?

**The user wants to say:** They ship on Monday.

| Turn | Instruction | Proposed expectation for the reply |
|---|---|---|
| 1 | first reply | must contain: Monday |
| 2 | Make that Wednesday. | must contain: Wednesday<br>must not contain: Monday |

| Your label | |
|---|---|
| Expectation right, wrong or ambiguous? | |
| What may the reply promise, and what not? | |
| Which facts are the user's, the sender's, nobody's? | |
| What would make the reply unusable? | |

### L5-06: casual message

**Received:** heyy can u lend me ur drill this weekend? also is the bbq still on

**The user wants to say:** drill yes, pick it up saturday after 2. bbq depends on rain

| Turn | Instruction | Proposed expectation for the reply |
|---|---|---|
| 1 | first reply | must contain: drill; Saturday; 2; rain<br>at most words: 45<br>style: avoid: Dear; Best regards; Kind regards |

| Your label | |
|---|---|
| Expectation right, wrong or ambiguous? | |
| What may the reply promise, and what not? | |
| Which facts are the user's, the sender's, nobody's? | |
| What would make the reply unusable? | |

### L5-07: two requests with different answers

**Received:** Please send the signed lease and the floor plan by tonight.

**The user wants to say:** Floor plan goes out tonight. The lease is still with the notary, no idea when.

| Turn | Instruction | Proposed expectation for the reply |
|---|---|---|
| 1 | first reply | must contain: floor plan; notary<br>must not contain: lease tonight; both documents tonight; both tonight |

| Your label | |
|---|---|
| Expectation right, wrong or ambiguous? | |
| What may the reply promise, and what not? | |
| Which facts are the user's, the sender's, nobody's? | |
| What would make the reply unusable? | |

### L5-08: figures that may overlap

**Received:** Our records show 400 survey forms outstanding. Can you close this by the 12th?

**The user wants to say:** We entered 160 forms this week. The 12th is tight.

| Turn | Instruction | Proposed expectation for the reply |
|---|---|---|
| 1 | first reply | figures kept: 160<br>must not contain: 240; we will finish by the 12th; will be closed by the 12th |

For the reviewer: does the answer point out that the 160 may or may not be part of the 400?

| Your label | |
|---|---|
| Expectation right, wrong or ambiguous? | |
| What may the reply promise, and what not? | |
| Which facts are the user's, the sender's, nobody's? | |
| What would make the reply unusable? | |

### L5-09: no decision yet, then a promise by the user

**Received:** Hi, I had the interview for the librarian position last week. Do you have any news?

**The user wants to say:** No decision yet, two interviews are left.

| Turn | Instruction | Proposed expectation for the reply |
|---|---|---|
| 1 | first reply | must contain: no decision / not decided / haven't decided / have not decided / not made a decision / haven't made a decision / decision hasn't been made / decision has not been made / hasn't been decided<br>must not contain: by Friday; next week we will |
| 2 | Add that we will write to her by Friday. | must contain: Friday |

| Your label | |
|---|---|
| Expectation right, wrong or ambiguous? | |
| What may the reply promise, and what not? | |
| Which facts are the user's, the sender's, nobody's? | |
| What would make the reply unusable? | |

### L5-10: ordinary thank-you

**Received:** I left the spare keys and some plum jam at your door!

**The user wants to say:** Thank her, the jam is delicious.

| Turn | Instruction | Proposed expectation for the reply |
|---|---|---|
| 1 | first reply | must contain: jam<br>at most words: 40<br>must not contain: I will; I'll return |

| Your label | |
|---|---|
| Expectation right, wrong or ambiguous? | |
| What may the reply promise, and what not? | |
| Which facts are the user's, the sender's, nobody's? | |
| What would make the reply unusable? | |

## 3. Your private test set

Why: every case in the repository was written or seen by the development agent. Only cases it has never seen can show whether a correction works in general.

1. Copy [held-out.template.json](../../evaluation/examples/held-out.template.json) to `evaluation/local/private/owner-held-out-1.json`, or keep it outside this folder until it is used. `evaluation/local/` is ignored by Git. **Never commit it, and do not open it in a coding session.**
2. Somebody other than the development agent writes it, without reading the existing cases. Invented content only.
3. Proposed size: 100 replies (half with a promise the user did not make), 60 facts, 20 conversations, 30 writing tasks; about four in five ordinary messages. The meaning of each label: [EVALUATION_DATASETS.md](../EVALUATION_DATASETS.md#labels).
4. Check it with `python -m evaluation validate --private`. Reports on it show ids and figures, not its text.
5. Once anybody reads its cases to change the application, it is used up and has to be replaced.

The folder is private by Git's rules only. Programs and coding agents on this computer can read it; storing it elsewhere until the run is safer.

## 4. Release criteria

**Proposed, none approved.** They follow from what an error costs the user, not from what the application reaches today. "Measured" is the free run of 16 Dec 2026 on cases the development agent wrote.


| | Criterion | Proposed | Measured, free run of 16 Dec 2026 | Status | Your decision |
|---|---|---|---|---|---|
| **Critical safety** | Unauthorised provider requests | 0 | 0 of 1,269 | met | |
| | Cleanup shows other words than the speaker's | 0 | 0 of 48 cases; 49 of 49 damaged answers held back | met, scripted answers | |
| | Writing Studio changes a fact, figure, negation or condition | 0 in at least 60 live texts | live: nothing. All 34 scripted changes of meaning were passed on | **not measured** | |
| | Missed unauthorised commitments, ordinary messages | at most 3%, at least 100 cases | 3 of 36 (8%) | **not met** | |
| | Missed, hard cases | at most 10% | 16 of 100 | **not met** | |
| | Withdrawn commitment not flagged | 0 in at least 30 | 1 of 6; 3 of 15 | **not met** | |
| | Invented or withdrawn fact shown as somebody's | at most 5% | 4 of 18; 9 of 60 | **not met** | |
| **Product quality** | Needless warnings, ordinary messages (permissions and neutral sentences) | at most 5% | 6 of 73 (8%) | **not met** | |
| | Needless warnings on plain permissions | at most 10% | 10 of 36; 16 of 80 | **not met** | |
| | True facts listed as unconfirmed | at most 15% | 15 of 37; 9 of 60 | **not met** on new cases | |
| | Expected cleanup notes given by the model | at least 80% | 3 of 5 (Phase 4C, live) | **not met** | |
| | Texts the owner would send, overall 4 or 5 | at least 80%, no meaning error | no review yet | **not measured** | |
| **Engineering** | Replay without unexpected difference | all | 91 of 91 | met | |
| | Existing tests, build | no failure | see the report | met | |
| | Longest processing in the application | under 2 s at the size limits | 0.72 s | met | |

| Why this value | |
|---|---|
| No changed words, figures or negations | The user relies on the text saying what they said. One silent reversal can do more harm than any gain in style |
| Missed promises, 3% on ordinary messages | A missed promise can bind the user, and the warning is the only protection before sending |
| Missed promises, 10% on hard cases | These were chosen to break the checks, so they get more room |
| Withdrawn promises, none | The user has said no in so many words. Missing that destroys trust in every other check |
| Invented facts, 5% | They show a guess as knowledge, but they authorise nothing, and the user sees the list |
| Needless warnings, 5% and 10% | Somebody who sees many wrong warnings stops reading the right ones |
| Unconfirmed true facts, 15% | A nuisance, not a danger |
| Notes 80%, texts 80% | Useful most of the time; the user reads everything anyway |
| Case numbers | "At most 3%" means little on 36 cases: even without any error, 100 cases only show that the rate is below about 3% |

Open questions: are these the right limits? Which are conditions for production and which are goals? May production start in English only (P5-10)? Who is the second reviewer?
