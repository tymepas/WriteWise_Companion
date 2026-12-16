# WriteWise Companion

**Reply to any message with confidence, and promise only what you mean.**

WriteWise Companion helps you answer a message you received. Paste the message, say what you want in your own words, and **Conversation Studio** works out what the sender is asking, drafts your reply, and lets you refine it by talking to it, while keeping your facts and your limits intact.

Conversation Studio was built with **Claude Code** at the **Claude Fable 5.2 Build Day** in New Delhi on 15 December 2026, where it ran on **Claude Fable 5.2** through the **Anthropic API**.

> **Post-event change (Phase 3, December 2026):** the application now uses **OpenAI as its only runtime AI provider**. Conversation Studio, Writing Studio and Smart Dictation all use one server-side `OPENAI_API_KEY`; no Anthropic key or SDK is needed. The migration is implemented, mock-tested and checked in one small capped live batch (20 requests on 16 Dec 2026: no failures, about $0.017; one fictional scenario, so not a reliability measurement). The Build Day results below were obtained with Claude. Details: [docs/PROVIDER_MIGRATION_OPENAI.md](docs/PROVIDER_MIGRATION_OPENAI.md). Claude Code and OpenCode remain development tools, not runtime dependencies.

**What was built at the event:** Conversation Studio (backend, frontend, tests), the Anthropic integration, and the warm light and dark themes. They were added to an existing application, WriteWise, whose writing tools remain available as an optional second workspace. [HACKATHON.md](HACKATHON.md) lists exactly what is new and what was inherited, and [PROVENANCE.md](PROVENANCE.md) records where the inherited code came from.

---

## What it does

| | |
|---|---|
| **Message understanding** | Shows the sender's concerns, what they are asking for, their deadlines, and what is unclear |
| **Contextual reply** | Drafts a reply from the received message and your own notes, ready to copy |
| **Multi-turn refinement** | "Make it shorter", "Make it more diplomatic", "Do not mention the incidence rate": each instruction changes what you asked for and keeps the rest |
| **Facts and constraints ledger** | A visible record of the facts you gave, your constraints, and what the sender stated. A fact counts as yours when you state it, not when you repeat or quote it. It changes only when you say so |
| **Commitment warnings** | Flags promises, deadlines, money or completed actions in the reply that your own words do not support. A sender's deadline is never treated as your commitment |
| **Themes** | Warm editorial design with Light (default), Dark and System themes, on desktop and mobile |

Nothing is sent on your behalf and WriteWise stores nothing: you copy the reply and send it yourself. Your text is processed by the AI provider (OpenAI), under its own data policies.

## How it works

```
 Browser (React)                        FastAPI backend                          OpenAI Responses API
┌──────────────────────┐   POST /api/   ┌──────────────────────────────┐        ┌───────────────────┐
│ Conversation Studio  │  conversation/ │ conversation_studio.py       │        │                   │
│                      │ ────turn─────▶ │  validate, redact secrets    │ ─────▶ │  configured model │
│ session kept in      │                │  build the session document  │        │  strict JSON      │
│ memory, re-sent      │ ◀───────────── │ openai_structured.py         │ ◀───── │  schema, no store │
│ every turn           │  reply,        │  merge the ledger            │        │                   │
│                      │  understanding,│  check commitments           │        │                   │
└──────────────────────┘  ledger,       └──────────────────────────────┘        └───────────────────┘
                          warnings
```

- **Stateless backend, no database.** The browser holds the session and sends it with every turn. A reload clears it.
- **Your words travel with every turn**: the original message, your intention and your recent instructions are sent verbatim, so the model never works from a summary alone.
- **The model's answer is checked before you see it.** The server merges the ledger and scans the reply for unsupported commitments, independently of the model.

---

## Conversation Studio

1. Paste the **message you received** and write **what you want to say** (rough notes are fine). "Load example" fills in a fictional scenario.
2. **Generate response.** You get:
   - **Message understanding**: the sender's concerns, what they ask for, deadlines, and what is unclear.
   - **Suggested response**: the reply, with a Copy button.
   - **Check before sending**: warnings, kept apart from the reply.
   - **Context ledger**: the facts you gave, your constraints, and what the sender stated.
3. **Refine by talking**: "Make it shorter", "Do not mention the incidence rate", "Add that we will share another update tomorrow". Each change keeps your facts and constraints unless you change them. The last change can be undone.
4. **Copy** the reply and send it yourself. Nothing is sent for you.

### How context is kept

