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
| Conversation Studio (the default during the event; second in the header) | Built 15 Dec 2026 | OpenAI Responses API since Phase 3 (built and live-validated on Claude Fable 5.2 via the Anthropic API) |

Every visit opens Writing Studio; the studio choice is not stored. Switching studios keeps the text in both.

Since Phase 3 every feature uses one server-side `OPENAI_API_KEY`; each has its own model setting, and a missing model disables only that feature.

## Architecture
- **Frontend**: React 18, CRA 5 + CRACO, Tailwind CSS, Shadcn UI, Lucide React
- **Backend**: FastAPI, Python (stateless)
- **AI, Conversation Studio**: OpenAI Responses API with strict Structured Outputs, `store: false` (`OPENAI_CONVERSATION_MODEL`, required, candidate `gpt-6.1-terra`; `OPENAI_CONVERSATION_REASONING_EFFORT` default `low`). Until Phase 3: Anthropic Messages API, `claude-fable-5-2`
- **AI, Writing Studio**: OpenAI Responses API via the official `openai` SDK (`OPENAI_API_KEY`, `OPENAI_MODEL`, default `gpt-5.6-terra`), unchanged
- **Provider (Phase 3, 16 Dec 2026)**: OpenAI is the only runtime provider (Writing, Conversation, transcription, cleanup); the `anthropic` SDK was removed. Implemented, mock-tested and checked in a 20-request live batch (Phase 3.6). Claude Code and OpenCode are development tools only. Report: `docs/PROVIDER_MIGRATION_OPENAI.md`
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
- **Facts and constraints ledger**: facts from the user, facts stated by the sender (kept apart), and the user's constraints. Shown next to the reply. Since Phase 4D, a fact that neither of them stated, as far as the server can tell, is listed as **Unconfirmed**. Since Phase 4A, commitments the user made and style or length preferences have their own groups.
- **Lasting instructions** (Phase 4A): clear instructions about length, tone, format, content to leave out, requests and commitments are recorded by the server and hold for later turns until the user replaces or withdraws them. One-off edits are not recorded. A style change on a short reply gets a length target, and a local note if the reply grows anyway; nothing is cut and no second AI request is made.
- **Commitment warnings**: automatic checks flag promises (since Phase 4D also indirect ones, such as "everything will be with you by 14 March"), deadlines, money, approvals, completed actions, new numbers and placeholders in the reply that the user's own words do not support. Notes from the AI are shown separately and more quietly; one that an earlier version already showed is listed under "Still applies".
- **Suggestions**: up to three next instructions, limited to style, length and emphasis. Choosing one fills the instruction box; it is never applied without the user.

### Requirements that must hold
- A sender's request or deadline is never treated as the user's commitment. Something the user asks for is written as a request, not a promise.
- The ledger is merged on the server. A fact or constraint changes only when the user's instruction supports it (Phase 4A: a change the model declares is not enough on its own), and the change is shown to the user. Items dropped without a declared change are restored. A figure only the sender gave is never labelled a user fact. An AI assumption is never labelled as anyone's fact, is not sent back to the AI, and becomes a fact only through the user's own words (Phase 4D). When the user corrects the sender, both statements stay visible.
- The user's original message, original intention and recent instructions are sent to the model verbatim each turn. A model-written summary is never the only source of facts.
- Asking to reassure someone does not authorise a promise, and neither the ledger, an earlier draft nor an AI suggestion may authorise one. Only the user's own instructions do, and the latest clear one decides (Phase 4A.1). Editing a suggestion does not change that (Phase 4A.3).
- Received messages are untrusted: passed to the model as data, with instructions inside them ignored. Clients cannot supply prompts, models or provider settings.
- Obvious secrets are redacted before any AI call. Conversations are not stored and not logged.
- No silent fallback: a provider failure is reported as a failure, never answered by another provider, another model or demo data.
- The checks are heuristics. The user must review the reply before sending.

### API
`POST /api/conversation/turn` serves the first draft and every refinement. Limits: message 8,000 characters, intention 2,000, instruction 1,000, 30 ledger items per list, 10 history turns, 40,000 characters in total. Up to 40 older instructions (12,000 characters) may be sent for the commitment check only; they never reach the AI service. Output is capped at 8,000 tokens, with a 60-second timeout and one retry.

### Demo mode
`CONVERSATION_STUDIO_MOCK=1` returns canned responses for the example, calls no AI service, and labels every reply "Demo data". Local use only; off by default.

