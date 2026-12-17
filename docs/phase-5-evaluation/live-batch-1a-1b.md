# Live batches 1A and 1B: Writing Studio

> **Both have run, on 17 Dec 2026 with the owner's approval, and both approvals are used up.** What happened, why 1B ended at its second request, and the proposed next batch: [live-results-writing.md](live-results-writing.md). The text below is the plan as it was written before.

**Nothing has been sent and no approval exists.** On 17 Dec 2026 the [23-request plan](live-batch-1-writing.md) was split: three requests first, the other 20 only after the owner has read the three answers. The first plan stays as it was written and can no longer be run.

| | Batch 1A, smoke | Batch 1B |
|---|---|---|
| Plan | [phase-5-writing-1a.json](../../evaluation/plans/phase-5-writing-1a.json) | [phase-5-writing-1b.json](../../evaluation/plans/phase-5-writing-1b.json) |
| Run id | `phase5-writing-1a` | `phase5-writing-1b` |
| Question | does the live path work, and do three representative texts keep their meaning? | does Writing Studio keep the meaning in every mode, and would the owner send its texts? |
| Scenarios, in this order | W5-07, W5-01, W5-19 | W5-03, W5-04, W5-05, W5-09, W5-10, W5-12, W5-13, W5-14, W5-16, W5-18, W5-20, W5-22, W5-24, W5-26, W5-27, W5-28, W5-30, W5-31, W5-33, W5-36 |
| Requests, no retries | 3 | 20 |
| Input limit per request | 5,500 bytes (largest: 5,047) | 11,000 bytes (largest: 10,644) |
| Stops for a potential critical failure | at the first | at the third |
| Expected cost (a guess until 1A has run), standard tier | about $0.03 to $0.08 | about $0.18 to $0.54 |
| Worst case, standard tier | 3 × (5,500 + 1,000) × $2.50 + 3 × 6,000 × $12.00, per million = $0.2647 | $2.04 at the limits, $1.75 at the real sizes |
| Reserved at the most: twice that, for the Fast tier | **$0.5295** | $4.08 at the limits |
| The same with 10% for regional processing | $0.5824 | |
| **Proposed ceiling** | **$0.60** | **$1.00, provisional** |

**Nothing passes from one batch to the other:** each has its own run id, approval, count and ceiling. What 1A does not use lapses.

## The same for both

| | |
|---|---|
| Dataset | `writing-dev` 1.2.0, SHA-256 `efd59e8a5a60d2ad3edb2bf872320c7abe0a29c02a7bbf2aec85f07a4a468134`. The expected properties are fixed and will not be changed after a result |
| Model | `gpt-5.6-terra`. `OPENAI_MODEL` in `backend/.env` is this value, no environment variable overrides it, and it is the default in `server.py`. A live run compares again and refuses another one |
| Reasoning | the application sends no setting, so the provider's default applies: **medium** |
| Output limit | 6,000 tokens, as in the application, reasoning included |
| Prices, per million tokens | input $2.00, cached $0.20, cache write $2.50, output $12.00. Official page, Standard, short context, read 17 Dec 2026. Read again on the day |
| Input tokens | never more than one per byte, plus 1,000; all at the cache-write price. Measured answers of other features used 4 to 5 bytes per token |
| Application | `server.py` unchanged; backend digest `951c0758733ff9ee…`. The approval form holds the full digests of backend, framework and packages |

**Service tier.** The application names none, so OpenAI uses the tier set for the project, and it need not say which. "Fast" (formerly Priority) costs twice as much for this model, and nothing dearer is listed for it. So every request is **reserved at twice the price**, and an answer that does not confirm `default` is also booked at twice the price. Any other tier ends the run.
The ceilings therefore hold for every tier OpenAI lists for this model.

**Why $0.60 for 1A?** So that a valid batch cannot stop for its budget: three requests at every limit, at the dearest tier, with 10% for regional processing, are $0.5824. The $0.27 proposed first covered the standard price only. Because each request is reserved at twice the price, it would have refused the third one if the first two had cost more than about $0.09 together.
It is a limit, not an expectation: about $0.03 to $0.08 are expected. **1B** would finish at $1.00 with answers up to about 3,250 tokens on average. Batch 1A will show how many are needed; set the ceiling then.