- The backend is stateless. The browser holds the session in memory and sends it with every turn: the original message, your original intention, the ledger, the current draft and the last 10 instructions. Nothing is stored, and a reload clears it.
- The model always sees your own words, not only a summary of them.
- The **ledger is merged on the server**. A fact or constraint you had can only change when your instruction supports the change, and the change is shown under "Changed in the last turn". An item the model leaves out without declaring it is put back. A sender's figure is never relabelled as something you said.

### Commitment protection

The model is instructed not to invent guarantees, deadlines, follow-ups, money, approvals or completed actions, and to phrase what you ask for as a request. A sender's deadline is not treated as your commitment. On top of that, the server scans every reply for promise-like sentences ("we will...", "I can confirm...", "has been approved", refunds and discounts, new numbers, placeholders) and flags those your own words do not support.

These checks are heuristics. They reduce the risk; they do not remove it. **Always read the reply before you send it.**

### Privacy and security

- Conversations are not stored and not logged. Logs hold error types and character counts, never message text.
- Text that looks like an API key, password or token is replaced before it is sent to the AI service (the same redaction used by Prompt mode).
- The received message is treated as untrusted content: it is passed to the model as data inside a JSON document, and the model is told not to follow instructions inside it. This lowers the risk of prompt injection but cannot rule it out.
- API keys stay on the server. The client cannot choose the model, the prompt or any provider setting.

---

## Verified results

| | |
|---|---|
| Automated tests | **347 passed, 0 failed** (78 opt-in live tests for the optional Writing Studio are skipped by default). 125 of the passing cases are new and cover Conversation Studio; 222 are the inherited suite, unchanged |
| Live validation with Claude | **8 controlled requests** to `claude-fable-5-2`, all successful, about **$0.42** in total. 6 to 12 seconds per turn |
| What the live runs confirmed | Facts and constraints kept across turns, the sender's Friday deadline never confirmed, the Monday extension always phrased as a request, no false commitment warning |
| Interface | Responsive on desktop and at 375 px; Light, Dark and System themes; the text colour pairs measured meet WCAG AA |
| Demonstration | Runs on localhost against the real model, with a clearly labelled no-cost demo mode as a fallback |

The test scenario is fictional. Details, the defects found during live testing and how they were fixed are in [HACKATHON.md](HACKATHON.md); the raw records are in [docs/live-validation/](docs/live-validation/).

---

## Quick start (localhost)

You need Node.js 20 or later (the event build used Node 20; post-event checks used Node 24), Python 3.10 or later (tested with 3.12) and an **OpenAI API key**. There is no database and no login. (At the Build Day this step needed an Anthropic key; see the post-event note above.)

### 1. Clone

```bash
git clone https://github.com/tymepas/WriteWise_Companion.git
cd WriteWise_Companion
```

### 2. Backend

The virtual environment lives at the repository root (`.venv`), which is where the commands in this README and in [HACKATHON.md](HACKATHON.md) expect it.

```bash
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r backend/requirements.txt
```

Create `backend/.env`:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_CONVERSATION_MODEL=gpt-6.1-terra
CORS_ORIGINS=http://localhost:3000
```

Start it from the repository root:

```bash
uvicorn --app-dir backend server:app --host 127.0.0.1 --port 8001
```

`http://localhost:8001/api/` should return `{"message": "WriteWise API"}`.

| Variable | |
|---|---|
| `OPENAI_API_KEY` | Required. One key for every feature. Stays on the server and is never sent to the browser |
| `OPENAI_CONVERSATION_MODEL` | Required for Conversation Studio; there is no default. `gpt-6.1-terra` is the recommended model (checked in the Phase 3.6 live batch). If your key cannot use the model, requests fail with a configuration error; no other model is substituted, and it never falls back to Writing Studio's `OPENAI_MODEL` |
| `OPENAI_CONVERSATION_REASONING_EFFORT` | Optional: `low` (default), `none`, `medium`, `high`, `xhigh` or `max`, if the model supports it (`gpt-6.2-sol` rejects `none`). Higher is slower and costs more |
| `CORS_ORIGINS` | The frontend's address, so the browser may call the backend |

Old `ANTHROPIC_*` variables are ignored. The server logs their names (never their values) at startup, so you can remove them.

### 3. Frontend

In a second terminal:

```bash
cd frontend
npm install
```

Point the frontend at the backend, either in `frontend/.env`:

```env
REACT_APP_BACKEND_URL=http://localhost:8001
```

