# Evaluation framework

Judges WriteWise's answers and checks with repeatable cases. Development tooling; the application never imports it. **Everything is free except `run --mode live`,** which
does nothing without a file written by the owner.

```powershell
# test the framework, check the datasets, run everything that is free (about a minute, no key needed)
.\.venv\Scripts\python.exe -m evaluation selftest
.\.venv\Scripts\python.exe -m evaluation validate
.\.venv\Scripts\python.exe -m evaluation free

# one dataset, one feature, one scenario; results go to evaluation/local/runs as .json and .md
.\.venv\Scripts\python.exe -m evaluation list --dataset writing-dev
.\.venv\Scripts\python.exe -m evaluation run --mode mock --dataset conversation-dev --scenario C5-041
.\.venv\Scripts\python.exe -m evaluation run --mode mock --dataset conversation-dev --feature conversation --out evaluation/local/a.json

# recorded answers of earlier phases through today's code
.\.venv\Scripts\python.exe -m evaluation run --mode replay
.\.venv\Scripts\python.exe -m evaluation run --mode replay --evidence phase-4e

# compare two result files of the same dataset; show one again
.\.venv\Scripts\python.exe -m evaluation compare evaluation/local/a.json evaluation/local/b.json
.\.venv\Scripts\python.exe -m evaluation report evaluation/local/a.json

# the recorded answers of an approved live run, once more and free
.\.venv\Scripts\python.exe -m evaluation run --mode replay --dataset writing-dev --recording "$HOME\.writewise-evaluation\RUN.recording.jsonl"

# a blind review sheet from a live result, also from a batch that stopped early
.\.venv\Scripts\python.exe -m evaluation review make evaluation/local/runs/RESULT.json --out evaluation/local/review-RESULT

# see what a proposed paid batch would send and cost, without sending it
.\.venv\Scripts\python.exe -m evaluation plan evaluation/plans/phase-5-writing-1a.json

# which live runs have been used on this computer, from any checkout
.\.venv\Scripts\python.exe -m evaluation ledger
```

A missing or misspelled mode ends with an error. No command asks a question.

| File | Job |
|---|---|
| `network.py` | keeps a free process off the network |
| `provider.py` | the one door between the application and a provider: scripted, recorded or live answers |
| `application.py` | runs the unmodified backend in this process, finds provider code nobody registered |
| `authorization.py`, `accounting.py` | the owner's permission, request and cost limits, the durable ledger |
| `datasets.py`, `datasets/` | versioned cases and their validation |
| `runner.py`, `checks.py`, `metrics.py` | run cases, compare properties, count |
| `history.py` | evidence of earlier phases and its replay |
| `report.py`, `review.py`, `performance.py` | reports and comparisons, blind human review, timing of the checks |
| `plans/`, `examples/` | proposed live batches and file forms. None of them authorises anything |
| `local/` | results, approvals, private datasets, review keys. Ignored by Git |
| `.writewise-evaluation` in the user's folder | ledgers and recordings of live runs, shared by all checkouts. Created by the owner with `ledger --init` |

Read next: [framework and safety](../docs/EVALUATION_FRAMEWORK.md), [datasets](../docs/EVALUATION_DATASETS.md), [protocol](../docs/EVALUATION_PROTOCOL.md), [results](../docs/PHASE_5_EVALUATION_REPORT.md), [first live batches](../docs/phase-5-evaluation/live-batch-1a-1b.md), [review package for the owner](../docs/phase-5-evaluation/owner-review.md).
