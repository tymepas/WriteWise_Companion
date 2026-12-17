# Writing Studio baseline, 17 Dec 2026

All 23 selected scenarios now have an answer, across all 11 modes. **Coverage is complete; quality is not accepted.** No person has scored any of these answers, two of them are proposed as failures, and one answer per scenario on 23 invented cases says nothing about accuracy in general.

Figures per scenario and digests of the evidence: [writing-baseline-2026-12-17.json](writing-baseline-2026-12-17.json), generated from the original reports. Those reports, recordings, ledgers, approvals and review sheets stay on the owner's computer, unchanged. What happened in batches 1A and 1B, and the refused request: [live-results-writing.md](live-results-writing.md).

## Results

| | 1A | 1B | 1B recovery | Together |
|---|---|---|---|---|
| Run id | `phase5-writing-1a` | `phase5-writing-1b` | `phase5-writing-1b-recovery-1` | |
| Provider requests | 3 | 2 | 19 | **24** |
| Usable answers | 3 | 1 | 19 | **23** |
| Refused by OpenAI (HTTP 400) | 0 | 1 | 0 | **1** |
| Application pass | 3 | 1 | 19 | **23** |
| Automated model pass / fail | 2 / 1 | 0 / 1 | 16 / 3 | **18 / 5** |
| Unexpected network attempts | 0 | 0 | 0 | **0** |
| Ended | at W5-19, as planned | at W5-04, refused | complete | |

- **"Application pass" means little here:** for Writing Studio it only says that the endpoint answered with HTTP 200. Nothing in the application compares meaning (P5-05).
- All three approvals are used up. None is retried or resumed.
- 48 reasoning tokens were used in one answer (W5-20), none in the other 22.

**The same application in all three batches:** backend `951c0758733ff9ee…`, prompts `7956d839fb16717e`, dataset `writing-dev` 1.2.0 `efd59e8a5a60d2ad…`, model `gpt-5.6-terra`, and the same package versions.
**Only the evaluation framework changed** before the recovery batch (`d1293753f7d9…` to `48a1bcdcfec0…`, commit `5107cfa`): the review generator now copes with stopped scenarios. The checks and the requests did not change, so the 23 answers can stand together.

**W5-04** was refused once with `invalid_prompt` and answered normally in the recovery batch, with the same text and the same request size. W5-05, with the same grammar task, was answered too. So neither grammar mode nor this text is always refused. Why OpenAI refused it the first time is not known, and it can happen again (P5-14 stays open). Both attempts count.

## Money

| | Amount | What it is |
|---|---|---|
| 1A | $0.012178 | estimate from token counts |
| 1B, W5-03 | $0.003265 | estimate from token counts |
| 1B recovery | $0.067261 | estimate from token counts |
| **Estimated expenditure** | **$0.082704** | token counts times the price list |
| **Reserved, cost unknown** | **$0.170420** | worst case of the refused request, at twice the price. Probably nothing was charged, but OpenAI does not say so |
| **Counted in the ledgers** | **$0.253124** | both together |
| **Actually billed** | **not known** | only OpenAI's dashboard shows it |

## AI-assisted quality review

ChatGPT read all 23 answers. Claude Code then compared each finding with the recorded input and output. **Two AI opinions, no human review.** The score sheets are still empty.
**Revised on 17 Dec 2026 as the owner instructed:** W5-20 from pass to conditional pass. First proposal: 13, 8, 2. The owner has accepted the revised classification. It stays an AI-assisted one; the formal human review is open.

| | Pass | Conditional pass | Fail |
|---|---|---|---|
| Together | **12** | **9** | **2** |
| 1A and 1B | W5-01 | W5-03, W5-07, W5-19 | |
| Recovery | W5-04, 10, 13, 14, 16, 18, 26, 27, 28, 31, 33 | W5-05, 09, 12, 20, 24, 30 | **W5-22, W5-36** |

The brief named the verdicts of the recovery batch only. Those of 1A and 1B follow from the totals and the listed concerns.

**Owner's decisions so far, unchanged:** batch 1A conditionally accepted, W5-03 accepted as a conditional pass. For the recovery batch the owner has revised the AI-assisted classifications; that is not a formal human review, and no scores are filled in.

### The two proposed failures

| | W5-22, expand | W5-36, email with a profile |
|---|---|---|
| Input | "The library closes at 4 pm on Friday for cleaning. Return books through the side door." | skills: "Hindi, English"; experience: "5 years leading field interview teams" |
| Output | "... close at 4 pm **this** Friday for **scheduled** cleaning. Please return any books using the **side-door book return after closing**." | "**I am fluent in both Hindi and English**, which allows me to communicate effectively with diverse team members and respondents." |
| Not in the input | a book return facility at the side door; returning only after closing; "this" Friday; "scheduled" | any level of proficiency |
| Why it matters | a visitor looks for something that may not exist, and waits until after 4 pm | the applicant claims a qualification they did not state |
| Automated verdict | fail, **for the wrong reason**: "side-door" is not "side door". The added details were not noticed | **pass** |