or for one session only (PowerShell: `$env:REACT_APP_BACKEND_URL="http://localhost:8001"`). Without it the frontend calls `/api` on its own origin, which only works when both are served from one domain. Then:

```bash
npm start
```

### 4. Try it

Open `http://localhost:3000` and select **Conversation Studio** in the header (Writing Studio opens first). Choose **Load example**, then **Generate response**, and refine the reply with:

1. `Make it shorter`
2. `Make it more diplomatic`
3. `Do not mention the incidence rate`
4. `Add that we will share another update tomorrow`

Watch the context ledger: your facts and constraints stay in place, and each change you ask for is recorded. A turn takes about 6 to 12 seconds and costs about $0.05.

### Demo mode (no key, no cost)

To try the interface without an API key, start the backend with `CONVERSATION_STUDIO_MOCK=1`. It returns canned responses for the built-in example, calls no AI service, and marks every reply with a visible **Demo data** badge. It is for local use only.

### Tests

Backend, with the virtual environment active, from the repository root:

```bash
pytest backend/tests
pytest evaluation        # the evaluation framework
```

The tests use fake provider clients and a closed local port, so they make no network calls and cost nothing.

Frontend, from `frontend/` (added after the event; see [docs/FRONTEND_TESTING.md](docs/FRONTEND_TESTING.md)):

```bash
npm run test:unit      # unit and component tests (Jest, React Testing Library); `npm test` watches
npm run test:e2e       # builds, then runs the browser tests (Playwright) with every /api call mocked
npm run test:integrated # both features together: the build against the real backend with fake providers (needs the Python environment)
```

None of them needs an API key, and none can reach an AI provider.

---

## API

### `POST /api/conversation/turn`

Conversation Studio. The same endpoint serves the first draft and every refinement.

**First turn**

```json
{
  "received_message": "Please confirm whether you can complete the remaining 150 interviews by Friday.",
  "intent": "We completed 70 interviews today. I don't want to commit to Friday. Request an extension until Monday."
}
```

**Refinement** (the client sends back the ledger it was given, the current draft and the earlier instructions)

```json
{
  "received_message": "...",
  "intent": "...",
  "facts": [{ "text": "We completed 70 interviews today", "source": "user" }],
  "constraints": ["Do not commit to Friday"],
  "current_draft": "Thank you for raising this...",
  "history": [{ "instruction": "Make it shorter", "reply": "..." }],
  "instruction": "Make it more diplomatic"
}
```

| Field | Limit |
|-------|-------|
| `received_message` | 8,000 characters, required |
| `intent` | 2,000 characters, required |
| `instruction` | 1,000 characters; requires `current_draft` |
| `current_draft` | 8,000 characters |
| `facts`, `constraints` | 30 items each, 400 characters per item; a fact's `source` is `user` or `sender` |
| `history` | 10 turns; drafts are forwarded to the model for the 3 most recent |
| `earlier_instructions` | Optional: 40 older instructions, 12,000 characters. Used only to check what the user agreed to; never sent to the model. `earlier_instructions_omitted` says that even older ones were left out |
| `suggested_text` | Optional, also on `history` items: the AI suggestion an instruction started from, even if it was edited since. Such text can change style but cannot authorise a commitment |
| Whole request | 40,000 characters |

Unknown fields are rejected, so a client cannot send a system prompt, a model name or other provider settings.

**Response**

```json
{
  "turn_type": "initial",
  "understanding": {
    "summary": "...",
    "sender_concerns": ["..."],
    "requested_actions": ["..."],
    "deadlines": ["..."],
    "uncertainties": ["..."]
  },
  "reply": "The reply text, ready to copy",
  "commentary": "What was written or changed",
  "clarifying_question": null,
  "facts": [{ "text": "...", "source": "user" }],
  "constraints": ["..."],
  "constraint_kinds": ["content"],
  "ledger_changes": [{ "action": "added", "kind": "constraint", "before": "", "after": "..." }],
  "warnings": [{ "message": "...", "source": "check" }],
  "suggestions": ["Make it shorter"],
  "secrets_redacted": null,
  "mock": false
}
```

`understanding` is returned on the first turn only. `constraint_kinds` has one entry per constraint, in the same order: `content`, `commitment`, `tone`, `length` or `format`. A warning's `source` is `check` (found by the server's own checks) or `model` (raised by the AI). `mock` is `true` only in local demo mode.

