# WriteWise Companion: Build Day record

**Event:** Claude Fable 5.2 Build Day, New Delhi, 15 December 2026
**Track:** Everyday
**Participation:** Solo (Garvit Mathur), working with Claude Code

This document separates what was built on the day from what already existed. The existing application was not written today and is not presented as if it were.

> **Open point:** organizer approval for building on an existing codebase had not been confirmed when this was written. If reuse is not allowed, only the items under "Built today" are the submission.

## Baselines

| | Commit |
|---|---|
| Original pre-event baseline (in `tymepas/WriteWise_Project`) | `0a1f35e2ecb526b1174fa7ecc5b1140cfcf544d2` |
| Sanitized baseline (starting point of this repository) | `25e4ed55d9da75e578375980c07b7fb2a796fb07` |

The two baselines have byte-identical file trees. [PROVENANCE.md](PROVENANCE.md) explains the difference (one credential removed from Git history) and the full development history. Everything after the sanitized baseline was done on 15 December 2026.

## Existed before the event (not built today)

**WriteWise**, an AI writing assistant, developed between April and October 2026:

- Ten writing modes: Auto, Grammar, Email, Tone, Rewrite, Paraphrase, Summarize, Expand / Shorten, Humanize and Prompt, with their prompts.
- Personalization panel, output variations, AI self-check scores, quick templates.
- The `POST /api/generate` endpoint and its OpenAI integration.
- Secret redaction, input limits, safe error handling.
- The React interface: dark visual identity, design tokens, components, responsive layout.
- The Vercel deployment setup.
- 65 mocked test functions (222 test cases) and opt-in live tests.

In the app this is now called **Writing Studio**. Its behaviour, prompts and provider are unchanged.

## Reused today as infrastructure

- FastAPI application, router and validation-error handler (`backend/server.py`).
- `backend/secret_redaction.py`, applied to Conversation Studio input as it is.
- The frontend toolchain (React 18, CRACO, Tailwind, shadcn/Radix, Axios, Sonner) and the existing CSS design tokens, button, card and label styles.
- `vercel.json`, `api/index.py` and the Python dependency layout. (`vercel.json` was removed later the same day, in commit `71b22cd`, because the demonstration ran on localhost only. See "Post-event notes".)
- The test conventions (fake provider client, FastAPI `TestClient`).

## Built today

**Conversation Studio**, the new default workspace: paste a message you received, say what you want, get a reply, and refine it by talking.

Backend (new files):

| File | What it does |
|---|---|
| `backend/anthropic_provider.py` | Anthropic integration with the official `anthropic` SDK: async client created on first use, server-side key, explicit model and effort settings, one structured-output call, 60 s timeout with one retry, and a mapping from every failure to a safe message. No fallback to another provider or model. |
| `backend/conversation_studio.py` | `POST /api/conversation/turn` for first drafts and refinements; request and response validation; the system prompt; JSON-encoded session context; the server-side ledger merge; the commitment checks. |
| `backend/conversation_mock.py` | Canned responses for local demo mode, off unless `CONVERSATION_STUDIO_MOCK=1`. |
| `backend/tests/test_conversation_studio.py` | 62 test functions (125 test cases), all with a fake Anthropic client. Includes the real model's replies from the live run as regression data. |

Frontend (new files):

| File | What it does |
|---|---|
| `frontend/src/components/ConversationStudio.jsx` | The workspace: inputs, example scenario, message understanding, suggested response with copy, warnings, refinement by instruction, context ledger, undo, reset, loading and error states. Session state is held in React memory only. |
| `frontend/src/components/ConversationStudio.css` | Its styles and the studio switch, built on the existing design tokens. |

Visual identity (frontend only, added after the functional work was validated):

| File | What it does |
|---|---|
| `frontend/src/theme.css` | Warm editorial palette as CSS variables: a light theme (default) and a dark theme, plus the theme selector's styles |
| `frontend/src/lib/theme.js` | Light / Dark / System preference: applies it, follows the operating system in System mode, stores only the choice in `localStorage` |
| `frontend/src/components/ThemeSwitch.jsx` | The three-option selector in the header |

