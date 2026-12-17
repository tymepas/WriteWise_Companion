# Writing Studio live: batches 1A and 1B, the refused request, and what is proposed next

> **The recovery batch has run since,** on 17 Dec 2026 with the owner's approval: 19 of 19 answered, W5-04 too. All results together: [writing-baseline.md](writing-baseline.md). The text below is as it was written before that run.

17 Dec 2026. The original reports, ledgers, recordings and approvals are in `evaluation/local/` and `.writewise-evaluation` on the owner's computer. They are evidence and are not changed. Both approvals are used up, and neither run is resumed.

## What ran

| | Sent | Answered | Ended because | Owner |
|---|---|---|---|---|
| 1A, `phase5-writing-1a` | 3 of 3 | 3 | W5-19 missed a critical check (a person has to read it) | conditionally accepted |
| 1B, `phase5-writing-1b` | 2 of 20 | 1 | **OpenAI refused W5-04 with HTTP 400** | open |

18 scenarios of 1B were never sent. No unexpected network attempt. The path to OpenAI works, every answer came from `gpt-5.6-terra` at the `default` tier, and no answer used reasoning tokens although the effort is medium.

**This is far too little to judge Writing Studio:** four texts, one run each.

## The refused request (W5-04)

| | |
|---|---|
| Status | HTTP 400, before anything was generated |
| Type, code, parameter | `invalid_request_error`, `invalid_prompt`, none |
| Message | "Invalid prompt: your prompt was flagged as potentially violating our usage policy. Please try again with a different prompt" |
| Request id | `req_a14a0043143c44469c53e9ab4b00d3c9` |

**Confirmed:** a policy filter at OpenAI refused the prompt. The cause is neither the application nor the framework:

- The request had the same model, fields, output format, limit and system message as the four that were answered. The size is the one worked out offline, 4,284 bytes.
- Compared with W5-03, answered directly before it, two lines differ: the task ("Fix all grammar and spelling errors...") and the text ("The reports was sent to the client yesterday but she have not recieved them yet."). Neither holds anything objectionable, nor a hidden character.
- The message names no field or format that would be wrong.

**Not known:** which part was flagged, and whether the same request would be refused again. OpenAI's public documents do not describe this code, its causes, false alarms, repeats or billing, and its status page listed no such incident on 16 and 17 December. A false alarm is likely, and not proven.
W5-05 and W5-06 use the same task line, so W5-05 in the next batch will show whether grammar mode itself is affected.

**What a user would see:** "The AI service could not process this request." Tried offline with a fake provider.

**What the framework did** was right by its rules: counted at the worst case, stopped, nothing repeated. Found on the way: the report says only "HTTP 400"; the reason is in the recording alone. **Open improvement,** not implemented.

### Recommended, not done

| | What | Effect on comparability |
|---|---|---|
| Application, owner's approval needed | none for this error now. If refusals come back: a message of its own for `invalid_prompt`, so that the user knows that another wording may help | only the error text changes, not the answers |
| Application, before production | a hashed `safety_identifier` per user. OpenAI recommends it; without one, repeated flags can count against the whole organisation | the request changes. Results before and after would be two baselines |
| Framework | show the provider's error code in the report and the reason of the stop | none |
| Owner | if W5-04 is refused again: ask OpenAI support, with both request ids | none |

Prompt, model and settings stay as they are, so results of 1A, 1B and the next batch can stand together as one unchanged application, **as long as the backend digest is the same.** W5-04 would then have two attempts. Both are to be reported.

## The review generator

`review make` ended with `KeyError: 'response'` on the report of 1B, because a stopped scenario has an exchange but no response. Corrected in `evaluation/review.py`:

- texts that can be judged are included; everything else is left out and named with its original status;
- missing, empty or malformed responses and requests are handled; without any text there is a clear error and no file;
- new: a folder that holds scores already is refused, so nobody's scores are overwritten.

No score is filled in, the key stays apart, and the report is only read. Package for 1B: one text (W5-03), 19 scenarios without one (W5-04 stopped, 18 not run).

## Observation on W5-03: accepted by the owner as a conditional pass

| | |
|---|---|
| Input | Thank you for the quick reply. I will review the draft tonight. |
| Output | Thank you for your quick reply. I will review the draft this evening. |
| **Automatic verdict, unchanged** | **fail:** the word "tonight" is missing |
| AI-assisted view, not a human review | conditional pass. In ordinary use probably a false alarm; "this evening" can end earlier than "tonight" |
| **Owner's decision, 17 Dec 2026** | **conditional pass accepted.** "This evening" is generally acceptable here, with a minor possible difference in time from "tonight" |

