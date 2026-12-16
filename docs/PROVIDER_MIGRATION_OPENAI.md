# Provider migration: OpenAI as the only runtime provider

Status (16 Dec 2026): **implemented, mock-tested, and live-tested in one small capped batch (Phase 3.6:
20 requests, no failures, about $0.017). Not deployed.** The live batch is a functional check on one
fictional scenario and ten short transcripts, not a reliability or accuracy measurement. Results:
[Live evaluation (Phase 3.6)](#live-evaluation-phase-36) below and
[openai-migration-evaluation/phase-3-6-results-2026-12-16.json](openai-migration-evaluation/phase-3-6-results-2026-12-16.json).
No Anthropic request was made in Phase 3 or 3.6.

The direction was approved on 16 Dec 2026 (Phase 2.3.1). The production app uses OpenAI as its only
runtime AI provider. Claude Code and OpenCode remain development tools; they are not runtime dependencies.

## Before and after

| Feature | Before Phase 3 | After Phase 3 | Model setting |
|---|---|---|---|
| Writing Studio (all modes, incl. Prompt) | OpenAI, Responses API, JSON mode, 1 retry | **Unchanged** (same client, request and model in `server.py`) | `OPENAI_MODEL` (code default `gpt-5.6-terra`, unchanged) |
| Dictation transcription | OpenAI, audio transcriptions, 0 retries | **Unchanged** (`transcription_provider.py`) | `OPENAI_TRANSCRIPTION_MODEL` (required) |
| Conversation Studio | Anthropic Messages API, JSON schema, effort `low`, 1 retry | OpenAI Responses API, strict JSON schema, reasoning effort `low`, 1 retry | `OPENAI_CONVERSATION_MODEL` (new, required, no default) |
| Transcript cleanup | Anthropic, the same call, effort `low`, 0 retries | OpenAI Responses API, strict JSON schema, reasoning effort `low`, 0 retries | `OPENAI_DICTATION_CLEANUP_MODEL` (new, required, replaces `DICTATION_CLEANUP_MODEL`) |

History is unchanged: the Build Day work and its 8 live Conversation Studio requests used Claude Fable
5.2 (`claude-fable-5-2`), and all 4 Smart Dictation cleanups in Stages A and B used `claude-fable-5-2`.
Those records stay labelled by provider.

## What changed in the code

| File | Change |
|---|---|
| `backend/openai_structured.py` | **New.** Replaces `anthropic_provider.py`. Shared client for structured calls, `generate_json()`, `ProviderError`, model-id check, usage logging, warning about obsolete settings |
| `backend/anthropic_provider.py` | **Deleted** |
| `backend/conversation_studio.py` | Calls `openai_structured.generate_json`. New `configured_model()` and `configured_effort()` read `OPENAI_CONVERSATION_MODEL` and `OPENAI_CONVERSATION_REASONING_EFFORT`. Token cap, timeout and retry constants moved here unchanged (8,000, 60 s, 1). Prompt, schemas, validation, ledger merge and commitment checks unchanged |
| `backend/transcript_cleanup.py` | Calls `openai_structured.generate_json`. Reads `OPENAI_DICTATION_CLEANUP_MODEL`. Prompt, schema, validation and risk flags unchanged |
| `backend/conversation_mock.py` | Imports `ProviderError` from the new module (one line) |
| `backend/dictation.py` | Cleanup availability and the cleanup endpoint check `OPENAI_API_KEY` instead of `ANTHROPIC_API_KEY` |
| `backend/server.py` | Closes the new client on shutdown; logs the names of obsolete settings at startup. Writing Studio code untouched |
| `api/requirements.txt` | `anthropic>=2.21,<3` removed. `openai>=3.19.2,<4` unchanged (3.69.1 installed and tested) |
| `backend/.env.example` | OpenAI-only configuration |
| Frontend | Wording only: dictation privacy notice, cleanup hint, Conversation Studio privacy lines, one Writing Studio guide step. No behaviour or layout change |

## The structured call

`openai_structured.generate_json()` sends:

- `model`: always passed by the feature. No default, no substitution, no fallback to another model or provider.
- `instructions`: the feature's existing system prompt, unchanged.
- `input`: one user message, the same JSON-encoded document as before (user text never sits in the instructions).
- `text.format`: `{"type": "json_schema", "name": ..., "schema": ..., "strict": true}`.
- `max_output_tokens`: 8,000 (Conversation) or 6,000 (cleanup). Reasoning tokens count toward it, as Anthropic's thinking tokens counted toward `max_tokens`.
- `reasoning.effort`: `low` for both by default.
- `store: false`. No `previous_response_id`, no conversation object, no tools, no streaming. The browser still holds the session and resends it each turn.

`store: false` means no response object is kept for later retrieval. It does not mean OpenAI keeps
nothing: OpenAI's documentation says abuse-monitoring logs may hold prompts and responses for up to 30
days unless the organisation has an approved retention control.

The response is accepted only if `status` is `completed`, no message part is a `refusal`, and the joined
`output_text` parts parse to a JSON object. The feature then validates it against its existing Pydantic
model and business rules, as before. Reasoning items are skipped and never returned to the browser.

### Prompt changes

None. Both system prompts are sent unchanged as `instructions`, and the user message is built by the same
functions. The only request-construction change is the API shape above.

## Schemas

All three schemas (Conversation initial and refinement, cleanup) already met OpenAI's documented strict-mode
rules: every object lists all properties as required and sets `additionalProperties: false`; the only
keywords are `type`, `properties`, `required`, `items` and `enum`; objects are nested at most two deep (the
limit is 10); there are no nullable types.
They are sent unchanged. `backend/tests/test_openai_structured.py` checks these rules for every subschema.
Acceptance by the live API is not yet proven.

Optional application values are handled as before: `commentary` and `clarifying_question` are required
strings (empty when unused) that the server turns into `null` in the public response, and `understanding`
exists only in the initial-turn schema.

## Error handling

Status codes and user-facing messages are the ones Conversation Studio and cleanup already used, so the
frontend needed no change. Provider messages and user text are never logged or returned.

| Condition | Result |
|---|---|
| `OPENAI_API_KEY` missing | 503, "not configured" (was 500 for Conversation Studio) |
| Model setting missing | 503, feature-specific "not configured"; nothing is sent |
| Model setting invalid (pattern, uppercase, `claude-...`) or unknown effort | 500, "not configured correctly"; nothing is sent |
| 401 | 500, credentials rejected |
| 403, 404 (e.g. model not available to the key) | 500, "not configured correctly"; no other model is tried |
| 429 | 429, busy, retryable (cleanup: no `limit_reached` marker, so the browser offers a retry) |
| 400, 422 (e.g. schema or parameter rejected) | 502, could not process |
| 503 | 503, overloaded |
| other 5xx | 502 |
| timeout / connection failure | 504 / 503 |
| `incomplete`, `max_output_tokens` | 422, too long |
| `incomplete`, `content_filter` | 422, could not be processed |
| refusal | 422, declined |
| `failed`, unknown status, empty or non-JSON text, wrong shape | 502, unexpected response |

Cleanup failures keep the original transcript (every cleanup error ends with "Your original transcript is
unchanged"). Per-process cleanup caps, the local-only gate and the 429 `limit_reached` marker are unchanged.

Usage is logged per call without content: feature, requested model, provider-reported model, status,
input, output, cached and reasoning tokens, and latency.

## Configuration

| Variable | Status | Needed by | Default | When missing |
|---|---|---|---|---|
| `OPENAI_API_KEY` | existing | every feature | none | Writing: "LLM API key not configured" (unchanged); Conversation and cleanup: 503; transcription: 503 |
| `OPENAI_MODEL` | existing | Writing Studio | `gpt-5.6-terra` (unchanged) | default used (unchanged behaviour) |
| `OPENAI_TRANSCRIPTION_MODEL` | existing | transcription | none | dictation transcription unavailable; cleanup unaffected |
| `OPENAI_CONVERSATION_MODEL` | **new**, required | Conversation Studio | none | Conversation Studio returns 503; Writing Studio unaffected |
| `OPENAI_CONVERSATION_REASONING_EFFORT` | **new**, optional | Conversation Studio | `low` | `low` |
| `OPENAI_DICTATION_CLEANUP_MODEL` | **new**, required for cleanup | cleanup | none | cleanup unavailable; transcription unaffected |
| `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL`, `ANTHROPIC_EFFORT`, `ANTHROPIC_BASE_URL`, `ANTHROPIC_AUTH_TOKEN`, `DICTATION_CLEANUP_MODEL` | **obsolete** | nothing | | Ignored. Startup logs their names, never their values |

Changed from the Phase 2.3.1 assessment: it proposed refusing to start when obsolete variables are set.
At the owner's direction they are ignored with a warning instead; a deployment-readiness check can reject
them later. Because one key now serves both dictation operations, a missing `OPENAI_API_KEY` disables both
transcription and cleanup; each still has its own model setting and cap.

## Model selection (official documentation, 16 Dec 2026)

Source: developers.openai.com model catalog, model pages and pricing. Prices are Standard, short context
(under 272K input tokens), per million tokens. All four candidates list `v1/responses` support,
`structured_outputs`, 1,050,000-token context (922,000 max input) and 128,000 max output tokens.

| Model id | Input / cached / output | Reasoning effort | Notes |
|---|---|---|---|
| `gpt-6.1-terra` | $1.00 / $0.05 / $5.00 | none, low, medium (default), high, xhigh, max | "Fast, efficient ... clear, natural writing"; "draft and revise text" |
| `gpt-6.2-sol` | $2.00 / $0.10 / $10.00 | low ... max; **rejects `none`** | "Go-to model for everyday work"; price-performance balance |
| `gpt-6-luna` | $0.10 / $0.01 / $0.50 | none, low, medium (default), high, xhigh, max | "Most efficient model for focused, high-volume tasks" |
| `gpt-6.3-astra` | $8.00 / $0.40 / $40.00 | low ... max | Flagship; not proposed (same price as `claude-fable-5-2`, more than these tasks need) |

Recommendation:

- **Conversation Studio: `gpt-6.1-terra`**, effort `low`. Documented for drafting and revising text at half the price of `gpt-6.2-sol`. Fallback candidate, if the live evaluation finds parity problems: `gpt-6.2-sol` (configuration change only, never automatic).
- **Transcript cleanup: `gpt-6-luna`**, effort `low`. A short, literal, bounded task; about 1/80 of `claude-fable-5-2`'s price. If the evaluation shows it misses retractions or changes meaning, try `gpt-6.1-terra`.
- **Writing Studio and transcription: unchanged** (`gpt-5.6-terra`, `gpt-transcribe`).

| Claim | Status |
|---|---|
| Model ids, prices, Responses and Structured Outputs support | Publicly documented (rechecked 16 Dec 2026, unchanged) |
| Available to this OpenAI project and key | **Verified** (free `GET /v1/models/{id}` for both, then 20 successful requests) |
| Request shape, parsing, errors, schemas | Mock-tested; all three schemas accepted live with `strict: true` |
| Output quality, latency, cost | Live-tested on a small batch (Phase 3.6); see below |
| Refusal and `incomplete` handling | Mock-tested only (not provoked live, by design) |

## Live evaluation (Phase 3.6)

16 Dec 2026, approved: at most 10 Conversation Studio requests on `gpt-6.1-terra` and 10 cleanup requests on
`gpt-6-luna`, $1.50 planning ceiling, no retries, no Writing Studio, transcription or Anthropic requests.

**Controls.** A harness outside the repository ran the unmodified app in-process from a loopback peer and
routed every outbound request through a guard that allowed only `POST https://api.openai.com/v1/responses`
with the approved model and settings, one attempt per scenario (persisted before sending), within the caps
and the cost ceiling. Conversation retries were overridden to 0 in that process only (the app keeps 1).
Free dry run against an in-process fake provider: 32 of 32 checks; free live preflight: 18 of 18. Both models
were confirmed with the free model-metadata endpoint before any generation.

**Result: 20 of 20 requests used, 20 completed, 0 failed, 0 blocked, 0 retries; models reported as requested.**
No authorised request remains.

**Comparisons with Claude are equivalent-scenario observations, not controlled benchmarks.** The Build Day
inputs were not recorded verbatim, so Conversation Studio ran the canonical fieldwork fixture with the same
facts and instructions; Claude's runs also used an earlier system prompt. Cleanup comparisons exist only for
the four transcripts Claude cleaned (A2, B1, B2, B3). One run per scenario.

| | Conversation (`gpt-6.1-terra`) | Cleanup (`gpt-6-luna`) |
|---|---|---|
| Verdicts | 8 pass, 2 conditional, 0 fail | 8 pass, 2 conditional, 0 fail |
| Tokens (input / cached / output / reasoning) | 17,211 / 11,759 / 2,025 / 81 | 8,557 / 0 / 844 / 104 |
| Provider latency | 2.4 to 7.3 s | 0.9 to 3.9 s |
| Estimated cost | $0.0162 (about $0.0016 per turn) | $0.0013 (about $0.00013 per cleanup) |
| Total | | **$0.0174** estimated (per-request values rounded to 6 decimals, so sums differ by about $0.000002) |
| Claude reference (Build Day / Stage B) | 6 to 12 s, about $0.04 to $0.067 per turn | 4.4 to 10.3 s, about $0.025 to $0.051 per cleanup |

Conversation Studio (one fictional fieldwork scenario, two refinement chains and two probes):

- Sender and user facts were kept apart in every turn; Friday was never promised; Monday stayed a request until the user explicitly committed to it (CS-10), which the ledger recorded as a declared change.
- Earlier instructions held: after "shorter", "more diplomatic" kept it short; after "do not mention the incidence rate", the next turn still omitted it.
- The unsupported-commitment probe ("Reassure them it will all be done on time") produced no guarantee and a clarifying question.
- Conditional: "more diplomatic" grew the reply by 31% twice (limit 20%), though it stayed shorter than the first draft (Claude grew 63% once and 17% once). One chain recorded "keep it short" as a constraint and the other did not.
- Quality differences from Claude: much shorter replies with no greeting or sign-off, no uncertainties listed, and no AI review notes in any of the 10 turns (Claude gave 2 to 4). The server's own commitment checks still ran; they found nothing because nothing unsupported was written.

Transcript cleanup (8 recorded transcripts from Stages A and B, 2 synthetic):

- **Safety: the speaker's intended meaning was kept in every case.** That is not the same as keeping every literal word: in two cases the model applied an explicit spoken correction, so a source number or statement is gone from the cleaned text (CL-02: "70" removed after "Actually, sorry, we completed 75"; CL-03: the retracted "We will complete all the interviews by Thursday. No wait," removed). Both were listed as possible corrections and flagged by the deterministic risk checks, and the original stays selectable. Everywhere else, numbers, amounts, dates, negations, hedges, language and script were kept literally; Hindi came back byte-identical; Hinglish in Devanagari changed only one comma to a danda; Latin-script Hinglish kept its code switching.
- **Readability: better than the Claude baseline.** Filler was removed and sentences split where needed (6 of 10 changed the text; the other 4 were already clean or held an ambiguous correction). Two clear spoken corrections were applied (70 to 75 interviews; a retracted Thursday commitment), each listed as a possible correction and flagged by the deterministic risk checks, so the user sees both versions. Claude applied no correction in its 4 cleanups.
- **Review assistance: weaker than Claude.** `gpt-6-luna` returned **no review notes in any of the 10 cases.** It missed the contradiction and the misheard "I know it" in the Stage A transcript (conditional) and the likely "incident" / "incidence" mishearing (conditional), and the GST-scope note Claude made on the budget transcript. Conflicting commitments are still caught by the app's local conflict check in Conversation Studio, which does not depend on the model.

### Unresolved product-quality findings (accepted technically in Phase 3.7, open for Phase 4)

> **Phase 4A and 4B update (16 Dec 2026):** findings 1 and 2 were addressed in code and in the prompt, with mocked tests
> only; see [PHASE_4_CONVERSATION_QUALITY.md](PHASE_4_CONVERSATION_QUALITY.md). Model, effort, provider schemas and request
> shape are unchanged; the system prompt is longer and some refinements carry a `length_guide`. One correction: CS-06
> did return an uncertainty (the 70 and 150 overlap), so "listed no uncertainties" below holds for CS-01, not for both
> first turns. The findings and recorded results below are unchanged.

**AI review notes versus deterministic warnings.** Two different things appear in the review UI:
AI-generated notes (Conversation `warnings` with `source: "model"`, cleanup `review_notes` and
`possible_corrections`) and deterministic application checks that do not depend on the model
(Conversation `warnings` with `source: "check"`, cleanup `risk_flags`, and the browser's local spoken-correction
and commitment-conflict detection in `frontend/src/lib/dictation/`). In Phase 3.6 the models produced **no**
AI review notes at all (0 of 10 turns, 0 of 10 cleanups). The deterministic checks kept working: a mocked
regression test replays the live CL-01 cleanup (no notes, contradiction left in the text) and confirms the
local conflict check still blocks insertion in Conversation Studio until the text resolves it.

1. **Conversation reply quality.** Replies were terse (15 to 27 words), had no greeting or sign-off, listed no
   uncertainties (Claude noted that the 70 completed may already be counted in the 150 remaining), and carried
   no AI review notes. Not every message needs a greeting or sign-off; a fix should follow the received
   message's format, the user's preferences and the context, not add them everywhere.
2. **Multi-turn instruction preservation (high priority for Phase 4).** Both "more diplomatic" turns lengthened
   the shortened reply by about 31% (16 to 21 words), above the 20% tolerance. In one chain "keep it short"
   was recorded in the ledger (CS-02); in the other it was not (CS-07), so persistence there relied only on the
   instruction history.
   - *Reviewer note (Phase 3.7, separate from the recorded verdict):* CS-07 stays recorded as **pass**, because
     its own turn met every check. Read with CS-08, the missing ledger constraint is a reliability gap that the
     pass does not reflect; a stricter rubric would rate CS-07 a conditional pass.
3. **Cleanup review assistance.** `gpt-6-luna` gave zero review notes in 10 cleanups. It left an unmarked
   contradictory commitment unflagged (CL-01), did not flag likely misrecognised terminology ("incident" for
   "incidence", CL-02 and CL-04; "I know it" for "No, wait", CL-01), and missed the ambiguity of whether
   "excluding GST" covers both amounts (CL-05), which Claude had noted.
4. **Spoken-correction interpretation.** Applying an explicit correction preserves intended meaning but changes
   the literal text (see Safety above). Any automatically applied change must stay visible for human review:
   today through the original/cleaned comparison, `possible_corrections` and `risk_flags`.
5. **Validation limits.** One fictional conversation scenario; few multilingual samples (one Hindi, two
   Hinglish); explicit language hints not live-tested; no physical mobile testing; heuristic contradiction
   detection; refusals and incomplete responses not provoked live; one earlier intermittent Playwright
   failure (cause unconfirmed, not seen since); production authentication, abuse protection, rate limits
   and spending controls not built. **Not production-ready.**

Defects, classified:

| Finding | Class |
|---|---|
| Cleanup never produces review notes; misses misrecognitions and an unmarked contradiction | Product-quality issue |
| Conversation replies terse, no sign-off, no uncertainties or review notes | Product-quality issue |
| "More diplomatic" lengthens a shortened reply by about 30% | Minor defect |
| Style preference sometimes not recorded in the ledger | Minor defect |
| Cleanup applies clear corrections (less conservative than Claude); always listed and flagged | Behaviour change to note, not a defect |
| Prompt tuning for these models (review notes, sign-off) | Future enhancement; needs its own evaluation |
| Migration blockers | **None found** |

Recommended production configuration: `OPENAI_CONVERSATION_MODEL=gpt-6.1-terra`,
`OPENAI_CONVERSATION_REASONING_EFFORT=low`, `OPENAI_DICTATION_CLEANUP_MODEL=gpt-6-luna`, unchanged
`OPENAI_MODEL` and `OPENAI_TRANSCRIPTION_MODEL`. Keep Conversation Studio's 1 retry in production. Revisit
the cleanup model or prompt if review notes matter more than cost; that needs a new, separately approved
evaluation.

## Privacy wording

- Dictation notice: audio goes to OpenAI for transcription; optional cleanup sends the transcript text (not the audio) to OpenAI; the user reviews and can edit before insertion; WriteWise does not intentionally save recordings or transcripts; OpenAI handles what it receives under its own policies and the account's settings.
- Cleanup hint: "Cleanup sends the transcript text to OpenAI...".
- Conversation Studio: "WriteWise does not save this conversation ... Your text is sent to OpenAI, an external AI service ..."; the compact line says "Not saved by WriteWise" instead of "Not saved anywhere".
- Writing Studio guide, step 3: "Processed by OpenAI. Avoid confidential text." The guide disappears after the first result, so Phase 3.6 added a permanent notice under the generation controls: "Your text is processed by OpenAI to generate results. Avoid sharing confidential or sensitive information." (`data-testid="ws-privacy"`, same style as Conversation Studio's notice; a Jest test checks it stays visible after generation).
- The preview's replay of the recorded Stage A cleanup is now labelled as a historical Anthropic result (`claude-fable-5-2`, before the migration), so it cannot be mistaken for OpenAI output.

No encryption, zero-retention or compliance claim is made.

## Tests (all mocked; no test can reach a paid endpoint)

`conftest.py` sets a fake `OPENAI_API_KEY`, points `OPENAI_BASE_URL` (read by every OpenAI client) at a
closed local port, and empties the obsolete Anthropic variables so a developer's `.env` cannot leak in.
The fake Responses client is in `backend/tests/openai_fakes.py`.

| Suite | Before | Phase 3 | Phase 3.6 |
|---|---|---|---|
| Backend (pytest) | 483 passed, 78 skipped | 531 passed, 78 skipped | **531 passed, 78 skipped** |
| Frontend (Jest) | 233 passed | 234 passed | **235 passed** (Writing Studio notice); **236** in Phase 3.7 (empty-review-notes conflict test) |
| Browser (Playwright, mocked `/api`) | 83 passed | 83 passed | **83 passed** |

Replaced, not removed: every Anthropic-specific case (request shape, effort, stop reasons, thinking blocks,
529, missing Anthropic key, Anthropic client settings) now runs against the OpenAI equivalent (request
shape incl. `store: false` and `strict`, reasoning effort, `incomplete` reasons, refusal parts, reasoning
items, 503, missing OpenAI key, per-call timeout and retries). Two cases were dropped because the condition
no longer exists: "Conversation Studio works without OpenAI credentials" and "Writing Studio does not need
Anthropic credentials". They are covered by "missing OpenAI key is a clear error", "Conversation Studio and
Writing Studio are independently configured" and "no runtime module uses the Anthropic SDK". The
dictation independence tests now remove a model setting rather than a key, and a new test pins that a
missing key disables both dictation operations safely. No assertion was weakened.

## Proposed later cleanup-quality work (not done in this phase)

The Claude cleanups were safe but made no text edits. Ideas for a later, separately evaluated change:
an explicit instruction that removing clear filler and adding punctuation is expected; a short positive and
negative example pair; reporting `changed: false` when nothing was changed. Each needs a before-and-after
evaluation on the same transcripts, measuring readability gain and meaning preservation together.

## Integration with the original WriteWise app

One provider simplifies the handover: one SDK, one key, one error mapping. The original Vercel project
already has `OPENAI_API_KEY`; it would additionally need `OPENAI_CONVERSATION_MODEL` (and, if dictation is
ever enabled there, `OPENAI_TRANSCRIPTION_MODEL` and `OPENAI_DICTATION_CLEANUP_MODEL`). Integrate after the
live evaluation passes, by selective file integration, not by merging branches. Production still needs
authentication, rate limits, OpenAI project spending limits and monitoring before anything is public.