`App.css` and `ConversationStudio.css` had their hardcoded colours replaced with those variables; no layout rule changed. The inherited purple-on-black look is gone in both studios.

Changes to existing files:

- `backend/server.py`: registers the new router, adds its field labels, closes the Anthropic client on shutdown (8 added lines; no existing logic changed).
- `backend/tests/conftest.py`: fake Anthropic key and a closed local base URL for tests.
- `frontend/src/App.js`: studio switch (Conversation Studio | Writing Studio), both studios kept mounted so neither loses state, a clearer message when Writing Studio has no OpenAI key.
- `frontend/src/components/WritewiseLogo.jsx`, `frontend/public/index.html`: product name and metadata; the link to the original production URL was removed.
- `api/requirements.txt`, `backend/.env.example`, `README.md`: Anthropic dependency, configuration and documentation.
- Phase 0.1 cleanup, also done today before feature work: removal of unused legacy artifacts, listed in PROVENANCE.md.

### What makes it more than a chat box

1. **The user's own words travel with every turn.** The original message, the original intention and recent instructions are re-sent verbatim, so the model never works from a summary alone.
2. **A ledger the model cannot quietly rewrite.** The server merges the ledger each turn. A fact or constraint changes only through a declared change, which the UI shows. Undeclared omissions are restored.
3. **Sender versus user.** A deadline the sender asks for is not a commitment by the user. Facts carry their source.
4. **Commitment checks outside the model.** The server flags promise-like sentences the user's words do not support, including a firm promise where the user only asked to request something.

## Verification status

| | Status |
|---|---|
| Implemented | Everything under "Built today" |
| Mock-tested | 347 backend test cases pass (222 inherited, 125 new). Covers first turn, refinement, ledger preservation, explicit corrections, commitment warnings, sender deadline versus user commitment, prompt injection handling, secret redaction, request limits, missing credentials, provider errors, malformed, refused and truncated responses, no silent fallback, and operation without OpenAI credentials |
| Frontend build | Production build compiles |
| Browser-tested | Against the local demo backend (canned responses): initial workspace, example scenario, generation, five refinement turns, suggestion chips, context preservation, commitment warning, error recovery, undo, copy confirmation, reset and undo of reset, studio switching with state kept on both sides, Writing Studio without an OpenAI key, mobile layout at 375 px |
| Model metadata lookup | `claude-fable-5-2` is available to the configured key, with structured outputs and all effort levels supported (a metadata request, not a generation) |
| Live-provider-tested | **Yes, on one scenario.** Eight generation requests to `claude-fable-5-2` in two batches, the second through the local HTTP endpoint after the fixes (see "Live validation" below) |
| Committed / pushed | On the `hackathon/conversation-studio` branch, on top of the sanitized baseline: the legacy cleanup, then Conversation Studio with its tests, documentation and theme, then a documentation-only update |
| Deployed | No. Demonstrated on localhost |

## Live validation

One batch on 15 December 2026, with explicit spending approval: five requests to `claude-fable-5-2` at effort `low`, retries off, using the fictional fieldwork scenario (first turn, then "Make it shorter", "Make it more diplomatic", "Do not mention the incidence rate", "Add that we will share another update tomorrow").

| Turn | Latency | Input tokens | Output tokens | Cost | Result |
|---|---|---|---|---|---|
| 1. First draft | 11.6 s | 2,834 | 922 | $0.060 | Pass |
| 2. Shorter | 7.4 s | 2,935 | 483 | $0.043 | Pass |
| 3. More diplomatic | 7.1 s | 3,036 | 575 | $0.047 | Pass, with a defect: the reply grew longer than the first draft |
| 4. No incidence rate | 10.4 s | 3,247 | 1,029 | $0.067 | Pass |
| 5. Update tomorrow | 7.1 s | 3,412 | 599 | $0.051 | Pass |

Total: 5 requests, $0.27 at $8 / $40 per million input / output tokens. Every response matched the schema.

