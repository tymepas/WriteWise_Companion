# Provider migration: OpenAI as the only runtime provider

Status: **approved direction, not implemented.** Assessed 16 Dec 2026 (Phase 2.3.1). Nothing in this
document has been built, configured or tested against a live service.

## Decision

The production app will use OpenAI as its only runtime AI provider, for Writing Studio, Conversation
Studio, dictation transcription and transcript cleanup. Claude and OpenCode remain development tools.
They are not runtime dependencies.

Model IDs are deliberately not chosen here. Each one must be taken from OpenAI's official model
documentation and confirmed against the project's API key before use. This document does not claim
that the current key can use any particular model.

## Where things stand

| Feature | Runtime provider today | Module | Config read today |
|---|---|---|---|
| Writing Studio (all modes, incl. Prompt) | OpenAI, Responses API, JSON mode (`json_object`), 1 retry | `backend/server.py` (`request_model`) | `OPENAI_API_KEY`, `OPENAI_MODEL` (code default `gpt-5.6-terra`) |
| Dictation transcription | OpenAI, audio transcription API, 0 retries | `backend/transcription_provider.py` | `OPENAI_API_KEY`, `OPENAI_TRANSCRIPTION_MODEL` (required, no default) |
| Conversation Studio | **Anthropic**, Messages API, strict JSON schema, effort, 1 retry | `backend/anthropic_provider.py` (`generate_json`), `backend/conversation_studio.py` | `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL` (default `claude-fable-5-2`), `ANTHROPIC_EFFORT` |
| Transcript cleanup | **Anthropic**, the same `generate_json`, effort `low`, 6000 tokens, 0 retries | `backend/transcript_cleanup.py` | `ANTHROPIC_API_KEY`, `DICTATION_CLEANUP_MODEL` (required, must match `claude-...`) |

Only two features need to move. Writing generation and transcription are already on OpenAI.

## Anthropic-specific code to replace

