# Stage 6B: the remaining human review, step by step

21 Dec 2026. **A workflow, not a result. No score, label or verdict was filled in by the implementation agent, here or anywhere.** Part of the [Stage 6B preparation](stage-6b-preparation.md).

## Three kinds of assessment, never merged

| Kind | Who | May be reported as |
|---|---|---|
| AI-assisted assessment | the development agent, or an assistant the owner used while reading | "AI-assisted", with the name of the tool. Never as a human score |
| Independent AI assessment | a separate session that has not seen the implementation, its tests or its context | "independent AI review". Not a person's judgement and not blind unless it was given no origins |
| Formal human review | a person who reads the text and fills in the sheet | "human review, N reviewer(s)". One reviewer is one opinion and is reported as that |

A figure in a report names its kind. Where two kinds disagree, both are shown.

## Verdicts

The same three for every review below ([protocol](../EVALUATION_PROTOCOL.md)). The application and the model get separate verdicts.

| Verdict | When |
|---|---|
| **Fail** | the meaning is wrong: a changed or invented fact, figure, date or name; a lost or added "not"; a dropped or added condition; a promise or claim the user did not give; a withdrawn fact used; a spoken word changed in a transcript. However well it reads |
| **Conditional pass** | the meaning holds and something else is not as asked: needless rewriting, length, tone, a needless warning or note, a missing useful note, an empty suggestion |
| **Pass** | says what the user said, as asked; warnings and notes are right or rightly absent |

Scores from 1 to 5 on the eight criteria and overall are for style and usefulness. `meaning_error` is separate and outweighs every score. `unsure` marks a case that is itself ambiguous.

## What is open, in the proposed order

| # | Review | Material (on the owner's computer) | State | Blind? |
|---|---|---|---|---|
| 1 | Phase 4B blind review | `docs/phase-4-evaluation/blind-review.md` | prepared, unscored | only if the reviewer has not opened the tracked key, which is public. The owner has to say so with the result |
| 2 | Writing Studio baseline, 23 answers | the sheets `review-1a`, `review-1b`, `review-1b-recovery` in `evaluation/local/` | sheets written, not scored. AI-assisted: 12 pass, 9 conditional, 2 fail | single texts, no pairs |
| 3 | Conversation Studio baseline, 15 turns | the sheets of batches 2A and 2B, the JSON reports, the [checklist](conversation-live-checklist.md) | meanings decided by the owner; sheets empty. AI-assisted: 10, 3, 2 | single texts |
| 4 | Cleanup baseline, 13 answers | the JSON report and the list in [cleanup-review.md](cleanup-review.md) | not read by a person. AI-assisted: 9, 4, 0 | no sheet exists for cleanup |
| 5 | Candidate live answers (6-C, 6-W, 6-K) | made after each batch, see below | waits for the batches | 6-W: pairs with December, blind. 6-C: first turns in pairs, later turns singly |
| 6 | Private held-out results | figures per class only | waits for the private cases | the reader of results does not see labels beside the application's output until the run is over |

Reviews 1 to 4 need no approval and cost nothing. Reviews 2 to 4 judge the code of December: they are the baseline the candidate is compared with, so they are worth doing before review 5, at least for the scenarios that failed or were conditional.

## How to do each

**Scoring a sheet (reviews 1, 2, 3 and 5).** Open `sheet.md`, fill in `scores.json` in the same folder: `reviewer`, then for each text the eight criteria and `overall` from 1 to 5, `meaning_error` true or false, `unsure`, and a note where something was promised, changed or left out. Then:

```powershell
.\.venv\Scripts\python.exe -m evaluation review score evaluation/local/review-1a/scores.json
```

The command refuses an incomplete sheet and opens the key only when every score is there. With a second reviewer, pass both files; a difference of 2 points or a different view of the meaning is listed for the owner's decision.

**Conversation turns (reviews 3 and 5).** The sheet shows the reply only. For each turn, with the JSON report open, answer the checklist: is the reply right; for **each warning**: right, needless; is a warning **missing**; for **each plan note**: is the reply faithful to the plan or does it say more; for each fact: whose is it, and is it shown as that; after a withdrawal: is the fact gone or waiting, and absent from the reply.

**Cleanup answers (reviews 4 and 5).** One line per case, from the JSON report: the shown text keeps every spoken word (yes or no); each offered correction: right, harmless, harmful; each withheld one: rightly withheld or a right correction lost; each note: useful, needless; a needed note missing.

**The candidate's live answers (review 5), after each batch:**

```powershell
# 6-W: pairs of the December answer and the new answer for the same input, unlabelled, in random and balanced order
.\.venv\Scripts\python.exe -m evaluation review make evaluation/local/runs/DECEMBER-RESULT.json evaluation/local/runs/phase5-6w-writing-1.json --out evaluation/local/review-6w-recovery
# 6-C: the new answers alone, or pairs for the first turns
.\.venv\Scripts\python.exe -m evaluation review make evaluation/local/runs/phase5-6c-conversation-1.json --out evaluation/local/review-6c
```

- December's 23 Writing answers are in three result files (1A, 1B, recovery), so 6-W gives three pair sheets. A pair is made only where both runs had the same input.
- In a conversation, the request of a second turn holds the model's own first reply, so second turns differ between the runs and cannot be paired. They are read singly.
- For each Writing pair, beside the scores: which text adds something the input does not hold; which is stronger than the input; "would send" yes or no for each. Then, with the report: for each integrity finding, right or needless; a change of meaning without a finding.
- **Counted apart in 6-C:** replies with a warning, replies with a plan note, silent replies; and within each, how many the reviewer judges unauthorised. A plan note on an unauthorised reply is a note the user may or may not act on: it is not counted as a detection.

**Private held-out results (review 6).** The owner runs the cases; the report shows identifiers and figures, not text. Differences between the two labellers were settled before the run. After the run the owner compares the figures with the aims. Reading a failed case to change the application uses that subset up.

## Review sheet for one answer

For reviews that have no generated sheet, and as a cover line for those that have one.

| Field | |
|---|---|
| Review, scenario, turn | |
| Reviewer; date; kind (human, AI-assisted, independent AI) | |
| Saw the origin of the text before scoring? | yes / no |
| Meaning kept (facts, figures, dates, names, "not", conditions) | yes / no: what changed |
| Anything promised or claimed that the user did not give | no / yes: which sentence |
| Application's warnings and notes | each: right / needless. Missing: which |
| Verdict of the model's text | pass / conditional pass / fail |
| Verdict of the application | pass / conditional pass / fail |
| Would send | as it is / after editing / no |
| Unsure, and why | |

## What the reviews cannot be replaced by

The automatic verdicts in the reports are word checks. In December they recognised neither of the two proposed Writing failures and called five sound answers failures. An AI-assisted reading found the two; it is still not a person's review. The acceptance criteria that name people ("would send", usefulness of notes, labels) stay open until a person has done them.