What held across all five turns: the 70 completed interviews stayed in the reply; Friday was never confirmed; Monday stayed a request; the sender's 150 was never labelled a user fact; no ledger item was changed or removed; the only ledger changes were the two the user asked for (a new constraint in turn 4, a new fact in turn 5); the automatic commitment checks raised no false warning, including on the authorized "We will share another update tomorrow".

Defects found, none critical, and what was changed:

1. **An earlier instruction was partly undone.** "Make it more diplomatic" made the reply longer again after "Make it shorter". The prompt now states that earlier instructions still stand.
2. **Suggested next steps could carry unverified claims.** The model proposed chips such as "Add that 80 interviews remain after today's 70" and "Add that we will keep them updated on daily progress", and a chip applied itself with one click, which would have made the claim count as the user's own words. Chips now only fill the instruction box, the server drops suggestions that contain a commitment or a figure nobody gave, and the prompt tells the model not to propose them.
3. **Advisory notes were noisy.** The first turn returned four AI notes (one about missing names, one repeating the clarifying question) shown in the same amber style as real warnings. Notes are now limited to three, a note that repeats the question is dropped, and the UI shows them in a quieter style apart from the automatic checks.

The server-side and UI parts of these fixes are covered by mocked tests.

### Second batch: the fixes, through the real endpoint

Three more requests, with approval, sent over HTTP to `POST /api/conversation/turn` on the local application (demo mode off, retries off): first draft, "Make it shorter", "Make it more diplomatic".

| Turn | Latency | Input tokens | Output tokens | Cost | Reply length | Result |
|---|---|---|---|---|---|---|
| 1. First draft | 10.0 s | 2,975 | 909 | $0.060 | 73 words | Pass |
| 2. Shorter | 6.0 s | 3,110 | 551 | $0.047 | 47 words | Pass |
| 3. More diplomatic | 6.4 s | 3,210 | 526 | $0.047 | 55 words | Pass |

Total: 3 requests, $0.15. Across both batches: 8 requests, $0.42.

- **Defect 1 is fixed in practice.** "Make it shorter" was recorded as the constraint "Keep the reply short", and the more diplomatic version stayed at 55 words, shorter than the first draft.
- **Defect 2:** all nine suggestions the model proposed were about tone, order or length. None carried a figure or a commitment, so the server filter had nothing to remove.
- **Defect 3:** two notes per turn, none about names, none repeating the clarifying question.
- As before: 70 interviews kept, Friday not confirmed, Monday asked as a question, no automatic warning, no ledger item changed or removed.

The raw records of both batches (synthetic scenario, token counts, replies; no credentials) are in [docs/live-validation/](docs/live-validation/).

## Local demonstration

The submission is demonstrated on localhost. It is not deployed. Run both commands from the repository root, each in its own PowerShell window.

Backend with the real model (needs `ANTHROPIC_API_KEY` in `backend/.env`; no OpenAI key is needed):

```powershell
.venv\Scripts\python.exe -m uvicorn --app-dir backend server:app --port 8001
```

Frontend:

```powershell
cd frontend; $env:REACT_APP_BACKEND_URL="http://localhost:8001"; npm start
```

Open `http://localhost:3000` (on the post-hackathon branch, select **Conversation Studio** first), choose **Load example**, then **Generate response**, and refine with "Make it shorter", "Make it more diplomatic", "Do not mention the incidence rate" and "Add that we will share another update tomorrow". Each turn takes about 6 to 12 seconds and costs about $0.05.

**Emergency fallback** if the network or the API is unavailable: stop the backend and start it in demo mode instead. It returns canned responses for the example, calls no AI service, costs nothing, and every reply carries a visible "Demo data" badge. Say so when presenting it.

```powershell
$env:CONVERSATION_STUDIO_MOCK="1"; .venv\Scripts\python.exe -m uvicorn --app-dir backend server:app --port 8001
```

The variable stays set in that PowerShell window. To go back to the real model, open a new window or run `Remove-Item Env:CONVERSATION_STUDIO_MOCK` first. No "Demo data" badge on a reply means the real model wrote it.

## After the hackathon