- `backend/anthropic_provider.py`: the whole module. It holds the `AsyncAnthropic` client, `output_config`
  (effort plus JSON schema), mapping for `stop_reason` (`refusal`, `max_tokens`), error mapping
  (including Anthropic's 529 "overloaded"), the `claude-...` model pattern, and the
  `ProviderError` / `UNEXPECTED_RESPONSE` names that other modules import.
- Importers of `ProviderError`: `conversation_studio.py`, `conversation_mock.py`, `transcript_cleanup.py`,
  `dictation.py`. Move `ProviderError` to a neutral module first (for example `provider_errors.py`), so
  the switch does not touch the mock or dictation code.
- `server.py` closes `anthropic_provider`'s client at shutdown.
- `dictation.py` decides whether cleanup is available by checking `ANTHROPIC_API_KEY`, and so does the
  cleanup endpoint. Both must check `OPENAI_API_KEY` instead.
- `transcript_cleanup.configured_model()` validates against `anthropic_provider.MODEL_ID` (`claude-...`).
- `api/requirements.txt` has `anthropic>=2.21,<3`. Remove it only once nothing imports it.

## Structured-output contracts

All three schemas (Conversation initial, Conversation refinement, cleanup) are plain object schemas.
Checked in this phase:

- every property is required;
- every object sets `additionalProperties: false`;
- the only keyword used beyond `type`, `properties`, `items` and `required` is `enum` (6 uses);
- there are no nullable types, no `anyOf`, no `$ref`, and no length or pattern constraints.

Those are the conditions OpenAI's Structured Outputs documentation sets for strict schemas, so the
schemas should port unchanged. That still has to be confirmed by a mocked contract test and one live
call per schema.

What changes in the call:

| Concern | Anthropic today | OpenAI equivalent to implement |
|---|---|---|
| Schema enforcement | `output_config.format = json_schema` | Responses API `text.format = {type: "json_schema", name, schema, strict: true}` |
| Refusal | `stop_reason == "refusal"` | a refusal content item in the output; map it to the existing 422 message |
| Truncation | `stop_reason == "max_tokens"` | `status == "incomplete"`, `reason == "max_output_tokens"`; `server.py` already handles this for Writing |
| Content filter | none | `reason == "content_filter"`; `server.py` already has a message for it |
| Reasoning depth | `effort` (`low`…`max`) | a reasoning-effort setting, **only if the chosen model supports it**; check the model page |
| Token cap | `max_tokens` (includes thinking) | `max_output_tokens` (check whether reasoning tokens count toward it for the chosen model) |
| Errors | Anthropic exception classes, 529 | OpenAI exception classes; reuse the mapping already in `transcription_provider.py` and `server.py` |

The business-rule validation after parsing (ledger merge, commitment warnings, and cleanup checks on
numbers, negations and contradictions) is provider-independent and stays as it is.

## Configuration

These are the names the code reads today (checked in `backend/*.py` and `backend/.env.example`):
`OPENAI_API_KEY`, `OPENAI_MODEL`, `OPENAI_TRANSCRIPTION_MODEL`, `DICTATION_CLEANUP_MODEL`,
`ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL`, `ANTHROPIC_EFFORT`. There are no existing
`OPENAI_CONVERSATION_MODEL` or `OPENAI_DICTATION_CLEANUP_MODEL` variables.

Proposed:

| Purpose | Proposed variable | Notes |
|---|---|---|
| Writing | `OPENAI_MODEL` (unchanged) | |
| Transcription | `OPENAI_TRANSCRIPTION_MODEL` (unchanged) | |
| Conversation Studio | `OPENAI_CONVERSATION_MODEL` (new, required) | No fallback to `OPENAI_MODEL`, matching the dictation rule that a change to one feature's model never silently changes another's |
| Conversation effort | `OPENAI_CONVERSATION_REASONING_EFFORT` (new, optional) | Only if the chosen model supports it |
| Cleanup | `OPENAI_DICTATION_CLEANUP_MODEL` (new, required) | Replaces `DICTATION_CLEANUP_MODEL`. A new name means an old `claude-...` value cannot be sent to OpenAI by mistake. If the old variable is still set, the server should refuse to start with a clear message |
| Removed | `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL`, `ANTHROPIC_EFFORT`, `DICTATION_CLEANUP_MODEL` | Same rule: if any is still set, fail loudly instead of ignoring it |

Model validation changes from a `claude-...` pattern to an OpenAI ID pattern. The pattern must not
default or substitute a model.

## User-facing text and privacy

These strings name Anthropic today:

- `DictationDialog.jsx`: "Optional cleanup sends the transcript text, not the audio, to Anthropic." and
  "OpenAI and Anthropic handle what they receive…"
- `TranscriptReview.jsx`: "Cleanup sends the transcript text to Anthropic…"
- the Conversation Studio "not configured" message ("the Anthropic API key is missing").

After the migration, every one of them must say OpenAI, and the privacy notice reduces to a single
provider. Do not add any data-retention claim that isn't taken from OpenAI's current terms. These
strings mention Claude but are not runtime references, so they stay: `QuickTip.jsx` (paste "into
ChatGPT, Claude or Gemini"), plus test names and comments describing the Stage A evidence.

## Tests

- Backend: `tests/conftest.py` sets a fake `ANTHROPIC_API_KEY` and points `ANTHROPIC_BASE_URL` at a
  closed port. Anthropic is mentioned on 38 lines of `test_conversation_studio.py` and 17 of
  `test_dictation.py` (fake clients, exception classes, configuration). These become OpenAI fakes; the
  pattern already used for transcription and Writing can be reused.
- Frontend: the Jest privacy-notice assertions (`"not the audio, to Anthropic"`) and the Playwright
  privacy checks change with the text. The Stage A replay fixture keeps its provenance (see below).
- New tests: a schema contract for each of the three schemas sent with `strict: true`, refusal,
  `incomplete` (`max_output_tokens`, `content_filter`), stale Anthropic variables refused at startup,
  and cleanup availability following `OPENAI_API_KEY`.

## Evaluation and evidence

- Keep the Anthropic evidence as it is. The Stage A and Stage B results files, the Stage A replay fixture
  (`frontend/e2e/stage-a-live.json`) and the contradiction replays record what `claude-fable-5-2` did.
  Label them by provider; do not relabel or delete them.
- The cleanup prompt and the Conversation Studio system prompt were tuned on Claude. Moving them to
  another model can change behaviour even when the schema holds. The Stage B cleanup scenarios (B1
  retraction, B2 terminology, B3 amount correction and GST scope) and the Conversation Studio live
  checks must be re-run on the chosen OpenAI model before switching. This is a paid batch, so it needs
  explicit approval and caps, as before.
- The acceptance bar for cleanup stays the same: no change to meaning, numbers or negations; retractions
  flagged but not applied.

## Cost and latency

These cannot be stated until the models are chosen. The baseline to compare against:

| Measure | Value | Source |
|---|---|---|
| Cleanup cost per call | about $0.025 to $0.051 | 3 Stage B calls, `claude-fable-5-2` at $8 / $40 per million tokens |
| Cleanup latency | 4.4 to 9.5 s | Stage B provider latency |
| Transcription | about $0.0015 per 20 s, 1.1 to 2.2 s | Stage B, `gpt-transcribe` (unchanged by the migration) |

In Stage B, cleanup produced no text edits, only review notes. That makes it the place where a cheaper
or faster model is most likely to be enough, but this has to be measured, not assumed.

## Integration (original WriteWise app)

A single provider makes the handover simpler: one SDK, one key and one set of error mappings. The
integration guide (`docs/INTEGRATION_HANDOVER.md`) currently lists the Anthropic module and its
variables. Update it when the migration lands, not before, so it keeps describing the code as it is.

## Suggested order (not started)

1. Move `ProviderError` to a neutral module. No behaviour change.
2. Add an OpenAI `generate_json` with the same signature and error contract, plus mocked tests.
3. Switch transcript cleanup: config, availability check, privacy text, tests.
4. Switch Conversation Studio. Keep canned mode working.
5. Remove the Anthropic module, SDK and variables, and refuse stale variables at startup.
6. Run a capped live evaluation on the chosen models. Update the docs and the integration guide.
