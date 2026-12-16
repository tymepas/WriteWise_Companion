# WriteWise Companion — Product Requirements

Last updated: 15 December 2026 (Claude Fable 5.2 Build Day, New Delhi).

## Problem Statement
People often have to answer a message that asks them for something: a confirmation, a deadline, a commitment. Writing a good reply means understanding what the sender wants, saying what you actually intend, and not promising more than you mean. General chat assistants lose track of the user's facts and limits as a draft is revised, and can turn a sender's request into the user's promise.

WriteWise Companion is a contextual communication companion, not a general-purpose chatbot. Its flagship workspace, **Conversation Studio**, reads a received message, drafts the reply the user intends, and keeps the user's facts and constraints intact while the reply is refined in conversation.

It is built on **WriteWise**, an AI writing platform for professionals and job seekers (grammar, paraphrase, summarize, humanize, email generation, tone rewriting). That application remains available as the **Writing Studio** workspace, with its behaviour, prompts and provider unchanged and its look moved onto the shared warm theme.

## Product Structure

| Workspace | Status | AI provider |
|-----------|--------|-------------|
| Writing Studio (default since the post-hackathon work; first in the header) | Existing WriteWise application; business logic unchanged, visual theme updated | OpenAI API |
| Conversation Studio (the default during the event; second in the header) | Built 15 Dec 2026 | Claude Fable 5.2 via the Anthropic API |

Every visit opens Writing Studio; the studio choice is not stored. Switching studios keeps the text in both.

Each workspace works without the other's credentials. Conversation Studio needs only `ANTHROPIC_API_KEY`.

## Architecture
- **Frontend**: React 18, CRA 5 + CRACO, Tailwind CSS, Shadcn UI, Lucide React
- **Backend**: FastAPI, Python (stateless)
- **AI, Conversation Studio**: Anthropic Messages API via the official `anthropic` SDK, structured (JSON schema) output (`ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL` default `claude-fable-5-2`, `ANTHROPIC_EFFORT` default `low`)
- **AI, Writing Studio**: OpenAI Responses API via the official `openai` SDK (`OPENAI_API_KEY`, `OPENAI_MODEL`, default `gpt-5.6-terra`)
- **Provider direction (decided 16 Dec 2026, not implemented)**: production will use OpenAI as its only runtime provider (Writing, Conversation, transcription, cleanup). Claude and OpenCode are development tools only. Assessment: `docs/PROVIDER_MIGRATION_OPENAI.md`
- **Database**: None (the Emergent version logged per-request metadata to MongoDB; removed Sep 2026)
- **Session state**: Conversation Studio keeps the session in browser memory and re-sends it every turn; nothing is stored
- **Hosting**: Standalone and self-hosted; no Emergent dependencies (migrated Sep 2026)

## Conversation Studio (built 15 Dec 2026)

### Core workflow
Received message → user intention → message understanding → suggested reply → refinement by instruction → copy. The user sends the reply themselves; nothing is sent automatically.

### Functionality
- **Inputs**: the message received and what the user wants to say (rough notes). A built-in fictional example can be loaded.
- **Message understanding**: summary, sender's concerns, requested actions, deadlines (with who set them), and what is unclear or assumed.
- **Suggested reply**: plain text, ready to copy, with a short note on what was written or changed and an optional clarifying question.
- **Multi-turn refinement**: natural-language instructions ("Make it shorter", "Do not mention the incidence rate"). Each one changes what was asked and keeps the rest. Earlier instructions stay in force unless the user overrides them. The last change can be undone; the conversation can be reset.
- **Facts and constraints ledger**: facts from the user, facts stated by the sender (kept apart), and the user's constraints. Shown next to the reply.
- **Commitment warnings**: automatic checks flag promises, deadlines, money, approvals, completed actions, new numbers and placeholders in the reply that the user's own words do not support. Notes from the AI are shown separately and more quietly.
- **Suggestions**: up to three next instructions, limited to style, length and emphasis. Choosing one fills the instruction box; it is never applied without the user.

### Requirements that must hold
- A sender's request or deadline is never treated as the user's commitment. Something the user asks for is written as a request, not a promise.
- The ledger is merged on the server. A fact or constraint changes only through a change the model declares in response to an instruction, and the change is shown to the user. Items dropped without a declared change are restored. A figure only the sender gave is never labelled a user fact.
- The user's original message, original intention and recent instructions are sent to the model verbatim each turn. A model-written summary is never the only source of facts.
- Received messages are untrusted: passed to the model as data, with instructions inside them ignored. Clients cannot supply prompts, models or provider settings.
- Obvious secrets are redacted before any AI call. Conversations are not stored and not logged.
- No silent fallback: a provider failure is reported as a failure, never answered by another provider, another model or demo data.
- The checks are heuristics. The user must review the reply before sending.