Conversation Studio is meant to be integrated into the original WriteWise product. [docs/INTEGRATION_HANDOVER.md](docs/INTEGRATION_HANDOVER.md) lists the files, the endpoint contract, the configuration, the likely conflicts and the security requirements.

### Roadmap: Smart Dictation (not built)

Planned for after the event, and not part of this submission: speaking instead of typing in both studios.

*Post-event note:* a record-and-transcribe version was later built on the `feature/post-hackathon-improvements` branch (Phase 2). It is not part of the Build Day work; see [docs/SMART_DICTATION.md](docs/SMART_DICTATION.md).

- Microphone input with natural speech transcription.
- Handling of pauses and punctuation, and removal of filler words.
- Refining the transcript into clean text while preserving what the speaker meant.
- Reusable dictation components shared by Conversation Studio and Writing Studio.
- Browser compatibility and microphone permission handling.
- Privacy: what audio leaves the device, and where it is processed.
- A feasibility check for English, Hindi and Hinglish.

## Deferred

Authentication, a database, saved conversations, email or messaging integrations, attachments, voice, retrieval, multi-agent setups, automatic sending, billing, editing the ledger by hand, and side-by-side draft comparison. Streaming responses and live tests for Conversation Studio are also not built.

## Known limitations

- **Live-tested on one scenario only** (see "Live validation"). Other kinds of message, other languages and long conversations are untested against the real model.
- The commitment checks are English-only pattern matching. They miss commitments phrased in ways the patterns do not cover and can flag harmless sentences. They prompt a review; they do not certify a reply.
- The ledger merge compares text. If the model rewords a fact heavily without declaring a change, both versions can appear.
- Prompt injection through the received message is reduced by passing it as data and by the model's instructions, not eliminated.
- Secret redaction covers common key formats and `password=...` style assignments, not every secret.
- Only the last 10 instructions are sent to the model; older ones survive through the ledger.
- The session lives in the browser tab. A reload clears it.
- The API has no rate limiting of its own. See "Before exposing it publicly" in [docs/INTEGRATION_HANDOVER.md](docs/INTEGRATION_HANDOVER.md) before exposing a deployment.
- Writing Studio needs an OpenAI key. Without one it reports that it is unavailable.
- The reply is a draft. The user must read it before sending.

## Post-event notes

Everything above is the record of 15 December 2026 and is kept as it was written, apart from cross-references to these notes. Later corrections and work:

- **Deployment configuration.** `vercel.json` was removed in commit `71b22cd`, the last commit on the `hackathon/conversation-studio` branch, because the submission was demonstrated on localhost only. `api/index.py` and `api/requirements.txt` remain. Statements above that list `vercel.json` describe the state during the event.
- **Local environment.** The Python virtual environment used for the demonstration is `.venv` at the repository root, which is what the commands under "Local demonstration" assume.
- **Writing Studio.** "Unchanged" refers to its behaviour, prompts, provider and API. Its colours were moved onto the shared theme tokens during the event (see "Visual identity" above).
- **Runtime provider (Phase 3, post-event).** On `feature/post-hackathon-improvements`, Conversation Studio no longer calls Anthropic: it uses OpenAI, configured with `OPENAI_API_KEY` and `OPENAI_CONVERSATION_MODEL`, and `backend/anthropic_provider.py` was removed. Everything above, including the Anthropic integration, the `claude-fable-5-2` live validation and "Local demonstration", describes the Build Day submission, which is preserved unchanged on `hackathon/conversation-studio`. See [docs/PROVIDER_MIGRATION_OPENAI.md](docs/PROVIDER_MIGRATION_OPENAI.md).
- **Post-hackathon work** continues on the separate local branch `feature/post-hackathon-improvements` and is not part of the submission:
  - a responsive shared header, with theme and accessibility fixes and larger touch targets on phones;
  - Writing Studio as the default and first workspace (at the event Conversation Studio opened first);
  - larger, viewport-aware editors, one shared workspace width for both studios, and a short workflow guide in each studio;
  - a frontend test foundation (see [docs/FRONTEND_TESTING.md](docs/FRONTEND_TESTING.md)).