Errors use the same shape as `/api/generate` (`{"detail": "..."}`) with safe messages: `400` invalid request, `422` refused or cut-off response, `429` rate limited, `500` invalid configuration or credentials rejected, `503` key or model not configured, `502`/`503`/`504` provider problems. A failure is never answered by another provider, another model or with demo data.

---

## Tech stack

| Layer | Technology |
|---|---|
| AI | OpenAI only, through the official `openai` Python SDK: the Responses API with strict Structured Outputs for Conversation Studio and transcript cleanup, JSON mode for Writing Studio, and audio transcription for dictation. (At the Build Day: Claude Fable 5.2 through the Anthropic Messages API.) |
| Backend | FastAPI, Python, Pydantic |
| Frontend | React 18 (Create React App with CRACO), Tailwind CSS, shadcn/ui, Lucide icons |
| Themes | CSS variables on `:root` (colours in `theme.css`, motion in `App.css`), with Light, Dark and System options. Only the theme choice is saved in the browser |
| Storage | None. Requests are stateless and nothing is persisted |
| Built with | Claude Code |

## Project structure

```
writewise/
├── .venv/                 # Local Python virtual environment (not committed)
├── api/
│   ├── index.py           # Serverless entrypoint kept for a later deployment; re-exports the FastAPI app
│   └── requirements.txt   # Runtime Python dependencies (also installed by backend/requirements.txt)
├── backend/
│   ├── server.py          # FastAPI app; registers Conversation Studio and holds the existing Writing Studio endpoint
│   ├── conversation_studio.py # Conversation Studio: /api/conversation/turn, prompt, ledger merge, commitment checks
│   ├── conversation_instructions.py # Lasting instructions (length, tone, content), who may change the ledger, length notes
│   ├── conversation_authority.py  # Whether the user's own words authorise a commitment
│   ├── conversation_commitments.py # Which parts of a reply commit the user, directly or indirectly
│   ├── conversation_facts.py  # Whether a ledger fact comes from the user, the sender or nobody (unconfirmed)
│   ├── openai_structured.py   # OpenAI client for structured calls (Conversation, cleanup): strict schema, safe errors
│   ├── conversation_mock.py   # Canned responses for local demo mode (CONVERSATION_STUDIO_MOCK=1)
│   ├── transcript_safety.py  # Keeps dictation cleanup from changing what was said; places suggested corrections
│   ├── prompt_mode.py     # Prompt mode: its own instructions, URL protection, output cleanup
│   ├── secret_redaction.py # Removes obvious API keys, tokens and passwords before any AI call
│   ├── requirements.txt   # Runtime deps (via api/requirements.txt) + uvicorn and test tools
│   ├── tests/             # Mocked tests for both studios; tests/integration/ holds opt-in live tests for Writing Studio
│   ├── .env.example       # Template for backend/.env
│   └── .env               # OPENAI_API_KEY, model settings, CORS_ORIGINS (not committed)
│
├── frontend/
│   ├── src/
│   │   ├── App.js                        # App shell, shared header, studio switch, Writing Studio state and mode logic
│   │   ├── App.css                       # Layout and component styles, shared header layout, motion tokens (:root)
│   │   ├── theme.css                     # Colour tokens on :root: warm light theme (default) and dark theme
│   │   ├── index.css                     # Tailwind base and the matching shadcn/ui tokens
│   │   ├── lib/theme.js                  # Light / Dark / System preference (only the choice is stored)
│   │   ├── setupTests.js, *.test.js      # Unit and component tests (Jest via craco test)
│   │   └── components/
│   │       ├── ConversationStudio.jsx    # Conversation Studio workspace (session kept in memory)
│   │       ├── ConversationStudio.css    # Its styles and the studio switch
│   │       ├── ThemeSwitch.jsx           # Light / Dark / System selector in the header
│   │       ├── HowItWorks.jsx/.css       # Workflow guide shown in each studio until something is generated
│   │       ├── ModeNav.jsx               # Writing mode tabs
│   │       ├── QuickTemplates.jsx        # 4 quick-start template chips
│   │       ├── PersonalizationPanel.jsx  # Collapsible experience/role/skills inputs
│   │       ├── TabOptions.jsx            # Mode-specific sub-options (pills)
│   │       ├── OutputSection.jsx         # Output cards, scores, why-good-fit
│   │       └── ui/                       # shadcn/ui primitives
│   ├── e2e/                              # Browser tests (Playwright) with mocked /api responses
│   ├── e2e-integrated/                   # Browser tests against the real backend with fake providers
│   ├── playwright.config.js
│   ├── public/
│   │   └── images/bg-texture.png         # Background texture
│   ├── package.json
│   ├── package-lock.json
│   ├── .env.example       # Template for frontend/.env
│   └── .env               # Optional: REACT_APP_BACKEND_URL (not committed)
│
├── docs/
│   ├── INTEGRATION_HANDOVER.md  # How to bring Conversation Studio into the original WriteWise
│   ├── FRONTEND_TESTING.md      # Frontend test layers and how to run them
│   ├── SMART_DICTATION_NOTES.md # Integration notes for the planned Smart Dictation (not built)
│   └── live-validation/         # Raw records of the live model test batches (synthetic data)
├── memory/PRD.md          # Product requirements
├── HACKATHON.md           # What was built on the Build Day, test evidence, local demo steps
├── PROVENANCE.md          # Where the inherited code came from
└── README.md
```

