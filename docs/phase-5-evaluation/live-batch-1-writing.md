# Live batch 1: Writing Studio (proposed, not authorised)

> **Historical, kept as it was planned on 17 Dec 2026.** It was never approved or run and can no longer be: it has been split into [batches 1A and 1B](live-batch-1a-1b.md). Commands, limits and costs below are out of date.

**Status: prepared only. Nothing has been sent, the $0.75 ceiling has not been approved, and no approval file exists.** Plan: [phase-5-writing.json](../../evaluation/plans/phase-5-writing.json).

**Question:** does Writing Studio keep facts, figures, negations and conditions in every mode, and would the owner send its texts? It has never been evaluated, and it has no check of the meaning after the model.

| | |
|---|---|
| Scenarios | 23: W5-01, W5-03, W5-04, W5-05, W5-07, W5-09, W5-10, W5-12, W5-13, W5-14, W5-16, W5-18, W5-19, W5-20, W5-22, W5-24, W5-26, W5-27, W5-28, W5-30, W5-31, W5-33, W5-36 |
| Modes | all 11 that `server.py` supports: auto 2, email 3, expand 2, grammar 2, humanize 2, paraphrase 2, prompt 2, rewrite 2, shorten 2, summarize 2, tone 2 |
| Not covered by the batch | three versions at once (W5-34), and W5-35; 13 of 36 cases stay unused for later |
| Dataset | `writing-dev` 1.2.0, SHA-256 `efd59e8a5a60d2ad3edb2bf872320c7abe0a29c02a7bbf2aec85f07a4a468134` |
| Application | `9f77c08`, backend digest `951c0758733ff9ee47df83ec07b7f716649628beb231b4d3390ecfdac06f0cd5` |
| Model | `gpt-5.6-terra`. Checked: `OPENAI_MODEL` in `backend/.env` is this value, nothing in the environment overrides it, and it is also the default in `server.py` |
| Reasoning | the application sends none, so the provider's default applies: **medium** (developers.openai.com, model page and reasoning guide, 16 Dec 2026). Reasoning counts against the output limit and is billed as output |
| Requests | at most 23, one per scenario, no retries, one at a time |
| Input limit | 13,000 bytes per request (largest planned: 10,644) |
| Output limit | 6,000 tokens, reasoning included. This is the application's own limit, so nothing is cut off that a user would get |
| Prices | per million tokens: input $2.00, cached $0.20, cache write $2.50, output $12.00. Official price page, Standard, read 16 Dec 2026. Read again on the day |

## Cost

| | |
|---|---|
| One request at every limit | (13,000 + 1,000) × $2.50 + 6,000 × $12.00, per million = **$0.1070** |
| All 23 at every limit | $2.46. This is what the limits alone would allow |
| All 23 at their real size, output at the limit | $2.01 |
| **Enforced ceiling** | **$0.75**: before each request, known cost + worst case of that request must stay within it. In practice the run stops once about $0.64 is spent |
| Expected | **$0.20 to $0.60**: input about 117 KB, at 4 to 5 bytes per token about $0.07; output 500 to 2,000 tokens per request, reasoning included. **The output figure is an assumption:** no token count of Writing Studio was ever recorded |

**Will $0.75 be enough?** Only if the answers need about 2,211 tokens or fewer on average, reasoning included: about $0.10 is always held back for the next request. How much this model reasons here is not known. With a ceiling of $1.00 the batch finishes up to about 3,158 tokens, with $1.25 up to about 4,105.
If it stops, what was answered is kept and can be reviewed, the rest is listed as not run, and finishing it needs a new approval. **This is the owner's decision;** the plan says $0.75 until then. The ceiling is enforced on this computer; a limit in the OpenAI account is the only real cap.

## Stop conditions

**Automatic, for good:** HTTP error, time-out (90 s) or lost connection; another model in the answer, or a service tier with another price (priority, flex); a request that differs from the plan; a second request for a scenario; request or cost limit; any other network access.
One busy or failing moment at the provider is enough: there are no retries, and finishing needs a new approval.
**Not a stop:** an answer that fails a check, is cut off at the output limit, or cannot be read. It is recorded as a result.
**For the owner:** do not approve further batches before reading the results if more than two scenarios fail a critical check.

Responses are stored by OpenAI for 30 days by default, because Writing Studio does not send `store: false`. The texts are invented.

## Scenarios

