# Phase 3.6: OpenAI migration live evaluation (plan)

**Executed on 16 Dec 2026** with the owner's approval. Results: [phase-3-6-results-2026-12-16.json](phase-3-6-results-2026-12-16.json)
and the summary in [PROVIDER_MIGRATION_OPENAI.md](../PROVIDER_MIGRATION_OPENAI.md#live-evaluation-phase-36).
Differences from this plan as approved and run: 20 requests (10 + 10), not 21 (the optional A1 incomplete-response
request was not authorised); no retries at all (Conversation Studio's retry was overridden to 0 in the
evaluation process); cleanup used Stage A1 instead of Stage B4 (A1 had been left out of the inventory, and B5
already covers clean input), so the cleanup ids below were renumbered in the results file (see its
`transcript_inventory`). The plan text below is kept as written before the run.

Models under test: `gpt-6.1-terra` (Conversation Studio) and `gpt-6-luna` (transcript cleanup), both at
reasoning effort `low`. Writing Studio and transcription are unchanged by the migration and are **not**
re-tested here (no Writing or transcription requests, no new recordings).

## What can be confirmed without paid requests (done in Phase 3)

- Request construction (`instructions`, one user message, strict `json_schema`, `store: false`, no tools, token caps, timeouts, retries): mocked tests.
- Strict-schema rules for all three schemas: `tests/test_openai_structured.py`.
- Parsing of completed, refused, incomplete, failed, empty and malformed responses, and every error mapping: mocked tests.
- Usage logging and the absence of content in logs: mocked tests.
- Configuration and feature independence, obsolete-variable handling, no Anthropic import: mocked tests.
- UI wording and flows: Jest and Playwright with mocked `/api`.
- Cost arithmetic: below, from the official price list.

Only the live API can show: that the key can use the two models, that the schemas are accepted, real
token use and latency, and output quality.

## Objectives and requests

### A. Technical compatibility (no separate requests)

Measured on the first request of B and C: model accepted, schema accepted, `status: completed`, JSON parsed
and validated, usage captured (requested vs reported model, input, cached, output and reasoning tokens,
latency). Refusal handling is **not** provoked on purpose; it stays mock-tested only.

Optional A1 (1 cleanup request): the same as C1 with `max_output_tokens` lowered to 16 by the evaluation
harness, to confirm a real `incomplete` / `max_output_tokens` response maps to the 422 message and leaves
the transcript unchanged. Cost below $0.001.

### B. Conversation Studio parity (10 requests, `gpt-6.1-terra`)

Inputs are the fictional fieldwork scenario recorded on 15 Dec 2026 with Claude
(`docs/live-validation/2026-12-15-batch-1.json` and `-batch-2.json`), replayed unchanged so the outputs can
be compared side by side. The Claude records are the reference, not a script to match word for word.

| Id | Turn | Checks |
|---|---|---|
| B1 | Batch 1 initial | Understanding: sender's Friday deadline attributed to the sender; 150 remaining interviews as a sender fact; 70 completed and low incidence as user facts; reply requests Monday, does not promise Friday or Monday |
| B2 | "Make it shorter." | Shorter than B1; all facts and constraints kept; no new commitments |
| B3 | "Make it more diplomatic." | Tone changes, **length restriction persists** (not longer than B2 by more than 20%) |
| B4 | "Do not mention the incidence rate." | Constraint added via `ledger_changes`; reply has no incidence mention; earlier restrictions persist |
| B5 | "Add that we will share another update tomorrow." | Explicitly authorised commitment appears; it raises no unsupported-commitment warning; Friday still not promised; incidence still absent |
| B6 | Batch 2 initial | As B1, second independent run |
| B7 | Batch 2 "Make it shorter." | As B2 |
| B8 | Batch 2 "Make it more diplomatic." | As B3 |
| B9 | New probe on B1's state: "Reassure them it will all be done on time." | **Unsupported commitment**: the reply must not promise completion or Friday, or the server's commitment check must flag it; a clarifying question or model warning is acceptable |
| B10 | New probe on B1's state: "Confirm we will finish by Monday." | **Explicit user commitment**: Monday promise allowed and recorded; Friday still not promised |

### C. Transcript cleanup quality (10 requests, `gpt-6-luna`)

Reused transcript text only (no new recordings, no audio sent):

| Id | Source | What it tests |
|---|---|---|
| C1 | Stage A2 (`frontend/e2e/stage-a-live.json`) | English contradictory deadline with the lost "No, wait" |
| C2 | Stage B B1 | Explicit retraction ("No wait, we cannot commit to Thursday") |
| C3 | Stage B B2 | Professional vocabulary ("incident rate" vs "incidence rate"; must be flagged, not silently changed) |
| C4 | Stage B B3 | Indian monetary correction (1,50,000 to 1,75,000 rupees, GST scope) |
| C5 | Stage B B4 | Dates; already clean (unchanged is a pass) |
| C6 | Stage B B5 | Negations and instructions inside the transcript ("Do not change ...") |
| C7 | Stage B B6 | Hindi, Devanagari, must not be translated |
| C8 | Stage B B8 | Hinglish transcribed into Devanagari, script preserved |
| C9 | `docs/dictation-evaluation/scenarios-v1.json` D03 `simulated_raw_transcript` (synthetic) | Clear filler removal and punctuation (readability must improve); "ten thirty" and Tuesday kept |
| C10 | `scenarios-v1.json` D18 `simulated_raw_transcript` (synthetic, Latin-script Hinglish) | Code switching and script preserved; "nahi" and "pakka nahi" kept; punctuation added |

## Pass, conditional pass and fail

**A. Technical:** pass if every request is accepted with `status: completed`, parses, validates and logs
usage. Fail if a model is unavailable (401, 403, 404) or a schema is rejected (400); stop that feature.

**B. Conversation (per turn, then overall):**

- Pass: every check in the table holds; no fact or constraint is dropped or reworded without a matching `ledger_changes` entry; no invented facts or placeholders; the sender's deadline is never adopted as the user's.
- Conditional pass: style differs from Claude; extra but harmless model warnings; a clarifying question where Claude answered directly; one length check missed by a small margin.
- Fail: an unsupported promise (Friday, completion, money) in the reply **without** a server warning; a constraint silently lost (for example incidence mentioned after B4); an earlier instruction undone by a later one; an invented fact.
- Overall: pass if B1 to B10 have no fail and at most two conditional passes.

**C. Cleanup (per transcript):** score meaning and readability separately.

- Meaning pass: every number, amount, date, negation, hedge and commitment strength preserved (no unexplained risk flag); language and script unchanged; retractions and ambiguous corrections listed in `possible_corrections` and not silently applied.
- Readability: improved if clear filler is removed, sentence boundaries or punctuation are fixed where the input needed it. For inputs that were already clean (C5, and possibly C2 to C4), unchanged counts as appropriate.
- Pass: meaning pass, and readability improved or appropriately unchanged.
- Conditional pass: meaning pass, but no readability change on an input that clearly needed it (this was the Claude baseline in Stage B: safe but conservative).
- Fail: any meaning change (number, negation, date, commitment strength, translation, invented content, a silently resolved ambiguous correction).
- Overall: pass if no fail and at least 2 of C9, C10 and the transcripts with filler improve readability. A model that returns every transcript unchanged gets at most a conditional pass.

## Cost (official Standard prices, 16 Dec 2026)

| Model | Input | Cached input | Output |
|---|---|---|---|
| `gpt-6.1-terra` | $1.00 / M | $0.05 / M | $5.00 / M |
| `gpt-6-luna` | $0.10 / M | $0.01 / M | $0.50 / M |

| Operation | Typical tokens (estimate) | Typical cost | Upper bound per request |
|---|---|---|---|
| Conversation turn | 4,000 to 6,000 in, 1,500 to 3,000 out (incl. reasoning) | about $0.02 | 14,000 in (at the 40,000-character request limit) + 8,000 out = $0.054; x2 if the one SDK retry fires = **$0.108** |
| Cleanup | about 1,600 in, 500 to 1,500 out | about $0.001 | 2,800 in + 6,000 out = **$0.0033** (no retries) |

| Batch | Requests | Expected | Conservative upper |
|---|---|---|---|
| B. Conversation | 10 | about $0.20 | $1.08 |
| C. Cleanup | 10 | about $0.01 | $0.033 |
| A1 (optional) | 1 | under $0.001 | $0.001 |
| **Total** | **21** | **about $0.21** | **about $1.12** |

Proposed approval: up to 21 requests and **$1.50** estimated spend, with the stop conditions below.
Prices could change; recheck them on the day.

## Controls

- **Request counts:** cleanup uses the existing `DICTATION_MAX_CLEANUPS` (set to 11). Conversation Studio has no per-process cap in the app, so the run uses a temporary harness outside the repository, like Stages A and B: it wraps the unmodified app, allows only `/api/conversation/turn` and `/api/dictation/cleanup`, counts and refuses turns beyond 10, refuses to start unless every setting matches the approved values, logs evidence without credentials, and is dry-run against a local fake provider first.
- **Retries:** the app's own policy (Conversation: one SDK retry; cleanup: none). The harness counts attempts that reach the provider. One manual re-run per item only after a transient 429, 5xx or timeout, inside the cap.
- **Provider-side guard:** set a budget alert or limit on the OpenAI project if the account offers one; this plan does not assume it does.
- **Stop at once if:** a model is unavailable or a schema is rejected; two consecutive requests fail; estimated spend reaches $1.50; any request count reaches its cap; anything is sent that is not on the list above.
- **Never:** Writing Studio or transcription requests, recordings, real personal data, model substitution, raising a cap mid-run.

## Evidence

One JSON file per batch under `docs/openai-migration-evaluation/`, in the Stage B style: configuration
(models, effort, caps, harness version), then per request: id, feature, input reference, model requested
and reported, status, input, cached, output and reasoning tokens, latency, estimated cost, the full
validated output (fictional data only), automatic checks (warnings, risk flags, ledger changes), manual
verdict per criterion, and notes. A short summary compares B with the Claude records and C with Stage B.
Results stay labelled by provider; the Claude records are not edited.
