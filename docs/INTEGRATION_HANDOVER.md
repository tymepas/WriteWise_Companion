# Conversation Studio: integration handover

How to bring Conversation Studio, built in this repository on 15 December 2026, into the original WriteWise product after the hackathon. Nothing here has been applied to the original repository (`tymepas/WriteWise_Project`) or its production deployment.

**Update, 22 Dec 2026: the integration candidate is `feature/post-hackathon-improvements` at `418fb601a58482f7a02c8427bfa9e004f028589c`**, accepted by the owner as a development candidate, not for production. The original (`tymepas/WriteWise_Project`, `main` at `0a1f35e2ecb526b1174fa7ecc5b1140cfcf544d2`) has not changed since the Companion was started from its content, and the two repositories share no history. This document describes the state of Phases 3 and 4 with later notes; where it differs from the list below, the list holds. Nothing has been applied to the original repository.

- **Files, compared by Git's content identifiers:** of the original's 104 files outside `docs`, 79 are identical in the Companion, 20 differ and 5 exist only in the original (`vercel.json`, `design_guidelines.json`, the two health-check plugin files, `tests/__init__.py`). The Companion adds 99 files outside `docs`, `evaluation` and `memory`: 12 backend modules, 37 backend test files, 20 frontend source files, 15 frontend unit-test files, 11 browser-test files, 2 Playwright configurations and 2 documents.
- **Backend modules to copy (12):** the list below plus `writing_integrity.py`; the conversation and dictation modules changed in the reliability stages 1 to 7.
- **Writing Studio is touched:** `server.py` differs by 160 added and 24 removed lines, of which one part is wiring and the other changes Writing Studio (grounded prompts, text that may come back unchanged, an optional suggestion, `integrity_findings` and `unchanged` in the response, new error texts, and **a provider refusal and an over-long text answer 422 instead of 502**).
- **Contracts:** a fact may carry `status: "unconfirmed"` with `reason: "unclear_withdrawal"`; a dictation correction may carry `high_impact`; warnings have new wordings and a plan advisory exists.
- **Dependencies:** none added at run time (`api/requirements.txt`, `backend/requirements.txt`, `api/index.py` and `api/.python-version` are identical in both). The frontend gains three development packages and four scripts.
- **Expected tests after a complete transfer:** backend 3,860 passed, 78 skipped, 9 strict expected failures; Jest 316; Playwright 111; integrated workflows 9.
- **Open in the candidate:** the release blockers of the [evaluation report](PHASE_5_EVALUATION_REPORT.md#stage-7-consolidated-reliability-cycle-22-dec-2026-offline-only); real microphone testing and the sealed private cases, deferred to the integrated application; and one inconsistency found in the browser: Conversation Studio answers 502 with a generic text when the provider declines a message.

## Start here: do not merge this branch

This repository's history was rewritten before the first push (one credential removed, see [PROVENANCE.md](../PROVENANCE.md)). 28 of its 33 inherited commits have different hashes from the original repository, so `git merge` or a pull request between the two repositories would treat the whole history as new.

Integrate by **content**, not by history:

- copy the new files listed below, and
- re-apply the small edits to existing files by hand (or as a patch made with `git format-patch -1 <feature commit>` and applied with `git am -3` or `git apply -3`).

The file tree at this repository's starting point is byte-identical to the original baseline `0a1f35e`, so the feature patch applies cleanly to that commit. If the original has moved on since, expect conflicts only in the files under "Edits to existing files".

> **Provider migration (Phase 3, 16 Dec 2026): implemented, mock-tested and checked in a capped live batch (Phase 3.6: 20 requests, no failures, no migration blockers).** The app now uses OpenAI as its only runtime provider; `anthropic_provider.py` and the `anthropic` SDK are gone, and this guide describes the code after the migration. The live batch was small (one fictional scenario, ten transcripts); see the findings in [PROVIDER_MIGRATION_OPENAI.md](PROVIDER_MIGRATION_OPENAI.md#live-evaluation-phase-36) before integrating. Details: [PROVIDER_MIGRATION_OPENAI.md](PROVIDER_MIGRATION_OPENAI.md). The live-validation figures below were measured with Claude at the Build Day.

## New files (copy as they are)

| File | Purpose | Depends on |
|---|---|---|
| `backend/openai_structured.py` | OpenAI client for structured calls (Responses API, strict JSON schema, `store: false`), safe error mapping, usage logging. Shared with transcript cleanup | `openai` SDK (already a dependency of the original) |
| `backend/conversation_studio.py` | Endpoint, request and response models, system prompt, model settings, ledger merge, commitment checks | `openai_structured`, `secret_redaction.redact_secrets`, FastAPI, Pydantic v2 |
| `backend/conversation_instructions.py` | Phase 4A: reads lasting instructions, decides whether the user's words support a ledger change, length guide and notes. Required by `conversation_studio.py` | standard library only |
| `backend/conversation_authority.py` | Phase 4A.1: whether the user's own words authorise a commitment. Required by `conversation_studio.py` | `conversation_instructions` |
| `backend/conversation_commitments.py` | Phase 4D: which clauses of a reply commit the user. Required by `conversation_authority.py` and `conversation_studio.py` | `conversation_instructions` |
| `backend/conversation_facts.py` | Phase 4D: whether a ledger fact comes from the user, the sender or nobody. Required by `conversation_studio.py` | `conversation_instructions`, `conversation_authority` |
| `frontend/src/lib/conversation/notes.js` | Phase 4D: tells a repeated AI note from a new one | none |
| `backend/tests/test_conversation_reliability.py`, `reliability_cases.py`, `reliability_heldout.json` | Phase 4D and 4E tests; they also replay `docs/phase-4-evaluation/integrated-results-2026-12-16.json` | the files above |
| `backend/tests/integrated_server.py`, `frontend/e2e-integrated/`, `frontend/playwright.integrated.config.js` | Both features together with fake providers. Test only: never deploy `integrated_server.py` | the test files above |
| `backend/conversation_mock.py` | Canned responses for local demo mode | `openai_structured.ProviderError` |
| `backend/tests/test_conversation_phase4.py`, `test_conversation_authority.py` | Phase 4 tests; they replay the recorded answers in `docs/openai-migration-evaluation/` and `docs/phase-4-evaluation/`, so copy those too | the files above |
| `backend/tests/test_conversation_studio.py`, `openai_fakes.py`, `test_openai_structured.py` | Mocked tests with a fake OpenAI Responses client, plus schema contract tests | `backend/tests/conftest.py` edits below |
| `frontend/src/components/ConversationStudio.jsx` | The workspace | see "Frontend dependencies" |
| `frontend/src/components/ConversationStudio.css` | Its styles and the studio switch | colour tokens on `:root` in `theme.css`, motion tokens on `:root` in `App.css` (see "Visual theme") |
| `docs/live-validation/*.json` | Raw records of the two live test batches | none |
| `frontend/src/theme.css`, `frontend/src/lib/theme.js`, `frontend/src/components/ThemeSwitch.jsx` | Warm light and dark themes with a Light / Dark / System selector | Optional, and separate from Conversation Studio: see "Visual theme" below |

## Edits to existing files

| File | Change | Take it? |
|---|---|---|
| `backend/server.py` | Imports `openai_structured` and `conversation_studio`; merges `conversation_studio.FIELD_LABELS` into `FIELD_LABELS`; `api_router.include_router(conversation_studio.router)` before `app.include_router(api_router)`; `await openai_structured.close_client()` in the shutdown hook; `openai_structured.warn_obsolete_settings()` after `load_dotenv`. Writing Studio's code is not touched | Yes |
| `backend/tests/conftest.py` | Fake `OPENAI_API_KEY`, `OPENAI_BASE_URL` pointed at a closed local port, fixed model settings, obsolete Anthropic variables emptied, mock mode off | Yes, required for the tests to be safe |
| `api/requirements.txt` | No change for the original (the hackathon's `anthropic` line was removed in Phase 3) | Nothing to take |
| `backend/.env.example` | `OPENAI_CONVERSATION_MODEL` and the optional effort setting | Yes |
| `frontend/src/App.js` | `studio` state and the header switch; both studios rendered inside `<div hidden>` wrappers so neither loses state; `HowItWorks` shown only in Writing Studio; header status text; a clearer toast when the OpenAI key is missing | Yes, but re-apply by hand: this is where a conflict is most likely |
| `frontend/src/components/WritewiseLogo.jsx` | Adds a "Companion" tag to the logo | Product decision: skip it to keep the WriteWise name |
| `frontend/public/index.html` | Title and link-preview text say "WriteWise Companion"; the `og:url` pointing at the original production site was removed | Skip or adapt: the original should keep its own name and URL |
| `README.md` | Rewritten around Conversation Studio for the hackathon submission | Take the Conversation Studio and API sections; the original product's own README content is preserved in the appendix of this document |
| Legacy cleanup (deleted `frontend/plugins/health-check/`, `design_guidelines.json`, `tests/__init__.py`; trimmed `craco.config.js`, `.gitignore`; one script line removed from `index.html`) | Separate from the feature (first commit) | Optional. None of it is needed for Conversation Studio |

## Endpoint contract

`POST /api/conversation/turn` serves the first draft and every refinement. The full request and response shapes, limits and status codes are in the README under "API". The points that matter for integration:

- **Stateless.** The client sends the whole session each turn: `received_message`, `intent`, `facts`, `constraints`, `current_draft`, `history` (last 10 turns), `instruction`, and, for the commitment check only, older instructions (`earlier_instructions`) and the part of an instruction that came from a suggestion (`suggested_text`). No database or session store is needed.
- **First turn** has no `instruction`, `current_draft` or `history`. A **refinement** needs both `instruction` and `current_draft`.
- **Unknown fields are rejected** (`extra="forbid"`). Adding a field means changing `ConversationTurnRequest`.
- **Errors** use the existing shape `{"detail": "..."}` and go through the existing validation-error handler in `server.py`, which reads `FIELD_LABELS`.
- **A fact has three possible sources** since Phase 4D: `user`, `sender` and `assumed`. An interface must not show `assumed` as anybody's fact, and has to send it back with that label. The model itself still returns only the first two.
- `mock: true` in a response means demo mode answered. It must never appear in production.

## Provider configuration (OpenAI)

| Variable | Required | Notes |
|---|---|---|
| `OPENAI_API_KEY` | Yes | The same server-side key Writing Studio already uses. Never sent to the browser |
| `OPENAI_CONVERSATION_MODEL` | Yes | No default and no fallback to `OPENAI_MODEL`. Recommended `gpt-6.1-terra` (Phase 3.6 live batch: 10 turns, no failures). Missing: Conversation Studio returns 503 and Writing Studio is unaffected. An unavailable model is a configuration error, never a silent substitute |
| `OPENAI_CONVERSATION_REASONING_EFFORT` | No | `low` (default), `none`, `medium`, `high`, `xhigh`, `max`, as the model allows |
| `CONVERSATION_STUDIO_MOCK` | No | `1` for canned responses. Local use only |

Fixed in code (`conversation_studio.py`, `openai_structured.py`): 60-second timeout, one SDK retry, `max_output_tokens` 8,000 (covers reasoning as well as the answer), strict `json_schema` output, `store: false`, no tools, no `previous_response_id`, no fallback to another model or provider.

Writing Studio keeps its own client (90 s, one retry, JSON mode) and `OPENAI_MODEL`; Conversation Studio uses a separate client and model setting. Old `ANTHROPIC_*` variables are ignored, with a startup warning that names them.

## Frontend dependencies

`ConversationStudio.jsx` uses only what the original app already has:

- packages: `react`, `axios`, `sonner`, `lucide-react` (icons `AlertTriangle`, `ArrowRight`, `Check`, `Copy`, `CornerDownLeft`, `FlaskConical`, `Loader2`, `MessageSquareReply`, `Pencil`, `RotateCcw`, `ShieldCheck`, `Sparkles`, `Undo2`);
- components: `@/components/ui/button`, `@/components/CharCount` (`CharCount`, `warnIfPasteTooLong`);
- classes from `App.css`: `heading-1`, `heading-accent`, `subheading`, `editor-card`, `field-label-row`, `input-label`, `controls-row`, `generate-btn` (with `generate-sheen`, `generate-icon`, `generate-arrow`, `is-loading`), `copy-btn`, `spin`, and the header's `site-header` and `ai-status`;
- CSS variables on `:root` (colours in `theme.css`; `--dur-*` and `--ease-*` in `App.css`, moved there from `.app-root` after the event): `--surface`, `--border`, `--border-strong`, `--text`, `--text-2`, `--text-muted`, `--text-subtle`, `--placeholder`, `--violet`, `--indigo`, `--blue`, `--focus`, `--warn`, `--danger`, `--dur-micro`, `--dur-ui`;
- `REACT_APP_BACKEND_URL`, read the same way as in `App.js`;
- the shared `<Toaster>` that `App.js` already renders.

The component takes one optional prop, `onBusyChange(boolean)`, used for the header status. It keeps all session state in React memory and must stay mounted while hidden, or switching studios loses the conversation.

If the original app renames or restyles any class above, Conversation Studio's look changes with it. Nothing else in the app depends on the new CSS file.

## Visual theme

The warm theme is a separate change from Conversation Studio and touches the original app's look, so decide on it separately.

- All colours are CSS variables in `theme.css`, defined on `:root` (light) and `:root[data-theme="dark"]`. `App.css` defines no colour tokens; its hardcoded colours were replaced with the variables (the last one, the switch thumb, became `--switch-thumb` after the event). Motion tokens (`--dur-*`, `--ease-*`) are on `:root` in `App.css`. The variable names `--violet`, `--indigo`, `--blue` and `--cyan` were kept so existing rules did not need rewriting, but they now hold terracotta and olive.
- `index.css` holds matching values for the shadcn/Tailwind tokens (`:root` and `.dark`), which style toasts, dialogs and menus.
- `lib/theme.js` sets `data-theme` and the `dark` class on `<html>`. A short inline script in `public/index.html` does the same before first paint.
- **To take Conversation Studio without the new look:** keep the original `App.css` and `index.css`, skip the three theme files, and give `ConversationStudio.css` the token names it now expects (`--primary`, `--on-primary`, `--accent-text`, `--surface-sunken`, `--warn-bg`, `--warn-border`, `--danger-bg`, `--danger-border`, `--info`, `--info-bg`, `--info-border`, `--success`) by defining them on `.app-root` with the original colours.

## Tests and evidence

**Phase 5 (16 Dec 2026)** adds no runtime file. `evaluation/` is development tooling: leave it out of a deployment. To check moved code, run `python -m evaluation free` there and compare with a run from here. Open findings and release conditions: [PHASE_5_EVALUATION_REPORT.md](PHASE_5_EVALUATION_REPORT.md).

- `pytest backend/tests`: 347 passed, 78 skipped (the opt-in live OpenAI tests), 0 failed. 222 of the passing cases are the original suite, unchanged.
- The new tests never reach a paid API: fake client, fake key, and a base URL on a closed local port.
- Live validation: 8 requests to `claude-fable-5-2`, $0.42 in total, in two batches. The second went over HTTP to the real endpoint. Summary in [HACKATHON.md](../HACKATHON.md), raw records in [live-validation/](live-validation/).
- There are no live tests for Conversation Studio in the test suite. The two batches were run from one-off scripts that are not in the repository.
- At the event the frontend had no automated tests and was checked by hand in a browser, desktop and 375 px. After the event, the `feature/post-hackathon-improvements` branch added Jest component tests and Playwright browser tests with mocked API responses; see [FRONTEND_TESTING.md](FRONTEND_TESTING.md).

## Possible integration conflicts

1. **History** (see the top of this document).
2. **`App.js`**: the Writing Studio JSX is now wrapped in a `hidden` div. At the event `HowItWorks` was shown in the header only in Writing Studio. After the event it moved out of the shared header, because it overlapped the header controls at wide desktop widths. It is now a reusable workflow guide (`HowItWorks.jsx` with `HowItWorks.css`): Writing Studio shows it at the top of the Quick start panel, Conversation Studio below its compose form, and both disappear once a result exists. The shared header is a CSS grid defined in `App.css` (`.site-header`). Any later change to the original `App.js` render tree or header will conflict here. Re-apply the changes by hand. Both studios fill the shared `.shell` (up to 1840px with responsive gutters). Conversation Studio's own 1480px cap from the event was removed after it, so the two studios have the same width and margins; long text keeps its own reading width.
3. **Product name**: this repository says "WriteWise Companion" in the logo, the page title and the README. Decide the name before copying `WritewiseLogo.jsx`, `index.html` or the hero text in `ConversationStudio.jsx`.
4. **Default workspace**: at the event Conversation Studio opened first. After the event, Writing Studio became the default and the first header option (`useState("writing")` and the `STUDIOS` order in `App.js`), which matches the original product. The choice is not stored.
5. **Dependencies**: only `openai` 3.x (no `anthropic` since Phase 3). Tested here with `openai` 3.69.1, `httpx2` 2.18.1, `pydantic` 2.14.4, `fastapi` 0.110.1. The Responses API parameters used (`store`, `reasoning`, `text.format` with `strict`) need an SDK version that accepts them; 3.69.1 does.
6. **Rate-limit rule**: the original production relies on one Vercel Firewall rule for `/api/generate`. The Hobby plan allows one rate-limit rule per project, so it must be widened to the `/api/` prefix to cover the new endpoint.
7. **Function duration**: a turn can take a little over two minutes in the worst case (60 s timeout, one retry). Vercel's documented Hobby limit is 300 s with Fluid Compute, which is on by default for projects created after 23 April 2025. An older project may have it off: check Project Settings before relying on it.
8. **Secret redaction** is shared. A change to `secret_redaction.py` affects both studios.

## Security requirements

- Keys stay in server environment variables. Nothing with a key is ever sent to or built into the frontend.
- Never set `CONVERSATION_STUDIO_MOCK` in production.
- Keep `extra="forbid"` on the request model, so clients cannot inject a system prompt, model or settings.
- Keep user text inside the JSON session document. Do not concatenate it into the system prompt.
- Do not log request bodies or model output. Current logs hold error type, status, request id and character counts only.
- Keep the server-side ledger merge and the commitment checks. They are the part of the protection that does not depend on the model behaving.
- Keep suggestion chips as "fill the box", not "apply at once": an applied instruction counts as the user's own words.

### Before exposing it publicly

The endpoint is unauthenticated and every call spends money. Per-IP rate limiting alone does not cap spend: Vercel counts per region, and requests can come from many addresses. Use both layers:

1. **A hard provider cap.** Since Phase 3 this is the OpenAI project that holds the deployment's key: give the deployment its own project and key, and set whatever budget limit and alerts the OpenAI account offers for it (check the current OpenAI documentation and account settings; this guide has not verified them). Prepaid credits with auto-reload turned off are a second ceiling. (The Build Day version of this advice described an Anthropic workspace spend limit; it no longer applies.)
2. **A request-rate rule.** One Vercel Firewall rule on the `/api/` path prefix, keyed by IP, for example 10 requests per 60 seconds.

What the application already bounds per request: 40,000 input characters, 8,000 output tokens, one retry, 60-second timeout. The measured cost was about $0.05 per turn with `claude-fable-5-2`; with `gpt-6.1-terra` it is estimated at about $0.02 (upper bound about $0.11 with a retry), not yet measured. The project budget decides the worst case.

The Vercel points were checked against Vercel's public documentation on 15 December 2026, not against the actual account settings, which were not accessible.

## Known limitations

See "Known limitations" and "Deferred" in [HACKATHON.md](../HACKATHON.md). The ones most relevant to a production integration:

- live-tested on one English scenario only;
- commitment checks are English-only pattern matching and can miss or over-flag;
- no streaming, so the user waits 6 to 12 seconds per turn with a status message;
- no rate limiting inside the application;
- the session is lost on reload, by design.

## Smart Dictation (post-hackathon, Phase 2)

Built after the event and separate from the Conversation Studio handover above; it can be integrated later, or not at all. Full description: [SMART_DICTATION.md](SMART_DICTATION.md).

The cleanup response includes `also_removes` for each suggestion (Phase 4C.2); an interface that shows suggestions must show it too, because it names words the user would lose.

**New files (copy as they are):** `backend/dictation.py`, `backend/transcription_provider.py`, `backend/transcript_cleanup.py`, `backend/transcript_safety.py` (Phase 4C), `backend/tests/test_dictation.py`, `backend/tests/test_transcript_safety.py` (reads `docs/dictation-evaluation/phase-4c-cleanup-dataset-v1.json`); `frontend/src/lib/dictation/` (five modules and their tests), `frontend/src/components/dictation/` (four components, CSS, test), `frontend/src/testing/fakeMedia.js`, `frontend/e2e/dictation.spec.js`.

**Edits to existing files:**

| File | Change |
|---|---|
| `backend/server.py` | Import `dictation` and `transcription_provider`; `api_router.include_router(dictation.router)`; a `"transcript"` validation label; close the transcription client on shutdown |
| `backend/openai_structured.py` | Shared with Conversation Studio (above); cleanup passes its own model, effort, token cap, timeout and retry count |
| `backend/tests/conftest.py` | Dictation flags forced off, `OPENAI_BASE_URL` pointed at a closed port |
| `frontend/src/App.js` | `DictationProvider` around the app; a `DictationControl` in the editor and context label rows |
| `frontend/src/components/ConversationStudio.jsx` | Controls for the intention and refinement fields; reset cancels dictation |
| `frontend/e2e/fixtures.js`, `mocks.js`, `serve-build.js` | Default "not available" status route; synthetic dictation data; preview endpoints |

**Endpoints:** `GET /api/dictation/status`, `POST /api/dictation/transcribe` (raw audio body), `POST /api/dictation/cleanup`. Existing endpoints are unchanged. A spent per-process cap returns 429 with `"limit_reached": "transcription"` or `"cleanup"`. The frontend relies on that field to tell a spent cap from a provider rate limit, so keep it if the error handling is adapted.

**Live validation:** Stages A and B (16 Dec 2026) used 10 OpenAI transcriptions and 4 cleanups with Anthropic's `claude-fable-5-2`, about $0.185, with one speaker. See [dictation-evaluation/](dictation-evaluation/README.md). Hinglish with a language hint has not been tested live, and the OpenAI cleanup (`gpt-6-luna`) was checked on 10 transcripts in Phase 3.6 (no meaning changes; no review notes).

**Dependencies:** none added. The installed `openai` 3.69.1 already supports `model="gpt-transcribe"` and the `languages` list.

**Configuration:** live use needs `OPENAI_TRANSCRIPTION_MODEL` and (for cleanup) `OPENAI_DICTATION_CLEANUP_MODEL` set explicitly; there are no defaults or fallbacks. Both use `OPENAI_API_KEY`. Optional per-process caps: `DICTATION_MAX_TRANSCRIPTIONS`, `DICTATION_MAX_CLEANUPS`.

**Security before enabling it anywhere but localhost:** dictation is off by default, and live (paid) requests are refused unless they are local in every respect (loopback peer, no forwarding headers, local `Host`, local `Origin` if present) or `DICTATION_ALLOW_REMOTE=1`; on Vercel no request counts as local. This gate is not authentication. Before setting that flag: authentication, per-user and global rate limits, OpenAI spending limits and alerts, and monitoring. The server bounds upload size (3 MB) but not duration.

## Appendix: Writing Studio reference

Writing Studio is the original WriteWise application, kept as an optional second workspace. Everything in this appendix existed before the hackathon and is unchanged; it was moved here from the README so that the README could focus on Conversation Studio. It uses OpenAI, which since Phase 3 is the only runtime provider for every feature (see [PROVIDER_MIGRATION_OPENAI.md](PROVIDER_MIGRATION_OPENAI.md)); its code and requests were not changed by the migration.

### Configuration

Writing Studio reads these variables in `backend/.env` (the key is shared with the other features):

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-5.6-terra
```

Without `OPENAI_API_KEY`, `POST /api/generate` answers `500` with "LLM API key not configured." and the interface shows that Writing Studio is not available. Since Phase 3 the same key serves Conversation Studio, which then answers `503` ("the OpenAI API key is missing"), and Smart Dictation, which reports itself unavailable. The `openai` package is still installed by `pip install -r requirements.txt`, because the existing application imports it at start-up.

The live tests in `backend/tests/integration/` call a running backend and the real OpenAI API, so they are skipped unless enabled:

```bash
WRITEWISE_LIVE_TESTS=1 REACT_APP_BACKEND_URL=http://127.0.0.1:8001 pytest backend/tests/integration
```

To run only the Prompt mode tests, use `pytest backend/tests/test_prompt_mode.py` (mocked) or add `-s` to the live command with `backend/tests/integration/test_prompt_mode_live.py` to print each fictional golden input and its output for review.

### Environment variables

#### Backend (`/backend/.env`)

| Variable | Description |
|----------|-------------|
| `OPENAI_API_KEY` | Your OpenAI API key. Required for every feature. Used only by the backend and never sent to the browser |
| `OPENAI_MODEL` | Writing Studio model. Optional, defaults to `gpt-5.6-terra` |
| `OPENAI_CONVERSATION_MODEL` | Conversation Studio model. Required, no default (candidate `gpt-6.1-terra`). If the key cannot use the model, requests fail with a configuration error; no other model is substituted |
| `OPENAI_CONVERSATION_REASONING_EFFORT` | Optional: `low` (default), `none`, `medium`, `high`, `xhigh` or `max`, as the model allows |
| `CONVERSATION_STUDIO_MOCK` | Optional, local development only. `1` returns canned responses and calls no AI service |
| `ANTHROPIC_*` | No longer used (Phase 3). Ignored, with a startup warning naming them |
| `CORS_ORIGINS` | Allowed frontend origins (comma-separated), e.g. `http://localhost:3000` |

#### Frontend (`/frontend/.env`)

| Variable | Description |
|----------|-------------|
| `REACT_APP_BACKEND_URL` | Backend API base URL, e.g. `http://localhost:8001`. Do not put any API keys in the frontend `.env`: everything in it is visible in the browser |

`.env` files are git-ignored; only the `.env.example` templates are committed.

### Features

#### 10 Writing Modes

| Mode | What it does |
|------|-------------|
| **Auto** | AI detects your intent and acts on it automatically |
| **Grammar** | Fixes grammar and spelling without changing your voice |
| **Email** | Drafts professional emails and personalized job application emails |
| **Tone** | Changes how the text sounds: Professional, Casual, Friendly, Diplomatic, Formal, Confident, Persuasive, or Empathetic |
| **Rewrite** | Improves how the text is structured and expressed, with an optional goal: Clear & Concise, More Direct, More Polished, More Persuasive, Simplify, or Keep My Style |
| **Paraphrase** | Rewrites with the same meaning in 5 styles: Standard, Fluency, Formal, Simple, Creative |
| **Summarize** | Extracts key points as a short summary or bullet points |
| **Expand / Shorten** | Adds depth or trims text down to what matters |
| **Humanize** | Removes AI-like phrasing and makes text sound naturally written |
| **Prompt** | Turns a rough, natural-language message into a clear, LLM-ready request you can paste into ChatGPT, Claude or Gemini, keeping your meaning. See [Prompt Mode](#prompt-mode) |

#### Smart Features

- **Personalization Panel** — Enter your experience, target role, and skills. The AI uses this to personalize outputs, especially emails and rewrites. Saved in your browser (`localStorage`) only, and opened automatically in Email mode while empty
- **Output Variations** — Generate 3 versions at once: Professional, Confident, and Friendly
- **Why You're a Good Fit** — For job postings, 2-3 bullets that connect background you supplied to the role's requirements. Only shown when you have given your background
- **AI Self-Check** — The AI's own scores for Clarity and Professionalism (1-10), plus Personalization when a profile was given, and one improvement suggestion. Scores the model does not return validly are left out, never filled in
- **Grounded job emails** — The AI only states experience, skills and qualifications you supplied; a job posting's requirements are never presented as your background, and names or placeholders like `[Your Name]` are not invented
- **Facts kept on tone changes** — Numbers, dates, deadlines, request counts and concrete requests are kept when the tone changes
- **Quick Templates** — One-click starters for Job Application, Follow-up Email, Cold Outreach, and Referral Request
- **Regenerate** — Re-run the same request for a fresh output
- **Copy to Clipboard** — One-click copy with fallback support

#### UX Details

- Dynamic placeholders and context hints per mode
- Dynamic loading messages ("Paraphrasing...", "Summarizing...", "Humanizing..."...)
- Button label changes contextually ("Expand" or "Shorten")
- "Try with Example" CTA auto-fills a real job posting and switches to Email mode
- No em dashes or double hyphens in any AI output — enforced at the system prompt level

### Writing mode details

#### Auto Mode
Detects the best mode automatically from your input. Supports detection of: grammar errors, email intent, tone requests, paraphrase needs, summarization, and humanization.

#### Email Mode
If input is a job posting, generates a personalized job application email. If input is rough text, polishes it into a professional email. Always includes a subject line. Uses your experience, target role, and skills for personalization.

#### Paraphrase Styles
- **Standard** — Natural rewrite with varied wording
- **Fluency** — Smooth, easy-to-read version
- **Formal** — Professional and academic register
- **Simple** — Plain language, shorter sentences
- **Creative** — Inventive rewriting with fresh phrasing

#### Summarize Formats
- **Short Summary** — 2 to 3 sentence overview
- **Bullet Points** — 4 to 6 key points

#### Prompt Mode

**Write naturally. Keep your meaning.** Prompt mode transforms a rough, natural-language message into a clear, concise, LLM-ready request while preserving your original intent. You type the way you think, copy the result, paste it into ChatGPT, Claude, Gemini or another assistant, and carry on the conversation. It is not a prompt-engineering tool: the result reads like a clear message from you, not a template.

Example (fictional):

> **You type:** hey i have a python script which works fine when i test it with a csv around 5000 rows but when i use around 500000 rows it becomes really slow and sometimes memory usage goes very high i already tried removing some columns but it didnt make much difference please explain what could be causing this and what should i check first
>
> **WriteWise returns:** I have a Python script that works fine with a CSV of around 5,000 rows, but with around 500,000 rows it becomes very slow and memory usage sometimes gets very high. I already tried removing some columns, but it did not make much difference. Please explain what could be causing this and what I should check first.

Core rule: **clarify and organize, never reinterpret.**
- It fixes grammar, removes filler and repetition, and orders scattered thoughts. Several distinct requests can become a short list; a simple request stays one paragraph.
- It keeps every question, fact, number, date, constraint, decision, exclusion ("don't include pricing"), what you already tried, your uncertainty, references to files, and links.
- Each part stays the same kind of sentence: a statement is never turned into a question or a belief (no added "right?" or "I believe"), and a question stays a question.
- Technically significant tokens are kept exactly as typed, character for character: code, commands, environment variables, file paths, identifiers, package names, versions, config keys and shorthand ("k8s", "gh actions", `kubectl rollout restart deploy/api-gateway`, `MAX_RETRIES=5`, `config.yaml`). They are never expanded or re-cased.
- Ordinary words and obvious brand names get normal proofreading ("antropic" → "Anthropic", "vercel" → "Vercel", "claude code" → "Claude Code", "power bi" → "Power BI"), but an abbreviation is never expanded and a term is never swapped for a more formal one.
- When you correct yourself ("no wait, first..."), only the final version is kept.
- It keeps instructions to the assistant separate from content the assistant should write for someone else.
- It never answers or performs the request, never claims to have opened a link or file, and never adds a persona ("You are an expert..."), template sections, requirements, questions or advice. Long messages are reorganized, not summarized.

How it differs from the other modes: Grammar only fixes errors, and Rewrite or Paraphrase polish text for a human reader. Prompt mode clarifies a request for an AI reader and is stricter about not adding or dropping anything. It has no style options, extra-context field or variations. In Prompt mode, **Try an example** fills the editor with a fictional rough message (a different one each click).

How it works:
- It uses its own instructions (`backend/prompt_mode.py`) with the same OpenAI client, model and error handling as the other modes.
- Links are replaced by placeholders such as `⟦URL_1: docs.example.com⟧` before the text is sent and put back where the model placed them, so every URL comes back byte for byte. The model sees only each link's website, never the path or query.
- If the model drops, repeats or invents a link placeholder, WriteWise asks once more with a correction. If that also fails, it returns an error instead of guessing where a link belongs.
- Wrappers the model sometimes adds (code fences, "Refined prompt:" labels, surrounding quotes) are removed, and an empty result is reported as an error.

Limitations:
- Intent preservation depends on the model. The golden tests (`backend/tests/prompt_mode_cases.py`, all fictional) catch clear failures, but outputs deserve a quick read before you send them.
- Links are validated deterministically (each one present once, none invented), but whether the sentence around a link describes it correctly depends on the model, which sees only the website.
- A message whose links are mishandled twice in a row returns an error; trying again usually works.

#### Secret Redaction (Prompt mode)

Before a Prompt mode request reaches OpenAI, the backend replaces obvious credentials with `[REDACTED SECRET]`:
- OpenAI-style `sk-` keys, AWS access key IDs, GitHub, Google, Slack and Stripe keys, JWTs and `Bearer` tokens
- Private key blocks
- Assignments such as `OPENAI_API_KEY=...` or `password: ...` whose value contains a digit or is 16+ characters long

The UI shows a warning when something was removed. Only the number and kind of secrets are logged, never the values. In this version the other modes are unchanged and do not redact. This is a basic safety net, not a complete secret scanner: unusual formats and secrets written as plain words are not detected, and the generic assignment rule skips text inside URLs so query strings are never altered.

### API: `POST /api/generate`

Generate writing output based on the selected mode.

**Request body:**

```json
{
  "mode": "email",
  "input": "Software Engineer role at TechCorp. Need 3 years React experience.",
  "context": "Friendly and direct tone",
  "experience": "4 years React developer",
  "target_role": "Frontend Engineer",
  "skills": "React, TypeScript, Node.js",
  "variations": false,
  "paraphrase_mode": "standard",
  "summary_type": "short"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `mode` | string | Yes | One of: `auto`, `grammar`, `email`, `tone`, `rewrite`, `paraphrase`, `summarize`, `expand`, `shorten`, `humanize`, `prompt` |
| `input` | string | Yes | The text to process |
| `context` | string | No | Extra instructions (e.g. "Keep it concise for a client email") |
| `experience` | string | No | User's work experience (for personalization) |
| `target_role` | string | No | Job role being targeted |
| `skills` | string | No | Comma-separated skills |
| `variations` | boolean | No | If true, returns 3 variations instead of 1 |
| `paraphrase_mode` | string | No | `standard`, `fluency`, `formal`, `simple`, `creative` |
| `summary_type` | string | No | `short` or `bullets` |
| `tone` | string | No | Tone mode only: `professional`, `casual`, `friendly`, `diplomatic`, `formal`, `confident`, `persuasive`, `empathetic`. If omitted, the tone is taken from `context` (default `professional`) |
| `rewrite_goal` | string | No | Rewrite mode only: `clear_concise`, `more_direct`, `more_polished`, `more_persuasive`, `simplify`, `keep_style`. If omitted, the default rewrite is used |

**Limits:** `input` 12,000 characters, `context` 2,000, `experience` 1,000, `target_role` 300, `skills` 1,000. Longer values are rejected, never truncated.

`paraphrase_mode`, `summary_type`, `tone` and `rewrite_goal` are case-insensitive. A missing or empty value uses the default; any other value not in the lists above is rejected with a 400.

**Response:**

```json
{
  "output": "Subject: Frontend Engineer Application...",
  "variations": null,
  "mode": "email",
  "detected_mode": null,
  "why_good_fit": [
    "4 years of React experience directly matches the job requirement",
    "TypeScript proficiency aligns with their modern frontend stack"
  ],
  "evaluation": {
    "clarity": 9,
    "professionalism": 9,
    "personalization": 8,
    "suggestion": "Consider adding a specific project or achievement to stand out."
  }
}
```

- `why_good_fit` is `null` unless the input is a job posting and the user supplied their own background.
- `evaluation` is `null` if the model did not return valid 1-10 scores. `evaluation.personalization` is `null` when no `experience`, `target_role` or `skills` were sent. `evaluation.suggestion` may be `null`.
- `detected_mode` is `email` or `rewrite` in Auto mode, otherwise `null`.
- `secrets_redacted` (Prompt mode only) is the number of possible secrets (API keys, tokens, passwords) removed from the text before it was sent to OpenAI, or `null` when there were none.
- In `prompt` mode, `context`, `experience`, `target_role`, `skills` and `variations` are ignored, and `variations`, `why_good_fit` and `evaluation` are always `null`.

**Errors** are returned as `{"detail": "<message safe to show the user>"}`; internal error text is only logged on the server.

| Status | When |
|--------|------|
| 400 | Invalid request: empty or too-long text, unknown mode or option, malformed JSON |
| 422 | The result would be too long to generate in full (try shorter text or turn off variations), or the text was refused by the AI service |
| 429 | The OpenAI account is rate limited, or the Vercel Firewall rate limit was hit |
| 500 | The API key or model is not configured correctly, or an unexpected error |
| 502 / 503 / 504 | The AI service failed, could not be reached, or timed out |

Each request to OpenAI is capped at 6,000 output tokens, with a 90 second timeout and one retry.

### API: `GET /api/`

Health check. Returns `{ "message": "WriteWise API" }`.

### Provider migration note

WriteWise was originally generated on the Emergent platform, where the backend called Anthropic's `claude-sonnet-4-5-20250929` through Emergent's `emergentintegrations` wrapper and logged request metadata to MongoDB. The standalone version calls OpenAI directly with the official SDK, keeps the same prompts, request/response shape and output parsing, and stores nothing. The backend asks OpenAI for JSON-mode output so the model's response always parses into the structure the frontend expects. Output wording may differ from the original model.

For the full development history, including the Emergent origins, the legacy artifacts removed and the Git history sanitization, see [PROVENANCE.md](../PROVENANCE.md).

### Earlier roadmap ideas

- [ ] Generation history with saved sessions
- [ ] Word and character count on the textarea
- [ ] Download output as `.txt`
- [ ] LinkedIn message quick template
- [ ] Thank-you note template
- [ ] Export as `.docx`
- [ ] Share output via link

## Deploying to Vercel (deferred)

The application is not deployed. It was demonstrated on localhost. These notes, moved from the README, describe a deployment for later. The findings under "Before exposing it publicly" above apply.

WriteWise Companion deploys as a single Vercel project (a new project, separate from the original WriteWise deployment): the React build is served as static files and the FastAPI app runs as a Python function on the same domain.

```
/          → frontend/build (static React app)
/api/*     → api/index.py → FastAPI app from backend/server.py
```

> **Note:** `vercel.json` was removed from this repository at the end of the event (commit `71b22cd`) because the demonstration ran on localhost only. Step 1 assumes a `vercel.json` like the original repository's: it must be restored or reconciled with the original product's configuration before any deployment.

1. Import the GitHub repository into Vercel and keep the **Root Directory** as the repository root. `vercel.json` sets the install command, build command, output directory and the `/api/*` rewrite, so no build settings need to be changed in the dashboard.
2. Add these **Environment Variables** in the Vercel project settings:
   - `OPENAI_API_KEY`: your OpenAI key (mark it as sensitive). Required for every feature
   - `OPENAI_MODEL`: `gpt-5.6-terra`
   - `OPENAI_CONVERSATION_MODEL`: the model confirmed by the live evaluation (candidate `gpt-6.1-terra`)
   - No `ANTHROPIC_*` variables (since Phase 3)
   - `CORS_ORIGINS`: your deployment URL (the app itself is same-origin and does not need CORS; this only limits other websites)
   - Do **not** set `CONVERSATION_STUDIO_MOCK`
3. Do **not** set `REACT_APP_BACKEND_URL` on Vercel, so the frontend calls `/api` on the same domain.
4. Deploy.

The Python runtime version is pinned by `api/.python-version` (3.12), and the Python function installs only `api/requirements.txt`.

**Function duration.** A Conversation Studio request waits at most 60 seconds for the model and retries once, so the function can run for a little over two minutes in the worst case (Writing Studio: about three). Check that the project's function maximum duration allows this (300 seconds with Fluid Compute, the default on new projects).

### Abuse and cost protection

`/api/generate` and `/api/conversation/turn` are public and every request spends provider credit. The app itself bounds the cost of a single request (input limits, a 40,000-character total for a conversation turn, and output-token caps of 6,000 and 8,000), but it does **not** rate limit: Vercel runs the API on many short-lived instances, so a counter in application memory would not be a real global limit. Use these two platform controls instead:

1. **Vercel Firewall rate limit** (available on Hobby: 1 rate-limit rule per project). In the Vercel dashboard, open the project → **Firewall** → **Configure** → **+ New Rule**:
   - Name: `Limit /api`
   - If: **Request Path** *starts with* `/api/` (one rule covers both endpoints)
   - Then: **Rate Limit**, **Fixed Window**, Time Window `60s`, Request Limit `10`, key **IP**, action **Default (429)**
   - **Save Rule**, then **Review Changes** → **Publish**

   You can start with the **Log** action to see real traffic first. Vercel counts rate limits per region, so a client spread across regions can exceed the limit somewhat. The frontend shows "Too many requests. Please wait a minute and try again." when this rule responds with 429.
2. **Provider spending limits.** Use a dedicated OpenAI project and API key for this deployment, with a budget limit and alerts as the account allows, so a traffic spike cannot run up an unlimited bill. (Before Phase 3 this also needed an Anthropic workspace limit; there is no Anthropic usage now.)

Do not share the production URL publicly until both controls are in place. For a demonstration, a preview deployment behind Vercel Authentication keeps the endpoints private.
