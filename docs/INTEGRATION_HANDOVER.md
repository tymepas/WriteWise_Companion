# Conversation Studio: integration handover

How to bring Conversation Studio, built in this repository on 15 December 2026, into the original WriteWise product after the hackathon. Nothing here has been applied to the original repository (`tymepas/WriteWise_Project`) or its production deployment.

## Start here: do not merge this branch

This repository's history was rewritten before the first push (one credential removed, see [PROVENANCE.md](../PROVENANCE.md)). 28 of its 33 inherited commits have different hashes from the original repository, so `git merge` or a pull request between the two repositories would treat the whole history as new.

Integrate by **content**, not by history:

- copy the new files listed below, and
- re-apply the small edits to existing files by hand (or as a patch made with `git format-patch -1 <feature commit>` and applied with `git am -3` or `git apply -3`).

The file tree at this repository's starting point is byte-identical to the original baseline `0a1f35e`, so the feature patch applies cleanly to that commit. If the original has moved on since, expect conflicts only in the files under "Edits to existing files".

## New files (copy as they are)

| File | Purpose | Depends on |
|---|---|---|
| `backend/anthropic_provider.py` | Anthropic client, configuration, one structured-output call, safe error mapping | `anthropic` SDK |
| `backend/conversation_studio.py` | Endpoint, request and response models, system prompt, ledger merge, commitment checks | `anthropic_provider`, `secret_redaction.redact_secrets`, FastAPI, Pydantic v2 |
| `backend/conversation_mock.py` | Canned responses for local demo mode | `anthropic_provider.ProviderError` |
| `backend/tests/test_conversation_studio.py` | 62 test functions, 125 cases, fake Anthropic client | `backend/tests/conftest.py` edits below |
| `frontend/src/components/ConversationStudio.jsx` | The workspace | see "Frontend dependencies" |
| `frontend/src/components/ConversationStudio.css` | Its styles and the studio switch | design tokens on `.app-root` in `App.css` |
| `docs/live-validation/*.json` | Raw records of the two live test batches | none |
| `frontend/src/theme.css`, `frontend/src/lib/theme.js`, `frontend/src/components/ThemeSwitch.jsx` | Warm light and dark themes with a Light / Dark / System selector | Optional, and separate from Conversation Studio: see "Visual theme" below |

## Edits to existing files

| File | Change | Take it? |
|---|---|---|
| `backend/server.py` | Imports `anthropic_provider` and `conversation_studio`; merges `conversation_studio.FIELD_LABELS` into `FIELD_LABELS`; `api_router.include_router(conversation_studio.router)` before `app.include_router(api_router)`; `await anthropic_provider.close_client()` in the shutdown hook. Eight added lines, nothing removed | Yes |
| `backend/tests/conftest.py` | Sets a fake `ANTHROPIC_API_KEY`, points `ANTHROPIC_BASE_URL` at a closed local port, fixes the model, clears effort and auth token, turns mock mode off | Yes, required for the tests to be safe |
| `api/requirements.txt` | Adds `anthropic>=2.21,<3` | Yes |
| `backend/.env.example` | Anthropic variables | Yes |
| `frontend/src/App.js` | `studio` state and the header switch; both studios rendered inside `<div hidden>` wrappers so neither loses state; `HowItWorks` shown only in Writing Studio; header status text; a clearer toast when the OpenAI key is missing | Yes, but re-apply by hand: this is where a conflict is most likely |
| `frontend/src/components/WritewiseLogo.jsx` | Adds a "Companion" tag to the logo | Product decision: skip it to keep the WriteWise name |
| `frontend/public/index.html` | Title and link-preview text say "WriteWise Companion"; the `og:url` pointing at the original production site was removed | Skip or adapt: the original should keep its own name and URL |
| `README.md` | New introduction, Conversation Studio section, API reference, environment variables | Take the Conversation Studio and API sections; keep the original introduction |
| Legacy cleanup (deleted `frontend/plugins/health-check/`, `design_guidelines.json`, `tests/__init__.py`; trimmed `craco.config.js`, `.gitignore`; one script line removed from `index.html`) | Separate from the feature (first commit) | Optional. None of it is needed for Conversation Studio |