### API
`POST /api/conversation/turn` serves the first draft and every refinement. Limits: message 8,000 characters, intention 2,000, instruction 1,000, 30 ledger items per list, 10 history turns, 40,000 characters in total. Output is capped at 8,000 tokens, with a 60-second timeout and one retry.

### Demo mode
`CONVERSATION_STUDIO_MOCK=1` returns canned responses for the example, calls no AI service, and labels every reply "Demo data". Local use only; off by default.

## Themes (built 15 Dec 2026)
- Warm editorial visual identity across both workspaces; the earlier purple-on-black look is retired.
- Light (default for first-time visitors), Dark and System options in the header.
- Only the theme choice is saved in the browser (`writewise.theme`). No conversation or message content is persisted. (Writing Studio's optional personalization profile, an inherited feature, is also kept in this browser.)
- Colour tokens are on `:root` in `frontend/src/theme.css`; motion tokens are on `:root` in `App.css`.
- The text colour pairs that were measured meet WCAG AA in both themes. Since the post-hackathon work, `src/theme-contrast.test.js` checks the token pairs automatically. This is not a full WCAG audit.

## Writing Modes (FROZEN — do not modify prompts)

| Mode | Behavior |
|------|----------|
| Auto | Intent-based routing. Smart rewrite by default. Routes to email if input is job-related or email-like. |
| Grammar | Fixes errors, smooths awkward phrasing. Preserves meaning and tone. |
| Email | Professional email with Subject line. Structured: opening, body, close. Natural not templated. |
| Tone | Rewrites in specified tone. Matches register of original. |
| Rewrite | Tightens clarity and flow. Removes redundancy. Does not add ideas. |
| Paraphrase | 5 styles: Standard, Fluency, Formal, Simple, Creative. Same meaning, different shape. |
| Summarize | Short (2-3 sentences) or Bullet Points (4-6 bullets). |
| Expand | Adds useful context and detail. No filler. |
| Shorten | Cuts to core message. Preserves tone and intent. |
| Humanize | Matches original register. Professional stays professional. Casual becomes conversational. |
| Prompt | (Oct 2026) Turns a rough natural-language message into a clear, LLM-ready request, preserving intent. Clarify and organize, never reinterpret. Own instructions in backend/prompt_mode.py; URLs masked, validated and restored; secrets redacted. |

## AI Prompt Status: FROZEN (Apr 2026)
- SYSTEM_MESSAGE: tone-matching, directness, no em dashes, intent preservation
- All 10 mode prompts: finalized and stable
- Global rules: intent protection, tone-context matching, no meta-commentary
- Do not modify prompts without explicit user approval
- Applies to Writing Studio. Conversation Studio has its own system prompt in `backend/conversation_studio.py`, live-validated on 15 Dec 2026; change it only with a live re-test.

## Key Features (Writing Studio)
- Personalization Panel (Experience, Target Role, Skills)
- Output Variations (3 versions: Professional, Confident, Friendly)
- Why You're a Good Fit bullets (email + job post)
- Output Evaluation scores (Clarity, Professionalism, Personalization) + suggestion
- Quick Templates: Job Application, Follow-up Email, Cold Outreach, Referral Request
- Regenerate button
- Copy to clipboard (with fallback)
- WriteWise SVG logo with W icon
- Loading card with animated W icon
- Dynamic loading messages per mode

## Verification Status (15 Dec 2026)
- **Automated tests**: 347 passed, 0 failed (222 inherited Writing Studio cases, 125 new Conversation Studio cases). 78 opt-in live OpenAI tests are skipped by default. All provider calls in the suite are mocked.
- **Live validation**: eight controlled requests to `claude-fable-5-2`, all successful, about $0.42 in total, 6 to 12 seconds per turn. One fictional scenario; the second batch of three went through the real HTTP endpoint.
- **Confirmed live**: facts and constraints preserved across turns, no unsupported commitment, the requested extension phrased as a request, no false commitment warning.
- **Frontend**: production build compiles; checked by hand on desktop and at 375 px in both themes. (After the event: automated Jest and Playwright tests, see `docs/FRONTEND_TESTING.md`.)
- Evidence: `HACKATHON.md` and `docs/live-validation/`.

## Deployment Status
- Sep 2026: migrated off Emergent to a standalone React + FastAPI + OpenAI stack
- Verified locally on Node 20.19.4 / npm 10.8.2 and Python 3.12
- Secrets live only in backend/.env (git-ignored)
- 15 Dec 2026: WriteWise Companion is demonstrated on **localhost** (frontend on port 3000, backend on port 8001). It is **not deployed**; a Vercel deployment is deferred. `vercel.json` was removed for the localhost-only demonstration (commit `71b22cd`) and will be reconciled with the original product's configuration during integration.
- No rate limiting or provider spending limit is configured, because nothing is deployed. Both are required before any public deployment.
- The original WriteWise repository and its production deployment are separate and were not changed by this work.

## Development History
- Apr to Jun 2026: WriteWise generated and iterated on the Emergent platform.
- Sep to Oct 2026: migrated to a standalone application by Garvit Mathur; Prompt mode added.
- 15 Dec 2026: Conversation Studio, the Anthropic integration and the themes built at the Claude Fable 5.2 Build Day by Garvit Mathur, working with Claude Code.
- After the event (feature/post-hackathon-improvements): Phase 1 frontend tests and UI work; Phase 2 Smart Dictation (16 Dec 2026): implemented locally, mock-tested, and live-validated in two small capped stages (14 provider requests, about $0.185). Not deployed.
- Full record: `PROVENANCE.md` (inherited code and repository history) and `HACKATHON.md` (what was built at the event).

## Roadmap

### Next: integration
- [ ] Integrate Conversation Studio into the original WriteWise product, by content rather than by merging branches (see `docs/INTEGRATION_HANDOVER.md`)
- [x] Decide the provider setup: OpenAI only, for every feature (16 Dec 2026)
- [ ] Migrate Conversation Studio and transcript cleanup from Anthropic to OpenAI (plan in `docs/PROVIDER_MIGRATION_OPENAI.md`; model IDs to be chosen from OpenAI's documentation and confirmed against the key; capped live re-evaluation needed)
- [ ] Public deployment with spending protection: a provider spend limit and a request-rate rule

### Smart Dictation (Phase 2, post-hackathon: implemented locally, live-validated on a small scale)
Speaking instead of typing in four fields (Writing Studio editor and context; Conversation Studio intention and refinement). Record-and-transcribe, not streaming. Full description: `docs/SMART_DICTATION.md`.
- [x] Microphone input (getUserMedia + MediaRecorder), 90 s / 3 MB limits, one session app-wide, lifecycle guards
- [x] Transcription endpoint `POST /api/dictation/transcribe` with OpenAI `gpt-transcribe` (mocked in tests; live-validated in Stages A and B)
- [x] Mandatory editable review; cursor-aware insertion; never truncates; never submits
- [x] Optional AI cleanup `POST /api/dictation/cleanup` (Anthropic) with original/cleaned comparison and risk checks
- [x] Spoken self-correction prompts; confirmation required in Conversation Studio
- [x] Privacy notice; no storage or logging of audio or transcripts
- [x] Off by default; live use local-only (`DICTATION_ALLOW_REMOTE`); labelled mock mode
- [x] Phase 2.1 review: hardened local-only gate, explicit models, per-process request caps, whole-transcript rejection over 5,000 characters, revised privacy wording
- [x] Stage A live validation, transcription part (16 Dec 2026): 2 real recordings, both transcribed. A lost "No, wait" exposed conflicting commitments without a warning; fixed with a local conflict check (`contradictions.js`)
- [x] Stage A complete (Phase 2.2.2): 2 transcriptions and 1 cleanup, about $0.051. The cleanup kept the meaning and flagged the ambiguity (conditional pass). Fixed: independent transcription and cleanup availability; conflicting commitments must be resolved (edited or explicitly kept), not just acknowledged
- [x] Phase 2.3: removed the "both intended" checkbox override, because a contradictory intent authorises the promise in Conversation Studio's commitment check. Conflicts are now resolved only in the text. Stage B environment prepared and dry-run (harness v2)
- [x] Stage B (16 Dec 2026): 8 transcriptions and 3 cleanups, about $0.134 (A + B about $0.185). English, Hindi and Hinglish kept every fact and negation; recurring "incidence" → "incident"; cleanup made no edits but flagged the right issues. B7 (Hinglish with a hint) not run. Results: `docs/dictation-evaluation/stage-b-results-2026-12-16.json`
- [x] Phase 2.3.1: a spent request cap now disables only the operation concerned, with a reason (429 carries `limit_reached`); provider rate limits stay retryable
- [ ] Language-hint evaluation (Hindi, Hinglish) and more speakers and browsers; vocabulary-hint comparison kept separate
- [ ] Authentication, rate limits and spending limits before any public use
- [ ] Streaming transcription; server-side duration check; dictation for the received message

### Conversation Studio follow-ups
- [ ] Live validation on more scenarios and languages (only one English scenario so far)
- [ ] Commitment checks beyond English
- [ ] Streaming responses
- [ ] Editing the ledger by hand

## Backlog (Writing Studio)

### P1 — Next priorities
- [ ] Generation history (store and display past results per session)
- [ ] Word / character count on textarea
- [ ] Download output as .txt

### P2 — Nice to have
- [ ] LinkedIn message quick template
- [ ] Thank-you note template
- [ ] Export as .docx
- [ ] Share output via link