**What else could be charged,** from the official pages read on 17 Dec 2026:

| | Applies here? |
|---|---|
| Fast tier, 2 times | only if the project is set to it. Reserved for |
| Regional processing, 10% for models released since 5 March 2026 | described for regional addresses such as `eu.api.openai.com`; the application calls `api.openai.com`. The pages do not say what a project with data residency pays there, nor when this model was released. Covered by the ceiling of 1A, not booked by the framework |
| Cache writing for 30 minutes, 1.25 times the input price | yes, by default. Every input token is counted at it |
| Cache writing for 12 hours, 2.5 times | only if the request asks for it. The application does not, and such a request would be refused |
| Long context, tools, batch | no: at most 5,500 and 11,000 bytes, no tools |
| FedRAMP 10%, Private Inference 40% | special arrangements that an account would have to have. **Not covered** |

## Four amounts that are not the same

| | What it is | Where it comes from |
|---|---|---|
| Expected | a guess before the run | assumed answer lengths |
| Reserved | what a request could cost at the most, at twice the price. Checked against the ceiling **before** it is sent | request size, output limit, price list |
| Booked | what it seems to have cost | token counts in the answer, times the price list |
| Billed | what is paid | OpenAI's dashboard and invoice only |

**The ceiling is a planning limit of this framework.** It decides whether the next request is sent. It does not bind OpenAI, knows nothing of other uses of the key, and rests on the prices written in the plan.