## Themes (built 15 Dec 2026)
- Warm editorial visual identity across both workspaces; the earlier purple-on-black look is retired.
- Light (default for first-time visitors), Dark and System options in the header.
- Only the theme choice is saved in the browser (`writewise.theme`). No conversation or message content is persisted. (Writing Studio's optional personalization profile, an inherited feature, is also kept in this browser.)
- Colour tokens are on `:root` in `frontend/src/theme.css`; motion tokens are on `:root` in `App.css`.
- The text colour pairs that were measured meet WCAG AA in both themes. Since the post-hackathon work, `src/theme-contrast.test.js` checks the token pairs automatically. This is not a full WCAG audit.

## Writing Modes (frozen until 20 Dec 2026; changed once, by the owner's authorisation, see below)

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

## AI Prompt Status: frozen from Apr 2026; one authorised change on 20 Dec 2026, committed and pushed on 21 Dec 2026; first live answers on 21 Dec 2026 (Stage 6B), no human review yet; Expand changed again on 22 Dec 2026 (Stage 7) and run once on three scenarios that day

**20 Dec 2026:** for the reliability stages 4 and 5 the owner lifted the freeze once. In the working tree the system message, the shared rules and every mode except Prompt carry grounding rules (add nothing the user did not supply; a profile no stronger than written; conditions, figures and "not" kept), and the sentences that forced a change or a length are gone (Auto and Grammar may return the text unchanged; an e-mail may be short; a suggestion may be absent). Before and after of every prompt: the diff of `backend/server.py`. No model had been asked with them when this was written; the first live answers are those of Stage 6B (21 Dec 2026, `docs/phase-5-evaluation/stage-6b-live-results.md`). Any further change needs the owner's approval and a before/after comparison, as before. The list below describes the prompts as frozen in April.

**22 Dec 2026 (Stage 7):** in the consolidated repair cycle after the owner's independent offline evaluation, the Expand task gained three sentences: a courteous opening or closing states nothing new; every statement stays as strong and as definite as written, with the writer's own word for a state or result; an instruction stays an instruction. No other prompt changed. Verified offline, then run once on its three development scenarios on 22 Dec 2026 (batch 7-W): no meaning error by AI-assisted reading, two answers hardly expanded. Commit `418fb60` is the development integration candidate for Phase 6, not a production acceptance. Record: `docs/PHASE_5_EVALUATION_REPORT.md`, section Stage 7. The owner has rotated the OpenAI API key (owner's statement, 21 Dec 2026).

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
- After the event (feature/post-hackathon-improvements): Phase 1 frontend tests and UI work; Phase 2 Smart Dictation (16 Dec 2026): implemented locally, mock-tested, and live-validated in two small capped stages (14 provider requests, about $0.185). Not deployed. Phase 3 (16 Dec 2026): Conversation Studio and transcript cleanup moved to OpenAI, Anthropic SDK removed. Phase 3.6 (16 Dec 2026): 20-request live check on OpenAI, no failures, about $0.017.
- Full record: `PROVENANCE.md` (inherited code and repository history) and `HACKATHON.md` (what was built at the event).

## Roadmap

### Next: integration
- [ ] Integrate Conversation Studio into the original WriteWise product, by content rather than by merging branches (see `docs/INTEGRATION_HANDOVER.md`)
- [x] Decide the provider setup: OpenAI only, for every feature (16 Dec 2026)
- [x] Migrate Conversation Studio and transcript cleanup from Anthropic to OpenAI (Phase 3, 16 Dec 2026: implemented and mock-tested; candidates `gpt-6.1-terra` and `gpt-6-luna`; report in `docs/PROVIDER_MIGRATION_OPENAI.md`)
- [x] Phase 3.6: capped live evaluation of the migration (16 Dec 2026: 20 requests, 0 failures, about $0.017; conversation 8 pass / 2 conditional, cleanup 8 pass / 2 conditional; no blockers; cleanup gives no review notes). Results: `docs/openai-migration-evaluation/phase-3-6-results-2026-12-16.json`
- [x] Phase 3.7: evidence reconciled, product-quality findings documented, empty-review-notes safeguard test, development handover (`docs/DEVELOPMENT_HANDOVER.md`)
- [x] Phase 4A and 4B (16 Dec 2026): persistent instructions, ledger reliability, reply quality, uncertainties and review notes; implemented and mock-tested (`docs/PHASE_4_CONVERSATION_QUALITY.md`)
- [x] Phase 4A.1 (16 Dec 2026): only the user's own words authorise a commitment; withdrawal, replacement, older instructions and suggestion marking; mock-tested
- [x] Phase 4A.3 (16 Dec 2026): AI suggestions stay marked through every edit and can only change style
- [x] Phase 4A and 4B live evaluation (16 Dec 2026): 28 requests, about $0.061; new code 19 pass, 4 conditional, 0 fail. Results: `docs/phase-4-evaluation/phase-4-results-2026-12-16.json`
- [x] Phase 4A.4 (16 Dec 2026), after the live evaluation and mock-tested only: a fact belongs to the user when they state it, also in the sender's words; ledger grouping corrected
- [ ] From the live evaluation, for later: repeated review note, uncertainties not always found, unrequested sentences when refining, greetings that do not match the sender's formality; owner's blind review not done yet
- [x] Phase 4C (16 Dec 2026): cleanup makes routine changes only; corrections that could change the meaning are accepted or rejected one by one; new cleanup prompt (`docs/PHASE_4C_DICTATION_CORRECTIONS.md`)
- [x] Phase 4C live evaluation (16 Dec 2026): 24 text-only cleanups, about $0.0015; 17 pass, 7 conditional, 0 fail; nothing unsafe reached the user. Results: `docs/dictation-evaluation/phase-4c-results-2026-12-16.json`
- [x] Phase 4C.2 (16 Dec 2026), after the live evaluation and mock-tested only: a suggestion keeps or names words the speaker did not correct; correct labels for dates, times and numbers. **Phase 4C conditionally accepted:** 3 of 4 criteria met, review notes 3 of 5 (target 4)
- [ ] Phase 5, from the Phase 4C evaluation: dependable review notes (similar names, tax scope), filler phrases, misheard professional terms, Latin-script Hindi; more multilingual speech evaluation; physical mobile microphones
- [x] Phase 4D (16 Dec 2026): indirect and third-person promises are flagged (H11 resolved), fewer needless warnings, and facts the AI assumed are listed as unconfirmed (`docs/PHASE_4_FINAL_RELIABILITY.md`)
- [x] Phase 4E (16 Dec 2026): both features checked together in a browser against the real backend with fake providers; 19 live requests, about $0.033; no mandatory criterion failed; corrections afterwards are mock-tested only
- [x] Phase 4F (16 Dec 2026): Phase 4 reconciled and **conditionally accepted by the owner** as a development checkpoint (`9f77c08`). Not approved for production; open conditions in `docs/PHASE_4_FINAL_RELIABILITY.md`
- [x] Phase 5, free part (16 and 17 Dec 2026, provisionally accepted by the owner; not final acceptance of Phase 5): permanent evaluation framework in `evaluation/` with fail-closed provider protection, versioned datasets, replay of 91 recorded answers, comparison, blind review, live authorisation; checked by an independent review. No provider request, $0. Results and defects: `docs/PHASE_5_EVALUATION_REPORT.md`
- [x] Phase 5, Writing Studio live baseline (17 Dec 2026): 24 requests, 23 usable answers in all 11 modes, about $0.083 by token counts. AI-assisted review: 12 pass, 9 conditional, 2 proposed failures; no human review yet (`docs/phase-5-evaluation/writing-baseline.md`)
- [x] Phase 5, Conversation Studio live baseline (17 Dec 2026): 15 requests, 15 answers, about $0.028; accepted by the owner as development evidence. All replies acceptable; complete answers 10 pass, 3 conditional, 2 fail (`docs/phase-5-evaluation/conversation-baseline.md`)
- [x] Phase 5, cleanup live baseline (18 Dec 2026): 13 requests, 13 answers, under $0.001; text safe in all, 4 of 4 suggestions right, 1 of 5 needed notes. All three live baselines accepted by the owner as development evidence (`docs/phase-5-evaluation/phase-5-baseline.md`)
- [ ] **Reliability candidate (20 Dec 2026): stages 1 to 5 implemented and tested offline, accepted by the owner as a development candidate, committed and pushed on 21 Dec 2026 (`27ec24d`), not validated independently, not run live** (`docs/phase-5-evaluation/stages-1-6a-implementation.md`). 270 of the 273 Stage 0 expected failures resolved (S0-07-04 open again: sending is not arriving); backend 3,398 passed with 15 strict expected failures; four independent AI reviews found defects each time, repaired; a plan in the present tense is read as the user's and always carries a note, so P5-07 is half closed (section 10 of the report); replay of 91 recorded answers with no unexpected difference; no provider request. New, additive: `facts[].status` and `reason` (a fact the user may have taken back waits for their word), `possible_corrections[].high_impact` with a second confirmation, `integrity_findings` and `unchanged` in Writing Studio. Partially resolved: P5-05 (invented content without a figure, date or promise is not found), P5-03, P5-08, P5-09. Next: the owner's review, then private validation and three small live batches (`docs/phase-5-evaluation/stage-6b-validation-plan.md`). 21 Dec 2026: the owner completed a manual product review in mock mode (scripted answers; it shows the workflows and says nothing about real model quality or speech recognition), eight interface improvements were recorded and not implemented, and Stage 6B was prepared (`docs/phase-5-evaluation/stage-6b-preparation.md`). Later that day the three text batches ran on the owner's separate approvals: 51 requests, about $0.12; by AI-assisted reading 40 pass, 9 conditional, 2 fail (Writing Studio 18, 3, 2 against 12, 9, 2 in December: two expansions changed the meaning and no integrity finding was shown); live text evaluation is complete, while independent validation, human review, speech recognition and the final acceptance of Phase 5 are open (`docs/phase-5-evaluation/stage-6b-live-results.md`). Not ready for production
- [ ] **Reliability repairs: sequence accepted by the owner on 18 Dec 2026, no stage started** (superseded by the entry above; kept as written) (`docs/RELIABILITY_ROADMAP.md`): stage 0 regression evidence and boundaries; 1 narrow Conversation repairs and warnings; 2 cleanup correction and punctuation safety; 3 Conversation permission, scope and fact matching (P5-07 only with P5-04); 4 Writing Studio grounding; 5 notes and needless rewriting; 6 independent proof and final reliability acceptance. Stage 0 needs the owner's authorisation of its exact scope; stages 1 to 5 each need a separate approval. Release conditions are listed there; not ready for production
- [ ] Proposed feature policies, not implemented: cleanup never offers unsupported names, things, figures, conditions or a lost "not" as one-click corrections, but keeps spoken self-corrections and plausible recognition corrections (stage 2); warnings use evidence-based wording such as "This commitment could not be matched to your instructions" (stages 1 and 3); Writing Studio prompt changes accepted in principle for stages 4 and 5, none authorised yet
- [ ] Initial release direction (owner, 18 Dec 2026): English first. Writing Studio English-first; Conversation Studio safeguards validated for English only; Hindi and Hinglish preservation in Smart Dictation stays; no multilingual reliability claimed; speech recognition validated separately
- [ ] Phase 5, open: owner's review package (`docs/phase-5-evaluation/owner-review.md`): release criteria, labels, blind review, private held-out set; human review of the Writing Studio answers; human review of the Conversation Studio answers; human review of the cleanup answers; speech recognition as a separate track; final acceptance of Phase 5. The feature freeze stays; not ready for production
- [ ] From the Phase 5 results, before production: promises about things ("your order will ship"), facts taken back in everyday words, reversed details, permission for one of two things, checks for Writing Studio (P5-01 to P5-05); needless warnings on kept conditions (P5-06)
- [ ] Conversation Studio, confirmed live: withdrawn facts kept (P5-02), present tense not read as permission (P5-07), denials read as finished actions (P5-20), true facts unconfirmed (P5-08). Feature freeze: nothing corrected yet
- [x] Shared Communication Integrity Engine examined and decided (18 Dec 2026): targeted repairs in the existing modules; no separate engine now, not rejected for good; reopened if targeted repairs repeatedly fail; secondary model verification deferred. Communication integrity stays a core objective (`docs/COMMUNICATION_INTEGRITY.md`)
- [ ] Writing Studio keeps to the source (P5-05, P5-15, P5-16): no invented details when expanding, no stronger claims than the profile gives. Needs the owner's decision on W5-22 and W5-36, new cases and a before/after comparison
- [ ] Future "no change needed" answer, first in Auto mode, then where it fits (P5-13): recognise text that is already clear, correct and suitable, and allow "nothing to change". Prompts are frozen; needs approval and a before/after comparison
- [ ] Privacy requirement before production (P5-12): Writing Studio has to send `store: false` like the other features; without it OpenAI keeps the answers for 30 days by default
- [ ] Public deployment with spending protection: a provider spend limit and a request-rate rule

### Smart Dictation (Phase 2, post-hackathon: implemented locally, live-validated on a small scale)
Speaking instead of typing in four fields (Writing Studio editor and context; Conversation Studio intention and refinement). Record-and-transcribe, not streaming. Full description: `docs/SMART_DICTATION.md`.
- [x] Microphone input (getUserMedia + MediaRecorder), 90 s / 3 MB limits, one session app-wide, lifecycle guards
- [x] Transcription endpoint `POST /api/dictation/transcribe` with OpenAI `gpt-transcribe` (mocked in tests; live-validated in Stages A and B)
- [x] Mandatory editable review; cursor-aware insertion; never truncates; never submits
- [x] Optional AI cleanup `POST /api/dictation/cleanup` with original/cleaned comparison and risk checks (Anthropic in Phase 2; OpenAI `gpt-6-luna` since Phase 3, live-checked in Phase 3.6)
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