## Endpoint contract

`POST /api/conversation/turn` serves the first draft and every refinement. The full request and response shapes, limits and status codes are in the README under "API Reference". The points that matter for integration:

- **Stateless.** The client sends the whole session each turn: `received_message`, `intent`, `facts`, `constraints`, `current_draft`, `history` (last 10 turns), `instruction`. No database or session store is needed.
- **First turn** has no `instruction`, `current_draft` or `history`. A **refinement** needs both `instruction` and `current_draft`.
- **Unknown fields are rejected** (`extra="forbid"`). Adding a field means changing `ConversationTurnRequest`.
- **Errors** use the existing shape `{"detail": "..."}` and go through the existing validation-error handler in `server.py`, which reads `FIELD_LABELS`.
- `mock: true` in a response means demo mode answered. It must never appear in production.

## Anthropic configuration

| Variable | Required | Notes |
|---|---|---|
| `ANTHROPIC_API_KEY` | Yes | Server only. Read at request time and passed to the SDK explicitly; ambient logins are not used |
| `ANTHROPIC_MODEL` | No | Defaults to `claude-fable-5-2`. Must match `claude-...`; an unavailable model is a configuration error, never a silent substitute |
| `ANTHROPIC_EFFORT` | No | `low` (default), `medium`, `high`, `xhigh`, `max`. Live tests used `low`: 6 to 12 seconds per turn |
| `CONVERSATION_STUDIO_MOCK` | No | `1` for canned responses. Local use only |