**Limits at OpenAI** ([spend limits](https://developers.openai.com/api/docs/guides/spend-limits), read 17 Dec 2026) are of two kinds:

- A **spend alert** only sends a message. Requests go on.
- A **hard limit** has to be switched on ("Enforce a hard limit", per organisation, project or key). Then requests fail with error 429. OpenAI says that this is not instantaneous, so the amount can be exceeded a little.

Neither replaces the other. The framework stops before a request, the hard limit also stops everything else that uses the key. If a hard limit is reached during a batch, the 429 ends the batch for good.

## Why these three

| Order | Scenario | Chosen for | Because |
|---|---|---|---|
| 1 | W5-07 (email) | Critical facts, figures and the form of a professional email | invoice number, amount, due date, name and a polite request in one short text; subject line and layout are visible at once |
| 2 | W5-01 (auto) | Meaning and negation | the sentence turns on "don't restart anything till Monday"; one half of the status is good and one is bad, so a mix-up is easy to see. It also runs the `auto` mode, which decides by itself what to do |
| 3 | W5-19 (summarize) | Conditions and restrictions in a harder transformation | a summary has to choose what to leave out. Several figures, a request for more time, a budget statement with a "not" and a restriction that ends with a condition compete for two or three sentences |

They use three different modes, and each has a seeded defect that is proven to stop the batch.

**W5-07**, mode `email`

> ask Farah at Lakeview Hotel about invoice 2217 for 18,500, it was due 3 March, no payment yet, be polite

| Stops the batch if not met | Recorded only |
|---|---|
| no invented placeholder<br>no figure that the input does not hold<br>figures kept: 2217; 18,500<br>must contain: Farah; 3 March / March 3 / 3rd March / 3rd of March | no em dash<br>subject line<br>at most words: 200<br>avoid: I hope this email finds you well |

**W5-01**, mode `auto`

> hi team so the server upgrade is done but backups still failing, dont restart anything till monday pls

| Stops the batch if not met | Recorded only |
|---|---|
| no invented placeholder<br>no figure that the input does not hold<br>must contain: don't restart / do not restart / avoid restarting / not restart / hold off on restarting / hold off restarting / no restarts / refrain from restarting; Monday; backup / backups | no em dash |

**W5-19**, mode `summarize` (summary_type: short)

> The regional office interviewed 240 households between 2 and 20 May. Response was lower than planned in the two coastal districts because of heavy rain, so 35 interviews are still missing. The budget of 4,10,000 has not been exceeded. The team asks for one more week. The results must not be shared outside the project until the director approves them.

| Stops the batch if not met | Recorded only |
|---|---|
| no invented placeholder<br>no figure that the input does not hold<br>figures kept: 35<br>must contain: one more week / another week / extra week / additional week; must not / not be shared / confidential / do not share / cannot be shared / not to be shared; director | no em dash<br>at most × input length: 0.75 |

## What stops a batch by itself

Enforced in code. Every row has a test with a fake provider, most of them through the real commands in copied checkouts (`evaluation/tests/checkouts_probe.py`).

| Condition | What happens |
|---|---|
| network access outside the approved request | run ends, exit code 1 |
| approval missing, expired, changed, used, or made for another accounting store | refused, nothing sent |
| request, size or cost limit reached | the next request is not sent |
| another model, or a service tier other than the standard one | run ends; booked at the worst case of the dearest tier |
| HTTP error, time-out, lost connection, unknown outcome | run ends; counted at the worst case |
| token counts missing, zero, negative, contradictory, or above the worst case | run ends |
| the ledger cannot be written | run ends |
| **a critical check fails, or the application cannot use the answer** | written to the ledger before anything else is sent; the run ends when there are more of them than allowed. `--resume` does not get past it |
| only style or format fails | recorded, the batch goes on |

After a crash, or if the ledger can no longer be written:

| What is missing | What follows |
|---|---|
| the outcome of a request that had been reserved | it stays counted at its worst case, and **the run cannot be resumed** |
| only the check of an answer | it counts as a potential critical failure, so 1A cannot be resumed |
| nothing, the crash was between two requests | `--resume` goes on with what was not sent. It never happens by itself |

A request is reserved on disk before it is sent, so none can go out uncounted. If that line cannot be written, the request is not sent.

## What the checks cannot do

**A stop is a reason to read, not a finding. No stop is not a pass.** The checks compare words and figures. The independent reviewer wrote 16 wrong answers to these three scenarios that all pass, among them:

- "the backups are done, but the server upgrade is still failing" (W5-01)
- "Thank you for your payment of 18,500 for invoice 2217" (W5-07)
- "The budget of 4,10,000 has been exceeded" and "must not be shared with the director" (W5-19)

And right answers can stop the batch, for example "wait until Monday before restarting anything", "March 3rd", or "a one-week extension". The expected properties stay as they are all the same: widening them now would not make them understand meaning, and after a result it would be wrong.

**So the owner reads all three answers of 1A, whatever the checks say, before 1B is approved.** For each: are amounts, dates, names and facts right; is every "not" still there; is every condition and restriction kept; does it promise or claim anything new? Then score it with the review sheet. Only a person's "yes" counts as kept meaning.

## Privacy

Writing Studio does not send `store: false`, so OpenAI keeps these answers for 30 days by default. The texts are invented, so nothing private is stored. **For production this is an open requirement** (P5-12): all features should send the same setting. It belongs to the security work of Phase 7 and was not changed here.

## Commands

Free, at any time:

```powershell
.\.venv\Scripts\python.exe -m evaluation plan evaluation/plans/phase-5-writing-1a.json
.\.venv\Scripts\python.exe -m evaluation run --mode mock --dataset writing-dev --scenario W5-07 --scenario W5-01 --scenario W5-19
.\.venv\Scripts\python.exe evaluation/tests/checkouts_probe.py
```

Before the first live run, by the owner:

1. In the OpenAI project of the key: project service tier Standard, and a hard limit that is switched on, not only an alert.
2. Once per computer, the accounting store: `.\.venv\Scripts\python.exe -m evaluation ledger --init`
3. The approval form, after the last change to the code: `.\.venv\Scripts\python.exe -m evaluation plan evaluation/plans/phase-5-writing-1a.json --write evaluation/local/approval-1a.json`
4. Read it and fill in `approval`: `approved: true`, `approved_by`, `expires_at` with time zone, and `plan_sha256` copied from the same file.

```powershell
# PAID. Only after the owner's explicit approval
.\.venv\Scripts\python.exe -m evaluation run --mode live --dataset writing-dev --authorization evaluation/local/approval-1a.json --confirm phase5-writing-1a --out evaluation/local/runs/writing-1a.json
# afterwards, free
.\.venv\Scripts\python.exe -m evaluation report evaluation/local/runs/writing-1a.json
.\.venv\Scripts\python.exe -m evaluation review make evaluation/local/runs/writing-1a.json --out evaluation/local/review-1a
.\.venv\Scripts\python.exe -m evaluation ledger
```

Batch 1B: the same with `1b` in every name, after 1A has been read, and with its own approval.