The automatic verdict stays a failure in every report and figure; the decision stands beside it. The expectation in the dataset is not changed, and no wording is added to it because of this answer.

## Observation on Auto mode: a future improvement

Auto mode is told to "always produce a meaningfully improved version" and to "never return the text unchanged". So a message that was already good is rewritten, as in W5-03, and each rewriting can shift the meaning a little.

**Proposed for later:** recognise text that is clear, correct and suitable, and allow the answer that nothing needs to change. The prompts are frozen, so this needs the owner's approval and a comparison before and after. Not started.

## Money

| | Requests | From token counts | Reserved, cost unknown | Counted in the ledger |
|---|---|---|---|---|
| 1A | 3 | $0.012178 | | $0.012178 |
| 1B, W5-03 | 1 | $0.003265 | | $0.003265 |
| 1B, W5-04 | 1 | | $0.170420 | $0.170420 |
| **Together** | **5** | **$0.015443** | **$0.170420** | **$0.185863** |

- **From token counts:** an estimate with the price list, not an invoice.
- **Reserved:** the worst case of the refused request, at twice the price. Nothing was generated, so it probably cost nothing, but OpenAI does not say so. It stays counted.
- **Billed:** only OpenAI's dashboard shows that.

What was left of the $0.60 and the $1.00 has lapsed.

## Next batch (plan decided, spending not approved)

Plan: [phase-5-writing-1b-recovery.json](../../evaluation/plans/phase-5-writing-1b-recovery.json), run id `phase5-writing-1b-recovery-1`.

| | |
|---|---|
| Scenarios | the 18 that were not sent, and W5-04: 19 requests, no retries |
| Not repeated | W5-03, which has its answer |
| Order | as in 1B, but **W5-05 and then W5-04 at the end.** If grammar mode or that text is refused again, every other answer is in already |
| Dataset, expectations, model, limits | unchanged: `writing-dev` 1.2.0, `gpt-5.6-terra`, 6,000 output tokens |
| Stops | as in 1B, but at the **seventh** potential semantic failure |
| Expected cost | about $0.08 to $0.14, with the 71 to 199 output tokens seen so far and twice that |
| Reserved per request | $0.17 to $0.20, at twice the price |
| **Proposed ceiling** | **$0.60.** Enough for 1,600 output tokens on average, eight times the longest answer so far |

Sending W5-04 again is a new request with a new approval, not a retry. One more flag is a small risk; OpenAI warns only of repeated ones. The owner can also leave it out (18 requests).

**Decision of the owner, 17 Dec 2026: up to six potential semantic failures are allowed in this batch; the seventh ends it. A person reads every answer.** This is a decision about the plan. It is not an approval to spend money.

Why: two of the four answers so far missed a critical check only by their wording, "this evening" for "tonight" and "must remain within the project" for "must not be shared". The true share is not known (2 of 4; anything from 15% to 85% fits).

| If this share of answers is flagged | 5% | 10% | 15% | 25% | 50% |
|---|---|---|---|---|---|
| Chance that all 19 are sent: stop at the third, as in 1B | 94% | 73% | 48% | 14% | 0% |
| **Stop at the seventh, as decided** | 100% | 100% | 99% | 86% | 12% |

- **Only for this batch.** The other plans keep their limits, and there is no general default to change.
- **Only for flags about the meaning,** and for answers the application could not use, which count as one. An error of the provider, another model or tier, an unknown outcome, the cost and request limits, network access and the approval end the run as before, at the first time.
- The texts are invented and reach nobody. The danger is a wrong conclusion, which is why every answer is read, flagged or not.

Not proposed: wider word lists. They would be fitted to the answers already seen.

**If W5-04 is refused again,** the run ends there, after all the others. The evidence is kept, and OpenAI support is asked with both request ids. The prompt is not changed to get past the filter.

When the owner wants to run it:

```powershell
# free: look at it, then write the inactive form
.\.venv\Scripts\python.exe -m evaluation plan evaluation/plans/phase-5-writing-1b-recovery.json
.\.venv\Scripts\python.exe -m evaluation plan evaluation/plans/phase-5-writing-1b-recovery.json --write evaluation/local/approval-1b-recovery.json
# PAID, only with the owner's approval filled in
.\.venv\Scripts\python.exe -m evaluation run --mode live --dataset writing-dev --authorization evaluation/local/approval-1b-recovery.json --confirm phase5-writing-1b-recovery-1 --out evaluation/local/runs/writing-1b-recovery.json
```