Fixed in code (`anthropic_provider.py`): 60-second timeout, one SDK retry, `max_tokens` 8,000 (this covers the model's thinking as well as the answer), structured output through `output_config.format` with a JSON schema, no `temperature` or `thinking` parameter (current models reject or ignore them), no refusal fallback to another model.

Conversation Studio does not import or call OpenAI. Writing Studio does not import or call Anthropic. Each works without the other's key.

## Frontend dependencies

`ConversationStudio.jsx` uses only what the original app already has:

- packages: `react`, `axios`, `sonner`, `lucide-react` (icons `AlertTriangle`, `ArrowRight`, `Check`, `Copy`, `CornerDownLeft`, `FlaskConical`, `Loader2`, `MessageSquareReply`, `Pencil`, `RotateCcw`, `ShieldCheck`, `Sparkles`, `Undo2`);
- components: `@/components/ui/button`, `@/components/CharCount` (`CharCount`, `warnIfPasteTooLong`);
- classes from `App.css`: `heading-1`, `heading-accent`, `subheading`, `editor-card`, `field-label-row`, `input-label`, `controls-row`, `generate-btn` (with `generate-sheen`, `generate-icon`, `generate-arrow`, `is-loading`), `copy-btn`, `spin`, and the header's `site-header` and `ai-status`;
- CSS variables defined on `.app-root`: `--surface`, `--border`, `--border-strong`, `--text`, `--text-2`, `--text-muted`, `--text-subtle`, `--placeholder`, `--violet`, `--indigo`, `--blue`, `--focus`, `--warn`, `--danger`, `--dur-micro`, `--dur-ui`;
- `REACT_APP_BACKEND_URL`, read the same way as in `App.js`;
- the shared `<Toaster>` that `App.js` already renders.

The component takes one optional prop, `onBusyChange(boolean)`, used for the header status. It keeps all session state in React memory and must stay mounted while hidden, or switching studios loses the conversation.

If the original app renames or restyles any class above, Conversation Studio's look changes with it. Nothing else in the app depends on the new CSS file.

## Visual theme

The warm theme is a separate change from Conversation Studio and touches the original app's look, so decide on it separately.

- All colours are CSS variables in `theme.css`, defined on `:root` (light) and `:root[data-theme="dark"]`. `App.css` no longer defines colour tokens on `.app-root`; its hardcoded colours were replaced with the variables. The variable names `--violet`, `--indigo`, `--blue` and `--cyan` were kept so existing rules did not need rewriting, but they now hold terracotta and olive.
- `index.css` holds matching values for the shadcn/Tailwind tokens (`:root` and `.dark`), which style toasts, dialogs and menus.
- `lib/theme.js` sets `data-theme` and the `dark` class on `<html>`. A short inline script in `public/index.html` does the same before first paint.
- **To take Conversation Studio without the new look:** keep the original `App.css` and `index.css`, skip the three theme files, and give `ConversationStudio.css` the token names it now expects (`--primary`, `--on-primary`, `--accent-text`, `--surface-sunken`, `--warn-bg`, `--warn-border`, `--danger-bg`, `--danger-border`, `--info`, `--info-bg`, `--info-border`, `--success`) by defining them on `.app-root` with the original colours.

## Tests and evidence

- `pytest backend/tests`: 347 passed, 78 skipped (the opt-in live OpenAI tests), 0 failed. 222 of the passing cases are the original suite, unchanged.
- The new tests never reach a paid API: fake client, fake key, and a base URL on a closed local port.
- Live validation: 8 requests to `claude-fable-5-2`, $0.42 in total, in two batches. The second went over HTTP to the real endpoint. Summary in [HACKATHON.md](../HACKATHON.md), raw records in [live-validation/](live-validation/).
- There are no live tests for Conversation Studio in the test suite. The two batches were run from one-off scripts that are not in the repository.
- The frontend has no automated tests (as before). It was checked by hand in a browser, desktop and 375 px.

## Possible integration conflicts

1. **History** (see the top of this document).
2. **`App.js`**: the Writing Studio JSX is now wrapped in a `hidden` div and `HowItWorks` is conditional. Any later change to the original `App.js` render tree will conflict here. Re-apply the roughly 40 added lines by hand.
3. **Product name**: this repository says "WriteWise Companion" in the logo, the page title and the README. Decide the name before copying `WritewiseLogo.jsx`, `index.html` or the hero text in `ConversationStudio.jsx`.
4. **Default workspace**: here Conversation Studio opens first (`useState("conversation")` in `App.js`). The original product may prefer Writing Studio as the default.
5. **Dependencies**: `anthropic` 2.x and `openai` 3.x both use `httpx2`. The versions installed and tested together here were `anthropic` 2.21.0, `openai` 3.69.1, `httpx2` 2.18.1, `pydantic` 2.14.4, `fastapi` 0.110.1.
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

1. **A hard provider cap.** Put the deployment's key in its own Anthropic workspace (not the default workspace, which cannot have a spend limit) and set a monthly spend limit on it. Anthropic's documentation describes this limit as enforced: once reached, requests are rejected with HTTP 400 until the next calendar month. An organization-level limit below the tier cap can be set the same way. Prepaid credits with auto-reload turned off are a second ceiling: with no balance, API calls stop.
2. **A request-rate rule.** One Vercel Firewall rule on the `/api/` path prefix, keyed by IP, for example 10 requests per 60 seconds.

What the application already bounds per request: 40,000 input characters, 8,000 output tokens, one retry, 60-second timeout. At the measured cost of about $0.05 per turn, the workspace limit decides the worst case, for example a $20 limit allows roughly 400 turns a month.

These were checked against Vercel's and Anthropic's public documentation on 15 December 2026, not against the actual account settings, which were not accessible.

## Known limitations

See "Known limitations" and "Deferred" in [HACKATHON.md](../HACKATHON.md). The ones most relevant to a production integration:

- live-tested on one English scenario only;
- commitment checks are English-only pattern matching and can miss or over-flag;
- no streaming, so the user waits 6 to 12 seconds per turn with a status message;
- no rate limiting inside the application;
- the session is lost on reload, by design.