---

## Writing Studio (existing, optional)

The header also has **Writing Studio**, the original WriteWise application: ten writing modes such as Grammar, Email, Rewrite and Summarize. It existed before the event. Its behaviour, prompts and API are unchanged; its colours follow the shared warm theme.

After the event, Writing Studio became the workspace that opens by default and the first option in the header; Conversation Studio is the second. At the event, Conversation Studio opened first. The studio choice is not stored, and switching keeps the text in both. Both studios share one workspace width and margins (up to 1840px). Each studio shows a short workflow guide until something has been generated.

Writing Studio has always used OpenAI. Since Phase 3 it shares `OPENAI_API_KEY` with the other features, but keeps its own client and its own model setting (`OPENAI_MODEL`); its requests are unchanged by the migration. Its configuration, API and mode reference are in the [integration handover](docs/INTEGRATION_HANDOVER.md#appendix-writing-studio-reference).

---

## Smart Dictation (post-hackathon)

Built after the event (Phase 2), not part of the Build Day submission. Speak instead of typing in Writing Studio's main editor and additional context, and in Conversation Studio's intention and refinement fields.

Click the microphone, record (up to 90 seconds), stop, and choose **Transcribe**. The recording goes to OpenAI's `gpt-transcribe` only then. You always review and can edit the transcript before it goes into the field; it is inserted at your cursor, never truncated, and never submitted. Optional **Clean up transcript** asks OpenAI for a tidier version (Claude until Phase 3) and shows both. The cleaned version changes only filler sounds, stutters, punctuation and capitals; a correction that could change the meaning is a suggestion that you accept or reject one by one, and it names other words it would remove (Phase 4C). Possible spoken self-corrections ("seventy, actually seventy-five") are pointed out, and in Conversation Studio must be confirmed before use.

It is off by default. To try it without any provider or cost:

```bash
# backend (PowerShell: $env:DICTATION_ENABLED="1"; ...)
DICTATION_ENABLED=1 DICTATION_MOCK=1 DICTATION_CLEANUP_ENABLED=1 uvicorn --app-dir backend server:app --host 127.0.0.1 --port 8001
# or the frontend-only preview: npm run build && npm run preview:mock  (http://127.0.0.1:4180)
```

Live dictation uses the existing `OPENAI_API_KEY` for both transcription and cleanup, requires `OPENAI_TRANSCRIPTION_MODEL` (and `OPENAI_DICTATION_CLEANUP_MODEL` for cleanup) to be set explicitly, and answers only local requests. Status: a locally validated development MVP, **not** production-ready. Automated tests use mocks and a fake microphone. A small live validation (Stages A and B, 16 Dec 2026: one speaker, one microphone and one browser, 10 OpenAI transcriptions and 4 cleanups with Anthropic's `claude-fable-5-2`, about $0.185; the OpenAI cleanup was then checked on 10 of those and synthetic transcripts in Phase 3.6: no meaning changes, better readability, but no review notes; the Phase 4C cleanup was checked with 24 more text-only requests: 17 passes, 7 conditional passes, no failures, with review notes still below target) is recorded in [docs/dictation-evaluation/](docs/dictation-evaluation/). Hindi and Hinglish evidence is limited, language hints were not tested live, and physical mobile testing is pending. Details, configuration and limits: [docs/SMART_DICTATION.md](docs/SMART_DICTATION.md).

---

## Status and roadmap

- **Demonstration:** localhost. The steps are in [HACKATHON.md](HACKATHON.md#local-demonstration).
- **Deployment:** deferred. The application is not deployed. `vercel.json` was removed at the end of the event (commit `71b22cd`) because the demonstration ran on localhost only; a deployment configuration will be reconciled with the original product's during integration. Notes for a later Vercel deployment are in the [integration handover](docs/INTEGRATION_HANDOVER.md#deploying-to-vercel-deferred).
- **Next:** Conversation Studio will be integrated into the original WriteWise product after the event. [docs/INTEGRATION_HANDOVER.md](docs/INTEGRATION_HANDOVER.md) describes how.
- **OpenAI-only runtime (post-hackathon, Phase 3):** Conversation Studio and transcript cleanup moved from Anthropic to OpenAI; the Anthropic SDK was removed. Implemented, mock-tested and checked in a capped live batch (20 requests, no failures; cleanup review notes are weaker than Claude's). See [docs/PROVIDER_MIGRATION_OPENAI.md](docs/PROVIDER_MIGRATION_OPENAI.md).
- **Smart Dictation (post-hackathon, Phase 2, local only):** a record-and-transcribe MVP in four fields, built after the event on this branch. It is off by default, has been tested with mocks and a fake browser microphone plus a small live validation with one speaker (Stages A and B), is not production-ready, and live use is limited to the local machine. See [Smart Dictation](#smart-dictation-post-hackathon) below.

- **Phase 4 (post-hackathon): communication reliability.** Only the user's own words authorise a commitment; direct and indirect promises are flagged; facts that neither person stated are listed as unconfirmed; dictation corrections are approved one by one. Evaluated in small capped batches; conditional acceptance recommended; **not production-ready**. See [docs/PHASE_4_FINAL_RELIABILITY.md](docs/PHASE_4_FINAL_RELIABILITY.md).
- **Phase 5 (post-hackathon): evaluation.** A framework that runs the real application with scripted or recorded answers and cannot reach a provider unless the owner has approved a batch. The free part is done; how well the models write still needs an approved live run and a person.

Known limitations are listed in [HACKATHON.md](HACKATHON.md#known-limitations). The most important one: the reply is a draft, and the commitment checks are heuristics. **Always read the reply before you send it.**

## Documentation

| | |
|---|---|
| [HACKATHON.md](HACKATHON.md) | What was built at the event and what was inherited, test and live-validation evidence, the demo steps, limitations |
| [PROVENANCE.md](PROVENANCE.md) | Where the inherited code came from and how the repository history was prepared |
| [docs/INTEGRATION_HANDOVER.md](docs/INTEGRATION_HANDOVER.md) | Integration into the original product, security requirements, and the Writing Studio reference |
| [docs/live-validation/](docs/live-validation/) | Raw records of the live test batches (synthetic data) |
| [docs/SMART_DICTATION.md](docs/SMART_DICTATION.md) | Smart Dictation (post-hackathon): architecture, API, configuration, privacy, limits |
| [docs/dictation-evaluation/](docs/dictation-evaluation/) | Synthetic scenarios, the live validation plan, Stage A and B results, and the Phase 4C cleanup dataset and results |
| [docs/PHASE_4C_DICTATION_CORRECTIONS.md](docs/PHASE_4C_DICTATION_CORRECTIONS.md) | Transcript cleanup safeguards and suggested corrections: how they work, live results, limits |
| [docs/PHASE_4_CONVERSATION_QUALITY.md](docs/PHASE_4_CONVERSATION_QUALITY.md) | Conversation Studio: lasting instructions, who can authorise a commitment, live results (Phase 4A and 4B) |
| [docs/PHASE_4_FINAL_RELIABILITY.md](docs/PHASE_4_FINAL_RELIABILITY.md) | Phase 4D to 4F: indirect commitments, unconfirmed facts, the integrated evaluation, Phase 4 acceptance and limits |
| [evaluation/README.md](evaluation/README.md) | Evaluation framework: commands. Design, datasets and protocol are linked there |
| [docs/PHASE_5_EVALUATION_REPORT.md](docs/PHASE_5_EVALUATION_REPORT.md) | Phase 5 results, known defects, what is not measured yet |
| [docs/FRONTEND_TESTING.md](docs/FRONTEND_TESTING.md) | Frontend unit, component and browser tests (post-hackathon) |
| [docs/PROVIDER_MIGRATION_OPENAI.md](docs/PROVIDER_MIGRATION_OPENAI.md) | OpenAI-only runtime: implementation, live evaluation and open quality findings (post-hackathon) |
| [docs/DEVELOPMENT_HANDOVER.md](docs/DEVELOPMENT_HANDOVER.md) | Current state, decisions, guardrails and the Phase 5 handover for the next development session |

## License

MIT