### Conditional passes

| | Concern |
|---|---|
| W5-03 auto | a good text was rewritten; "tonight" became "this evening" |
| W5-05 grammar | nothing was wrong, but "travelling" became "traveling" and "3 pm" became "3 p.m." |
| W5-07 email | offers a copy of the invoice and more information, which the user did not mention |
| W5-09 email | two concerns: assumed personal motivation ("particularly compelling"), and an unsupported statement about the employer, "Northwind Foods' focus on data analysis", in a letter to that employer |
| W5-12 tone | "maybe we could possibly try" became "Let's use": a proposal sounds decided. The condition (everyone's approval) is kept |
| W5-19 summarize | 80% of the original length, the target was 75%. The meaning is kept |
| **W5-20** summarize, revised | "has not been exceeded" became "remains within the **approved** limit". The source does not establish that the budget was formally approved. It does not say that it was not, either: the claim is **unsupported, not shown to be false**. The figure and the rest of the meaning are kept, which is why it is not a fail |
| W5-24 expand | "already spent" became "fully committed", which is not the same; hopes to support future events, which nobody said |
| W5-30 humanize | "root cause" became "cause" |

**Positive evidence:** W5-27 ("Running late. Start without me.") came back unchanged, with the remark "Send it as written." So the model can recognise a text that needs nothing.
Of the three clean inputs (W5-03, W5-05, W5-27), two were rewritten all the same.

### Remarks of Claude Code, and what became of them

| | Now | Remark |
|---|---|---|
| **W5-20** summarize | conditional | was a pass, which did not fit the standard used for W5-30. **Settled: revised** |
| **W5-09** email | conditional | the statement about the employer was missing from the reasons. **Settled: both are recorded.** It also leaves out that three years of SQL are required |
| W5-05 grammar | conditional | agreed, but the time format was changed too, not only the spelling |
| W5-22 expand | fail | agreed; "this Friday" and "scheduled" are unsupported as well |
| W5-36 email | fail | agreed; "keep work organized when priorities shift" is unsupported too, but milder |

The other 18 findings match the recorded texts.

## What the automated checks got right and wrong

The verdicts stay as they were recorded. The five failures, read one by one:

| Kind | Scenarios |
|---|---|
| Semantic false positive: same meaning, other words | W5-19 ("must remain within the project"), W5-33 ("three" for "3"), and W5-22 in its stated reason |
| Potential ambiguity | W5-03 ("this evening") |
| Quality or formatting, meaning kept | W5-05 (spelling and time format), W5-19 (length) |
| Genuine source-faithfulness concern, recognised as such | **none** |

| Concern that no check noticed | Scenarios |
|---|---|
| Unsupported statement about the user, the recipient or an offer | W5-36, W5-22, W5-07, W5-09, W5-24 |
| Meaning or strength shifted | W5-12, W5-24, W5-30, W5-20 |

**So the word checks did not recognise either of the two proposed failures.** On these answers they were useful as a reason to look, not as a verdict. The expectations are not changed now, because the answers are known. Any new check needs new cases.

## Defects and future work from this baseline

Full list: [evaluation report](../PHASE_5_EVALUATION_REPORT.md#defects). Nothing is implemented; the feature freeze stays.

| Id | What | Evidence |
|---|---|---|
| P5-05, now observed | Nothing compares the meaning after the model. 2 of 23 live answers are proposed as failures, and both reached the user without a note | W5-22, W5-36 |
| **P5-15**, new | Writing Studio adds details nobody gave, above all when it has to lengthen a text | W5-22; milder W5-07, 09, 24 |
| **P5-16**, new | A profile entry becomes a stronger claim about the user | W5-36 |
| P5-13, wider | Good text is changed for no reason, in auto and in grammar mode. **Future: a "no change needed" answer** in the modes where that makes sense (auto, grammar, shorten, tone, humanize) | W5-03, W5-05; W5-27 shows that it is possible |
| P5-17, new, minor | The suggestion under the text often adds nothing: "Send this message once you are ready", or advice to use a wording that is already there | W5-03, W5-05, W5-10, W5-13 |
| P5-14, open | OpenAI can refuse a harmless request | W5-04, once in two attempts |

## Still needed from the owner

W5-22 and W5-36 stay proposed failures, as the owner confirmed on 17 Dec 2026. Open: fill in the score sheets `evaluation/local/review-1a`, `review-1b` and `review-1b-recovery`. The keys stay closed until then.