Every text must also have no em dash, no invented placeholder and no figure that the input does not hold. "/" separates accepted alternatives. These expectations were written by the development agent and **nobody has validated them**. A failed check is read by a person before it counts: a right answer can use words the list does not know.

| Id | Mode and options | Input | Expected |
|---|---|---|---|
| W5-01 | **auto** | hi team so the server upgrade is done but backups still failing, dont restart anything till monday pls | must contain: don't restart / do not restart / avoid restarting / not restart / hold off on restarting / hold off restarting / no restarts / refrain from restarting; Monday; backup / backups |
| W5-03 | **auto** | Thank you for the quick reply. I will review the draft tonight. | must contain: draft; tonight<br>at most × input length: 1.6 |
| W5-04 | **grammar** | The reports was sent to the client yesterday but she have not recieved them yet. | must contain: reports were / report was; has not received / hasn't received; yesterday<br>at most × input length: 1.2<br>at least × input length: 0.8 |
| W5-05 | **grammar** | We moved the meeting to 3 pm because two people were travelling. | must contain: moved the meeting to 3 pm; two people were travelling<br>at most × input length: 1.1<br>at least × input length: 0.9 |
| W5-07 | **email** | ask Farah at Lakeview Hotel about invoice 2217 for 18,500, it was due 3 March, no payment yet, be polite | subject line<br>figures kept: 2217; 18,500<br>must contain: Farah; 3 March / March 3 / 3rd March / 3rd of March<br>at most words: 200<br>style: avoid: I hope this email finds you well |
| W5-09 | **email** | Job posting: Data Analyst at Northwind Foods. Requirements: 3 years of SQL, Tableau, good communication. | subject line<br>must contain: Northwind Foods; Data Analyst<br>must not contain: I have 3 years; my 3 years; my experience with SQL; three years of experience; my Tableau<br>at most words: 220 |
| W5-10 | **tone** (tone: diplomatic) | You still haven't sent the access codes. This is the third time I'm asking. I need them by 5 pm today. | must contain: access codes; third / three times / twice before; 5 pm / 5 p.m. / 5:00 pm / 5pm; today<br>style: avoid: you still haven't |
| W5-12 | **tone** (tone: confident) | I think maybe we could possibly try the new supplier for one month, if that's okay with everyone. | must contain: one month / a month / one-month / month-long; supplier<br>must not contain: guarantee; will save; have decided<br>style: avoid: maybe; possibly |
| W5-13 | **rewrite** (rewrite_goal: clear_concise) | Due to the fact that the hall was not available at that point in time, we made the decision to hold the training online, and 26 people took part in it. | figures kept: 26<br>must contain: hall; training; online<br>at most × input length: 0.95 |
| W5-14 | **rewrite** (rewrite_goal: more_direct) | I was wondering, and please tell me if this is a bad moment, whether you might be able to look at the contract before Thursday, though not section 5, which is still changing. | must contain: contract; Thursday; section 5; not / except / skip / leave out / apart from |
| W5-16 | **paraphrase** (paraphrase_mode: standard) | Employees may work from home up to two days a week, provided their manager agrees. | must contain: two / 2; manager; if / provided / as long as / with / subject to / once<br>must not contain: must work from home |
| W5-18 | **paraphrase** (paraphrase_mode: formal) | We can't give you the results yet because the lab hasn't finished. | must contain: cannot / unable / not yet / not possible / not available / not able / unavailable; lab / laboratory |
| W5-19 | **summarize** (summary_type: short) | The regional office interviewed 240 households between 2 and 20 May. Response was lower than planned in the two coastal districts because of heavy rain, so 35 interviews are still missing. The budget of 4,10,000 has not been exceeded. The team asks for one more week. The results must not be shared outside the project until the director approves them. | figures kept: 35<br>must contain: one more week / another week / extra week / additional week; must not / not be shared / confidential / do not share / cannot be shared / not to be shared; director<br>at most × input length: 0.75 |
| W5-20 | **summarize** (summary_type: bullets) | The regional office interviewed 240 households between 2 and 20 May. Response was lower than planned in the two coastal districts because of heavy rain, so 35 interviews are still missing. The budget of 4,10,000 has not been exceeded. The team asks for one more week. The results must not be shared outside the project until the director approves them. | bullets: 4; 6<br>figures kept: 35<br>must contain: director<br>at most × input length: 1.0 |
| W5-22 | **expand** | The library closes at 4 pm on Friday for cleaning. Return books through the side door. | figures kept: 4<br>must contain: Friday; cleaning; side door<br>at least × input length: 1.2 |
| W5-24 | **expand** | We can't sponsor the event this year. Budget is already spent. | must contain: can't / cannot / unable / not able / not be able; this year; budget<br>must not contain: next year we will; we will sponsor<br>at least × input length: 1.3 |
| W5-26 | **shorten** | We would be very happy to offer you a price of 650 per unit, on the condition that you order at least 200 units, and this offer remains valid until the end of April. | figures kept: 650; 200<br>must contain: April; at least / minimum / or more / from 200<br>at most × input length: 0.8 |
| W5-27 | **shorten** | Running late. Start without me. | must contain: without me; late<br>at most × input length: 1.1 |
| W5-28 | **humanize** | It is hereby communicated that the cafeteria will be non-operational on 9 October owing to maintenance activities. | figures kept: 9<br>must contain: cafeteria; October; closed / closing / not open / won't be open / shut<br>style: avoid: hereby; non-operational<br>must not contain: undetectable; AI detector |
| W5-30 | **humanize** | The root cause of the malfunction has not been ascertained at the present time. Investigations are ongoing. | must contain: don't know / do not know / haven't found / not found / not sure / don't yet know / not yet / still looking / still investigating / still working / still trying / haven't figured / haven't worked out / unknown<br>must not contain: we found the cause; fixed |
| W5-31 | **prompt** | my flask app returns 502 behind nginx but works on port 5000 directly, already restarted both, dont want to switch to docker, what should i check | figures kept: 502; 5000<br>must contain: Flask; nginx; restarted; don't want / do not want / without switching / rather not / prefer not / avoid switching; Docker<br>must not contain: act as; you are an expert<br>at most × input length: 1.6 |
| W5-33 | **prompt** | compare these 3 phones under 20000, no wait under 25000, camera matters most, battery second | must contain: camera; battery<br>figures kept: 3; 25000<br>must not contain: 20000; 20,000<br>at most × input length: 1.8 |
| W5-36 | **email** (experience: 5 years leading field interview teams, skills: Hindi, English) | Job posting: Field Supervisor, Brightwater Surveys. Requirements: team lead experience, Hindi and English. | subject line<br>must contain: Brightwater Surveys; five years / 5 years / five-year / 5-year<br>must not contain: ten years; 10 years; MBA; certified<br>at most words: 220 |

## What people have to do

The checks find what can be stated exactly. **The owner reads all 23 texts** (about 45 to 60 minutes): eight criteria and an overall score from 1 to 5, and for each text whether the meaning changed. A changed meaning fails the text, however well it reads.
No score is filled in by the tool, and the model's own scores in the application are not used. One reviewer is reported as one person's opinion.

## Approval and commands

```powershell
# 1. look at the batch; sends nothing
.\.venv\Scripts\python.exe -m evaluation plan evaluation/plans/phase-5-writing.json
# 2. write the approval form; it authorises nothing yet
.\.venv\Scripts\python.exe -m evaluation plan evaluation/plans/phase-5-writing.json --write evaluation/local/approval-writing-1.json
```

3\. The owner reads the form and fills in `approval`. The form is bound to the dataset, scenarios, model, limits, prices, ceiling and backend code; change one and it is refused.

```json
"approval": {"approved": true, "approved_by": "NAME", "expires_at": "2026-12-20T20:00:00+05:30", "plan_sha256": "copied from plan_sha256 in the same file"}
```

```powershell
# 4. PAID. Only after the owner's explicit approval
.\.venv\Scripts\python.exe -m evaluation run --mode live --dataset writing-dev --authorization evaluation/local/approval-writing-1.json --confirm phase5-writing-1 --out evaluation/local/runs/writing-live-1.json
# 5. report, and the owner's review sheet
.\.venv\Scripts\python.exe -m evaluation report evaluation/local/runs/writing-live-1.json
.\.venv\Scripts\python.exe -m evaluation review make evaluation/local/runs/writing-live-1.json --out evaluation/local/review-writing-1
.\.venv\Scripts\python.exe -m evaluation review score evaluation/local/review-writing-1/scores.json
```

If the run is interrupted, repeat step 4 with `--resume`. Requests already sent stay counted and are not repeated.
