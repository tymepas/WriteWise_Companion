# WriteWise AI: development handover (for a new Claude Code session)

Written at the end of Phase 3.7 (16 Dec 2026) so a new session can start Phase 4 without a repository-wide
onboarding audit. Everything here was checked against the code at the time of writing. Where it disagrees with
the code you find, trust the code and say so.

**Update (Phase 4A and 4B, 16 Dec 2026):** Conversation Studio's instruction preservation, ledger reliability and prompt
were improved; implemented, mock-tested and evaluated live with 28 requests; conditionally accepted by the owner. Read
[PHASE_4_CONVERSATION_QUALITY.md](PHASE_4_CONVERSATION_QUALITY.md) before working on Conversation Studio, starting with
"Who can authorise a commitment" (Phase 4A.1), "Suggestions stay suggestions" (4A.3) and "Live evaluation results".

**Update (Phase 4C, 16 Dec 2026):** transcript cleanup now changes nothing but filler sounds, punctuation and capitals, and offers
meaning-changing corrections for individual approval. Implemented, mock-tested and evaluated live with 24 requests; conditionally accepted
by the owner (the review-note target was missed). Read [PHASE_4C_DICTATION_CORRECTIONS.md](PHASE_4C_DICTATION_CORRECTIONS.md) before working on dictation.

**Update (Phase 4D to 4F, 16 Dec 2026):** indirect promises are flagged, facts the AI assumed are listed as unconfirmed, both features were checked together, and Phase 4 is
complete and **conditionally accepted by the owner** at `9f77c08` (a development checkpoint, not a production approval). Read [PHASE_4_FINAL_RELIABILITY.md](PHASE_4_FINAL_RELIABILITY.md) before touching the commitment or fact checks.

**Update (Phase 5, 16 Dec 2026):** the evaluation framework exists (`evaluation/`), and every free evaluation has been run: no provider request, application unchanged. The owner provisionally accepted it on 17 Dec 2026; Phase 5 as a whole and production are not accepted. An independent review was done before the commit; what remains open is under [known limitations](EVALUATION_FRAMEWORK.md#known-limitations). Read [PHASE_5_EVALUATION_REPORT.md](PHASE_5_EVALUATION_REPORT.md) for results, defects and the
handover to Phase 6, and [evaluation/README.md](../evaluation/README.md) for the commands. First live answers: [live-results-writing.md](phase-5-evaluation/live-results-writing.md).

**Update (Phase 5, Writing Studio baseline, 17 Dec 2026):** all 23 selected scenarios have a live answer, in all 11 modes ([writing-baseline.md](phase-5-evaluation/writing-baseline.md)). AI-assisted review: 12 pass, 9 conditional, 2 proposed failures (W5-22, W5-36). **No human review is done.** All three approvals are used up; their evidence in `evaluation/local/` and `.writewise-evaluation` must not be changed.
Conversation Studio was prepared here ([conversation-review.md](phase-5-evaluation/conversation-review.md)): the owner decided what the ten scenarios mean, then approved batch 2A (5 requests), read with the [checklist](phase-5-evaluation/conversation-live-checklist.md). Batch 2B (10) had to wait until 2A was read and accepted. After that: Smart Dictation cleanup, release criteria, private test set, final acceptance of Phase 5. Open defects: in the report.

**Update (Phase 5, Conversation Studio baseline, 17 Dec 2026):** batches 2A and 2B have run (15 requests, 15 answers; approvals used up) and were accepted by the owner as development evidence, defects included ([conversation-baseline.md](phase-5-evaluation/conversation-baseline.md)). All replies were acceptable; two complete answers failed, because the application kept a withdrawn fact (P5-02) and refused an authorised statement (P5-07). New: P5-20. Formal human reviews are open.
Smart Dictation cleanup was prepared next ([cleanup-review.md](phase-5-evaluation/cleanup-review.md)); speech recognition is a separate track. A shared Communication Integrity Engine is only a proposal ([report](PHASE_5_EVALUATION_REPORT.md#for-later-a-shared-communication-integrity-engine)). The integration into the original WriteWise has not started.

**Update (Phase 5 complete live baseline, 18 Dec 2026):** cleanup has run too (13 requests; approval used up). All three baselines are accepted as development evidence: [phase-5-baseline.md](phase-5-evaluation/phase-5-baseline.md). The final acceptance of Phase 5 is open.
**Before working on reliability read** [COMMUNICATION_INTEGRITY.md](COMMUNICATION_INTEGRITY.md) (how each feature guards the meaning today, with code references; why no shared engine) and [RELIABILITY_ROADMAP.md](RELIABILITY_ROADMAP.md) (all defects, stages, proof). Both were proposals when written; the owner decided on them on 18 Dec 2026 (next paragraph). Nothing is built, and no stage has been approved yet. Never repair P5-07 without P5-04: alone it turns a false alarm into a silent miss. Every first trial patch had a side effect, so write the near misses before a repair.

**Update (owner decisions, 18 Dec 2026):** the owner accepted the complete Phase 5 baseline as development evidence, defects included (not final reliability acceptance; formal human reviews are open), **targeted repairs in the existing modules with no separate engine for now**, the stage sequence 0 to 6, and the policies for corrections, warnings, prompts, evidence sets, English first and production: [RELIABILITY_ROADMAP.md](RELIABILITY_ROADMAP.md#decided-by-the-owner-18-dec-2026). **No stage has started.** Stage 0 begins only after this documentation checkpoint is published and the owner has authorised its exact scope; stages 1 to 5 each need their own approval. The trial patches were scratch-copy experiments, not fixes. Before any experiment read [scratch copies](#scratch-copies-mandatory).
**The feature freeze stays, and the application is not ready for production.** Locally, `backend/.env` needs `OPENAI_CONVERSATION_MODEL` before Conversation Studio works at all, and `OPENAI_DICTATION_CLEANUP_MODEL` for cleanup.

**Update (reliability candidate, 20 Dec 2026): stages 1 to 5 are implemented in the working tree and tested offline. The owner accepted it as a development candidate on 20 Dec 2026 and authorised two commits, which were pushed on 21 Dec 2026 on the owner's separate authorisation (`origin/feature/post-hackathon-improvements` at `27ec24d`): check `git status` and `git log` before anything else.** On 21 Dec the owner completed a manual product review in mock mode and Stage 6B was prepared; [stage-6b-preparation.md](phase-5-evaluation/stage-6b-preparation.md). Later that day, after the owner had rotated the key, the three text batches were run, each on the owner's own approval (51 requests, about $0.12 by token counts; every approval is used up and its evidence in `evaluation/local/` and `.writewise-evaluation` must not be changed): [stage-6b-live-results.md](phase-5-evaluation/stage-6b-live-results.md). By AI-assisted reading two Writing Studio expansions changed the meaning without an integrity finding (W5-24, W5-22; P5-05 open). No human review, no private case and no speech measurement exists yet. Read section 10 of the implementation report first: 10.1 (a plan in the present tense is read as the user's and is never accepted without a note), 10.9 (sending is not arriving, approved by the owner; the frozen case S0-07-04 is open again, the corrected policy is `backend/tests/test_policy_sending_is_not_arriving.py`), 10.10 (what is open) and 10.11 (the owner's decisions and how the Stage 0 cases with a plan note are counted). Read [stages-1-6a-implementation.md](phase-5-evaluation/stages-1-6a-implementation.md) (what changed per defect, the three response contracts, limits, verification) and [stage-6b-validation-plan.md](phase-5-evaluation/stage-6b-validation-plan.md) (private validation, proposed live batches, open human reviews, the owner's decisions). No model had seen the candidate when this was written (it has since: Stage 6B, above); no blocker is settled.

What a new session needs to know about the candidate:

- **Conversation Studio.** A fact has a `source` and, when the user may have taken it back, `status: "unconfirmed"` with `reason: "unclear_withdrawal"`: it keeps its source, is shown as "Needs your word", is not sent to the model, and only the user's own words confirm it again. `conversation_instructions.take_backs` reads one sentence (withdraw, omit, unclear, meant); `conversation_facts._standing` walks the user's words per fact; `merge_ledger` follows them whatever the model returned. Permission is also read from the present tense ("floor plan goes out tonight"), and never wider than given (`_each_thing_allowed`, `_limits_kept`). Never loosen one without the other: the first version of the present-tense rule let through 18 commitments nobody gave, and only an independent review found them (the cases are in `test_stage3_conversation.py`).
- **Smart Dictation.** `transcript_safety.withheld_reason` decides what may be offered; a speaker's own correction that changes a "not", a promise, a condition or drops a figure or date carries `high_impact` and needs a second confirmation in the review; `ambiguity_flags` are the application's own findings and are shown apart from the model's notes.
- **Writing Studio.** The prompts are no longer frozen: the owner lifted the freeze for stages 4 and 5. `writing_integrity.findings` compares words, not meaning; `integrity_findings` is a prompt to look and an empty list is not a verification. Requests are about 28% longer, so the historical live plans no longer fit (byte limit).
- **Tests.** The Stage 0 fixtures are frozen with their `known_failure` labels. A repaired test is listed in `backend/tests/stage0_resolved/stageN.json`; `conftest.py` removes its marker. Expected now (corrected 21 Dec 2026 to the committed candidate): backend 3,398 passed, 78 skipped, 15 expected failures; evaluation tests 562; Jest 316; Playwright 111; integrated 9.
- **The evaluation framework refuses a backend that imports a module it has not vetted** (it stopped on `functools`). Add no import to a backend module without checking `python -m evaluation free`.
- **Replays.** `evaluation/datasets/replay-expectations.json` is the record of 16 Dec and is never edited; later intended differences go into `replay-expectations-stages-1-5.json`.
- **Verification runs** belong in a tree without `backend/.env`: an allowlist of tracked files copied one by one (see [scratch copies](#scratch-copies-mandatory)). For the integrated workflows, start `backend/tests/integrated_server.py` from that tree with a Playwright configuration that points at it.
- **Searching file contents (mandatory since 20 Dec 2026, and to be repeated word for word in every subagent brief).** A recursive search (`grep -r`, `rg`, `findstr /s`, an editor's "find in files", a glob over `**`) opens every file under the folder it is given, whatever its output shows. It happened twice on 20 Dec: both searches opened the review-key files inside the search program, and one of them also wrote 329 KB of matching lines from `evaluation/local/` into a session file ([implementation report](phase-5-evaluation/stages-1-6a-implementation.md#7-security-and-evidence)). Therefore:
  - Never give a content search the repository root, `evaluation/`, `evaluation/local/`, `docs/`, `docs/phase-4-evaluation/`, the user's folder or `.writewise-evaluation`.
  - Search tracked source only, with the excluded paths written out: `git grep -n "<text>" -- backend frontend/src frontend/e2e frontend/e2e-integrated evaluation/*.py evaluation/tests ':!docs' ':!evaluation/local'`. For documents name the files (`docs/RELIABILITY_ROADMAP.md`), never the folder.
  - Never excluded by a pattern alone: `evaluation/local/` (results, approvals, review keys), `docs/phase-4-evaluation/blind-review-key.json`, `backend/.env`, the accounting store. If a search needs one of them, it needs the owner first.
  - Inside a sanitized scratch tree the same rule holds for its `evaluation/local` and for the `_env` folder beside it.
  - **`git grep <text> <commit> -- docs` is a recursive search too** (added 21 Dec 2026). It reads every tracked file under `docs` at that commit, the tracked Phase 4B key among them. It happened a third time on 21 Dec, during the verification before the push ([implementation report, 10.8](phase-5-evaluation/stages-1-6a-implementation.md#108-security-what-happened-and-the-rules-since)). Name the documents, or add `':!docs/phase-4-evaluation/blind-review-key.json'`.
- **A local review setup may exist in `.claude/local-review/`** (not tracked, made on 21 Dec for the owner's manual review): the committed backend with fake providers, started with the network refused. It is a local aid and not part of the application. The `backend` and `backend-demo` entries of `.claude/launch.json` start the application with the real environment file and are not for a review without provider requests.
- **Network guard before any self-test.** The guard is installed first and proved by inspection (the patched function's name), then by a connection to a local-only synthetic destination that it must refuse: a reserved documentation address (192.0.2.0/24) or a closed loopback port. Never a routable public address. On 20 Dec the first self-test ran before the guard was loaded and tried a public address once.

**Update (Stage 7, 22 Dec 2026): one consolidated repair cycle is implemented and verified offline on top of `96ae3f3`; the reliability implementation work is closed and integration is next.** Record, figures and what is still open: [evaluation report, Stage 7](PHASE_5_EVALUATION_REPORT.md#stage-7-consolidated-reliability-cycle-22-dec-2026-offline-only). What a new session needs to know on top of the list above:

- **Expected test results now:** backend 3,860 passed, 78 skipped, 9 expected failures; evaluation tests 583; Jest 316; Playwright 111; integrated 9. The figures in the list above are those of the candidate of 21 Dec.
- **The plan note is no longer on every plan.** `Authority.plan_restated` leaves it out for the user's bare plan restated with "will" and nothing else on either side; `merge_ledger` then leaves the ledger note out too. Anything beside the plan brings the note back. Never widen the shapes in `_plan_shape`, `_COURTESY_ASKED` or `_AROUND_THE_PLAN` without the twins in `test_stage7_commitments.py`.
- **Fact support is more than shared words** (`conversation_facts.py`: units, a part for the whole, restrictions, attached details, names). Each allowance for a short answer stands next to its twin in `test_stage7_conversation.py`.
- **`facts_not_sent` and `facts_sent`** are the checks for a fact the user took back; `not_sent` searches the whole request, which always holds the user's own words.
- **Two-word dictation markers** ("make that", "scratch that", "I meant") count only between two versions of one thing, with the second version right behind the marker.
- **One prompt changed:** Writing Studio, Expand. It was run once on its three development scenarios on 22 Dec (batch 7-W, run id consumed): no meaning error by AI-assisted reading, two answers hardly expanded.
- **Committed and accepted:** Stage 7 is commit `418fb60`, accepted by the owner on 22 Dec 2026 as the development integration candidate, not for production. A browser smoke test passed 45 of 46 checks with a simulated microphone; the one failure is older than Stage 7 (Conversation Studio answers 502 with a generic text when the provider declines a message). Real microphone testing and the sealed private cases are deferred to the integrated application. Phase 6 is next and needs its own approval: [integration handover](INTEGRATION_HANDOVER.md).
- **Delegated work is checked end to end before it is called safe.** A change made by a parallel agent passed its own tests and still offered a harmful dictation suggestion that `96ae3f3` withheld; one scripted scenario through the real endpoint, compared with the published code, found it.

## A. Product overview

WriteWise AI is a writing and communication companion. It differs from a general chatbot in that it is built
around *what the user means and has agreed to*: it separates what a sender said from what the user knows,
keeps the user's facts and limits in a visible ledger, refuses to invent commitments, and always leaves the
final send to a human.

Three intelligence layers:

| Layer | Feature | What it does |
|---|---|---|
| Writing Intelligence | **Writing Studio** (the original WriteWise app, opens by default) | Modes: auto, grammar, email, tone, rewrite, paraphrase, summarize, expand, shorten, humanize, prompt (Prompt Structurer); optional profile personalization, multiple versions, and a self-check score (`evaluation`) |
| Conversation Intelligence | **Conversation Studio** (built at the Claude Build Day, 15 Dec 2026) | Understands a received message (concerns, requested actions, deadlines, uncertainties), drafts a reply from the user's intention, refines it turn by turn, keeps a facts and constraints ledger, flags unsupported commitments |
| Voice Intelligence | **Smart Dictation** (Phase 2) | Record, transcribe, review and insert into four fields; optional AI cleanup with original/cleaned comparison; spoken-correction and conflicting-commitment checks |

## B. Repositories and branches

| Item | Value |
|---|---|
| Original product repository | https://github.com/tymepas/WriteWise_Project (main at `0a1f35e` at the time of writing). **Do not modify** |
| Original production app | https://write-wise-project.vercel.app/ (Vercel). **Do not modify** |
| Companion repository (this one) | https://github.com/tymepas/WriteWise_Companion |
| Protected hackathon branch | `hackathon/conversation-studio` at `71b22cd` (the Build Day submission; also the repository's default branch). Never push to it |
| Active development branch | `feature/post-hackathon-improvements` |

Published checkpoints on the development branch:

| Commit | Content |
|---|---|
| `86e6cec` | Phase 1: workspace UX and frontend regression tests |
| `358eec2` | Phase 2: Smart Dictation (previous checkpoint before this handover) |
| *latest* | Phase 3 / 3.6 / 3.7: OpenAI runtime consolidation, live evaluation, this handover. Resolve it from Git rather than from this file: `git log -1 --format="%H %s" origin/feature/post-hackathon-improvements` (subject `feat(provider): consolidate WriteWise AI runtime on OpenAI`), or `git log --oneline --grep="consolidate WriteWise AI runtime"` |

**Integration strategy: selective, never a merge.** This repository's history was sanitized when it was
created (see `PROVENANCE.md`): its commits do not share ancestry with `WriteWise_Project`, so a merge or
rebase would produce an unrelated-history merge, duplicate the original's files and drag hackathon-only
files (branding, `README.md` rewrite, docs) into production. Integrate by copying reviewed files or applying
reviewed patches onto the original's `main`, following `docs/INTEGRATION_HANDOVER.md`.

## C. Current architecture (verified against code)

- **Frontend:** React 18, Create React App 5 with CRACO, Tailwind CSS, shadcn/ui, Lucide icons. Entry `frontend/src/App.js` (shell, header, studio switch, Writing Studio); `components/ConversationStudio.jsx`; `components/dictation/` (`DictationProvider`, `DictationControl`, `DictationDialog`, `TranscriptReview`); `lib/dictation/` (`recorder`, `state`, `insertion`, `transcription`, `cleanup`, `contradictions`). The backend URL is `REACT_APP_BACKEND_URL`, empty for same-origin `/api`.
- **Backend:** FastAPI, Pydantic v2, stateless, no database. Entry `backend/server.py` (`app`, router prefix `/api`); Vercel entry `api/index.py` re-exports it. Runtime dependencies: `api/requirements.txt` (fastapi, pydantic, python-dotenv, `openai>=3.19.2,<4`; tested with 3.69.1). No Anthropic dependency.

Endpoints:

| Endpoint | Module | Notes |
|---|---|---|
| `GET /api/` | `server.py` | health |
| `POST /api/generate` | `server.py` | Writing Studio; OpenAI Responses API, JSON mode, own client (90 s, 1 retry), `OPENAI_MODEL` |
| `POST /api/conversation/turn` | `conversation_studio.py` | first draft and every refinement; client sends the whole session each turn (`received_message`, `intent`, `facts`, `constraints`, `current_draft`, `history`, `instruction`, and since Phase 4A.1 the optional `earlier_instructions`, `earlier_instructions_omitted`, `suggested_text`); unknown fields rejected |
| `GET /api/dictation/status` | `dictation.py` | booleans and limits only: `available` (transcription), `cleanup_available`, `mock` |
| `POST /api/dictation/transcribe` | `dictation.py` + `transcription_provider.py` | raw audio body, 3 MB cap, OpenAI audio transcriptions, 0 retries, `OPENAI_TRANSCRIPTION_MODEL` |
| `POST /api/dictation/cleanup` | `dictation.py` + `transcript_cleanup.py` | `{"transcript"}` (max 5,000 chars) to routine cleanup, individually placed corrections and `risk_flags` (Phase 4C: `transcript_safety.py`) |

**OpenAI structured responses** (`backend/openai_structured.py`, used by Conversation Studio and cleanup):
`client.responses.create` with the feature's system prompt as `instructions`, one user message holding a
JSON document, `text.format` = strict `json_schema`, explicit `max_output_tokens` (8,000 / 6,000, reasoning
included), `reasoning.effort` (`low`), `store: false`, no tools, no `previous_response_id`. Accepts only
`status: completed`, no refusal part, JSON object text; then Pydantic and business validation in the feature.
Errors become `ProviderError` with safe messages. Usage (tokens, cached, reasoning, latency) is logged without
content. No fallback to another model or provider.

**Configuration** (`backend/.env`, never committed; template `backend/.env.example`):

| Variable | Use |
|---|---|
| `OPENAI_API_KEY` | the single key for every feature |
| `OPENAI_MODEL` | Writing Studio (default `gpt-5.6-terra`) |
| `OPENAI_CONVERSATION_MODEL` | Conversation Studio, required, no default; current choice `gpt-6.1-terra` |
| `OPENAI_CONVERSATION_REASONING_EFFORT` | optional, default `low` |
| `OPENAI_TRANSCRIPTION_MODEL` | required for dictation; `gpt-transcribe` |
| `OPENAI_DICTATION_CLEANUP_MODEL` | required for cleanup; current choice `gpt-6-luna` |
| `DICTATION_ENABLED`, `DICTATION_CLEANUP_ENABLED`, `DICTATION_MOCK`, `DICTATION_ALLOW_REMOTE`, `DICTATION_MAX_TRANSCRIPTIONS`, `DICTATION_MAX_CLEANUPS` | dictation switches and per-process caps (all off or empty by default) |
| `CONVERSATION_STUDIO_MOCK` | `1` = canned replies, local only |
| `CORS_ORIGINS` | allowed origins |

Old `ANTHROPIC_*` and `DICTATION_CLEANUP_MODEL` are ignored; startup logs their names only.

**Context ledger** (`conversation_studio.merge_ledger`): the server merges the model's facts and constraints
with the ones the client sent. Since Phase 4A a change needs the user's instruction behind it
(`conversation_instructions.supports_change`): a declared change alone is not enough, and clear lasting instructions are
recorded by the server if the model forgets. Facts carry `source: user | sender | assumed` (the last since Phase 4D, decided by `conversation_facts.Provenance`,
shown as "Unconfirmed" and not sent to the model); the response adds
`constraint_kinds` for display.

**Commitment safeguards** (`conversation_studio.commitment_warnings`, English pattern checks): flags
deadlines, guarantees, money, approvals, follow-ups and "already done" claims in the reply that the user's own
words (intent, instructions, user facts, constraints) do not support; a sender's deadline never counts as the
user's. Since Phase 4A, reassurance wording ("reassure them...") does not authorise a promise. Since Phase 4A.1 (`conversation_authority.py`)
only the user's own instructions count, read in order with the latest deciding; the ledger never does, and neither does an AI suggestion,
edited or not (Phase 4A.3). Since Phase 4D `conversation_commitments.promises` finds the promising clauses of a reply, direct or indirect, and the user must have promised the same act, on the
same thing, for the same time, by the same side. Plus prompt-injection detection on the received message and `safe_suggestions` filtering.
Warnings carry `source: "check"` (deterministic) or `"model"` (AI note).

**Dictation processing:** browser `MediaRecorder` (90 s, 3 MB), one session app-wide, mandatory editable
review, cursor-aware insertion, never truncates, never submits or generates. Deterministic checks in the
browser: `findSpokenCorrections` (`lib/dictation/cleanup.js`) and `findCommitmentConflicts`
(`lib/dictation/contradictions.js`); in Conversation Studio fields an unresolved conflict blocks insertion until
the text resolves it. Server: content sniffing, size limit, local-only gate (`dictation.local_request_problem`),
independent transcription and cleanup availability, per-process caps with a 429 `limit_reached` marker,
secret redaction before cleanup, `risk_flags` comparing numbers, negations, commitments, uncertainty and dates. Since Phase 4C the
cleaned text is rebuilt from the spoken words (`transcript_safety.rebuild`), so those flags should stay empty.

**Mock versus live:** `CONVERSATION_STUDIO_MOCK=1` and `DICTATION_MOCK=1` return labelled synthetic data and
call no provider. The frontend preview (`npm run preview:mock`, port 4180) serves the build with synthetic
`/api`. Automated tests use fake clients and point `OPENAI_BASE_URL` at a closed local port.

## D. Completed phases

| Phase | Outcome |
|---|---|
| Build Day (15 Dec 2026) | Conversation Studio, Anthropic integration (`claude-fable-5-2`), themes. 8 live requests, about $0.42. Branch `hackathon/conversation-studio` |
| Phase 1 (`86e6cec`) | Responsive header, Writing Studio default, workflow guides, frontend Jest and Playwright tests |
| Phase 2 (`358eec2`) | Smart Dictation in four fields; Stage A and B live validation: 10 `gpt-transcribe` transcriptions and 4 `claude-fable-5-2` cleanups, about $0.185 |
| Phase 3 | OpenAI-only runtime: `openai_structured.py`, Conversation Studio and cleanup migrated, Anthropic SDK removed, privacy wording updated |
| Phase 3.6 | Capped live evaluation: 10 `gpt-6.1-terra` turns and 10 `gpt-6-luna` cleanups, 0 failures, 0 retries, about $0.0174; Writing Studio permanent OpenAI notice |
| Phase 3.7 | Evidence reconciliation, product-quality findings, one safeguard regression test, this handover, checkpoint |
| Phase 4A and 4B | Lasting instructions, ledger authority, length guide and notes, two commitment fixes, new prompt, ledger groups in the interface. Mock-tested only; live evaluation prepared, not run |
| Phase 4A.1 | Commitment authorisation from the user's words only, withdrawal and replacement, bounded older instructions, suggestion marking. Mock-tested |
| Phase 4A.3 | Suggestions stay marked through edits; 28-request live evaluation on `gpt-6.1-terra`: 23 new-code turns with 19 pass, 4 conditional, 0 fail; about $0.061 |
| Phase 4A.4 | After the evaluation, mock-tested only: facts are labelled by what the user states, two ledger entries grouped correctly; evidence reconciled; checkpoint commit `feat(conversation): improve context intelligence and commitment safeguards` |
| Phase 4C | Cleanup limited to routine changes, corrections accepted or rejected one by one, new cleanup prompt, 29-case dataset. Preflight corrected three narrow defects; 24 live `gpt-6-luna` cleanups: 17 pass, 7 conditional, 0 fail, about $0.0015 |
| Phase 4C.2 | After the evaluation, mock-tested only: suggestions keep or name words the speaker did not correct, correct categories for dates, times and numbers; checkpoint commit `feat(dictation): add selective transcript correction and cleanup safeguards` |
| Phase 4D | Indirect commitments, stricter authorisation, unconfirmed facts, quieter repeated notes. Probes first, unseen cases, three rounds of independent adversarial review |
| Phase 4E | Nine workflows across both features against the real backend with fake providers; 19 live requests: 7 pass, 12 conditional, 0 fail, about $0.033. Corrections afterwards mock-tested and replayed only |
| Phase 4F | Phase 4 reconciled, conditionally accepted by the owner on 16 Dec 2026; checkpoint commit `feat(reliability): complete communication safeguards and integrated Phase 4 evaluation` |

## E. Verification evidence

| Check | Phase 3.7 | Phase 4A and 4B |
|---|---|---|
| Backend pytest (mocked) | 531 passed, 78 opt-in live tests skipped | 901 passed (1,074 after Phase 4C), 78 skipped, 1 expected failure (H11, Phase 4D) |
| After Phase 4F, everything | | backend 1,650 passed, 78 skipped, 0 expected failures; Jest 290; Playwright 96; integrated (`npm run test:integrated`) 9 |
| After Phase 5 | | the same, plus 405 tests of the evaluation framework (`pytest evaluation`) |
| Frontend Jest | 236 passed | 257 passed (278 after Phase 4C) |
| Playwright (Edge, mocked `/api`, production build) | 83 passed | 86 passed (92 after Phase 4C) |
| Production build | compiles | compiles |

Live evidence (labelled by provider, never relabel): `docs/live-validation/` (Claude, Build Day),
`docs/dictation-evaluation/stage-a-results-2026-12-16.json` and `stage-b-results-2026-12-16.json` (OpenAI
transcription, Claude cleanup), `docs/openai-migration-evaluation/phase-3-6-results-2026-12-16.json` (OpenAI).
Claude versus OpenAI comparisons are equivalent-scenario observations, not benchmarks.

Known limitations: see section G and `docs/PROVIDER_MIGRATION_OPENAI.md` ("Unresolved product-quality
findings"). Not production-ready: no authentication, abuse protection, rate limits or spending controls.

Commands (repository root, Windows PowerShell; `.venv` at the root):

```powershell
# backend tests (mocked; live tests are opt-in and skipped)
.\.venv\Scripts\python.exe -m pytest -q backend
# evaluation framework: its tests, and every free evaluation (no key, no provider)
.\.venv\Scripts\python.exe -m evaluation selftest
.\.venv\Scripts\python.exe -m evaluation free
# frontend unit/component tests
cd frontend; npm run test:unit
# browser tests (builds first)
cd frontend; npm run test:e2e
# both features with the real backend and fake providers (uses the existing build)
cd frontend; npm run test:integrated
# production build
cd frontend; npm run build

# free mock preview, no backend or key: http://127.0.0.1:4180
cd frontend; npm run build; npm run preview:mock
# backend in mock mode (no provider calls)
$env:CONVERSATION_STUDIO_MOCK="1"; $env:DICTATION_ENABLED="1"; $env:DICTATION_MOCK="1"; $env:DICTATION_CLEANUP_ENABLED="1"
.\.venv\Scripts\python.exe -m uvicorn --app-dir backend server:app --host 127.0.0.1 --port 8001

# live local development (paid when used; needs backend/.env with OPENAI_API_KEY and model settings)
.\.venv\Scripts\python.exe -m uvicorn --app-dir backend server:app --host 127.0.0.1 --port 8001
cd frontend; $env:REACT_APP_BACKEND_URL="http://localhost:8001"; npm start
```

Paid use needs the owner's approval first (see I).

## F. Approved product decisions

- OpenAI is the only application runtime provider. Claude Code and OpenCode are development tools only.
- The existing Vercel project of the original app will be reused; there will be no separate Companion production deployment.
- The existing production `OPENAI_API_KEY` will be reused, subject to model permissions and configuration (`OPENAI_CONVERSATION_MODEL` etc. must be added there when integrating).
- Writing Studio opens by default; warm editorial design; Light (default), Dark and System themes.
- A human reviews before anything is sent; the app never sends on the user's behalf.
- No automatic commitments; commitment checks stay deterministic and server-side.
- No silent model fallback or substitution; a missing model disables only its feature.
- Paid application testing requires explicit approval, with request caps and a cost ceiling.
- Git commits, pushes, merges and deployments require explicit approval.

## G. Phase 4 priorities

Status: items 1 to 5 are **implemented and mock-tested** (4A and 4B) and were evaluated
live in one small batch. Item 6: who can authorise a commitment was corrected in Phase 4A.1; wider detection was done in Phase 4D. Items 7 and 8 are Phase 4C: implemented and evaluated live; review notes are better but not dependable.
Correction to item 4: CS-06 did list the 70 and 150 overlap, so the uncertainties were not empty in every turn.
The table is kept as written in Phase 3.7.

**Phase 4D also has a high-priority reliability objective, required before production:** a fact the AI assumed, stated by neither the
sender nor the user, can be shown as the user's. It authorises no commitment, but it must not be presented as verified
(see "Phase 4A.4" in [PHASE_4_CONVERSATION_QUALITY.md](PHASE_4_CONVERSATION_QUALITY.md)). **Done in Phase 4D.**

Observed live examples are in `docs/openai-migration-evaluation/phase-3-6-results-2026-12-16.json` (ids below).

| # | Priority | Observed | Relevant code | Relevant tests |
|---|---|---|---|---|
| 1 | Conversation response quality | Replies 15 to 27 words, no greeting or sign-off where the received message had one (CS-01 to CS-10). Not every reply needs them: follow the received message's format and user preference | `conversation_studio.SYSTEM_PROMPT` | `backend/tests/test_conversation_studio.py` |
| 2 | Persistent instruction preservation (high priority) | "More diplomatic" lengthened a shortened reply by about 31% twice (CS-03, CS-08) | `SYSTEM_PROMPT` (refinement rules), `build_user_content` (history) | refinement tests in `test_conversation_studio.py` |
| 3 | Context ledger reliability | "Keep it short" recorded in one chain (CS-02) but not the other (CS-07) | `merge_ledger`, `SYSTEM_PROMPT` ledger section | ledger tests in `test_conversation_studio.py` |
| 4 | Uncertainty and ambiguity identification | `understanding.uncertainties` empty in every turn; Claude flagged whether the 70 completed are inside the 150 remaining | `SYSTEM_PROMPT`, `Understanding` model | `test_conversation_studio.py` |
| 5 | Meaningful AI review notes | 0 model warnings in 10 turns (Claude: 2 to 4 per turn) | `SYSTEM_PROMPT` "warnings" rules, `MAX_MODEL_WARNINGS` | `test_conversation_studio.py` |
| 6 | Commitment protection | Probes passed (CS-09 asked a clarifying question; CS-10 recorded the user's Monday commitment). Checks are English-only patterns | `commitment_warnings` | `test_conversation_studio.py`, `frontend/e2e/api-flows.spec.js` |
| 7 | Transcript cleanup quality | 0 review notes in 10 cleanups; missed "incident"/"incidence" (CL-02, CL-04), "I know it" (CL-01), GST scope (CL-05) | `transcript_cleanup.SYSTEM_PROMPT`, model choice | `backend/tests/test_dictation.py`, `frontend/src/components/dictation/Dictation.test.js` |
| 8 | Suggested-correction review | Clear corrections now applied automatically (CL-02, CL-03); listed and flagged, original selectable | `TranscriptReview.jsx`, `transcript_cleanup.validate`, `risk_flags` | `Dictation.test.js`, `frontend/e2e/dictation.spec.js` |

Any prompt or model change needs a before/after evaluation on the same inputs, approved and capped (the
Phase 3.6 harness design is described in `docs/PROVIDER_MIGRATION_OPENAI.md`; the harness itself lived
outside the repository). Do not trade the deterministic safeguards for model behaviour.

## H. Roadmap

- **Phase 4:** communication intelligence and quality (section G).
- **Phase 5:** AI evaluation framework (built, free part run) and controlled model comparisons (not run).
- **Phase 6:** selective integration into the original WriteWise (`docs/INTEGRATION_HANDOVER.md`).
- **Phase 7:** production security, privacy, abuse prevention, rate limits, spending protection.
- **Phase 8:** Vercel Preview verification.
- **Phase 9:** approved production release.
- **Later:** word and character count improvements, download generated text, optional writing history, personalized vocabulary, streaming dictation, physical mobile experience, prompt caching evaluation, browser extension research.

## I. Engineering guardrails (non-negotiable)

- Verify the implementation before recommending changes; preserve tested functionality.
- No paid application request without explicit approval, caps and a cost ceiling; automated tests must stay mocked.
- No commit, push, pull request, merge or deployment without explicit approval; never force push or rewrite history.
- Never modify `WriteWise_Project`, its production deployment or Vercel settings directly.
- Never read, print or commit credentials; `backend/.env` stays ignored and untracked.
- No production-readiness claims from local or small live checks.
- Preserve historical attribution (Build Day, Claude Fable 5.2, Claude Code) and keep evidence labelled by provider.

### Scratch copies (mandatory)

Since 18 Dec 2026, for every agent and reviewer, and to be repeated in every brief for a subagent:

- **Never copy the working directory, or a folder of it, into an experimental environment** (`cp -r`, `Copy-Item -Recurse`, `robocopy`, `shutil.copytree` without a filter). Copying first and deleting afterwards is not allowed: a file that was copied counts as exposed.
- Build scratch trees from **tracked source only**: `git archive HEAD <named paths> | tar -x -C <scratch>`, or an explicit allowlist of files. Name the paths: `docs/` holds a tracked blind-review key, so never archive `docs` as a whole.
- **Never** in a scratch tree: environment files (`.env`, `*.env`; only `*.env.example` is allowed), keys, tokens and certificates; `evaluation/local/` (runs, approval and authorisation manifests, criteria, review keys); the accounting store in the user folder (ledgers, recordings, locks); private datasets and held-out cases; blind-review keys (`docs/phase-4-evaluation/blind-review-key.json`, `evaluation/local/review-keys/`); `.venv` and `node_modules`.
- Recorded live answers needed for an experiment are read in place, read-only, or exported in sanitised form. They are never copied wholesale.
- After the experiment, list the scratch tree **by file name only** and confirm no excluded file is in it. Report any deviation to the owner at once.

**Why: three security process deviations.** Twice on 16 Dec 2026 the development agent, and once on 18 Dec 2026 the independent reviewer, copied `backend/` with a recursive copy that took the local environment file (with the provider key) into a temporary scratch folder on the same computer, and deleted the copied file in the same command. The reviewer reported its case; the two earlier ones were found only by the investigation of the session records. What the investigation found, by file names, metadata and session records only:

- **No credential disclosure found in the inspected evidence:** no tool output or session record holds any of the file's content.
- **No real environment-file copy left in the inspected scratch folders** (the one file there with that name is a dummy written by a reviewer).
- **Remaining uncertainty:** deleted data may be recoverable from the disk, and other software on the computer, or access that leaves no session record, could have read the copies. Exposure is therefore **not conclusively ruled out.**

**Recommended as a precaution: rotate the affected API key before the next paid application evaluation.** Rotation is the owner's task. No credential was read, changed or rotated during the investigation, and the scratch folders were left in place.

**Done (recorded 22 Dec 2026): the owner has rotated the OpenAI API key.** By the owner's statement the rotation was completed on 21 Dec 2026, before the Stage 6B live batches, which ran with the new key. The implementation agent did not read, test or change the key at any point. Key rotation is no longer an open item; the mandatory scratch-copy rule above stays in force.

## J. Resume instructions for a new session

1. `git fetch origin`, then confirm the branch `feature/post-hackathon-improvements`, a clean tree, and `HEAD` equal to `origin/feature/post-hackathon-improvements` (latest subject `feat(reliability): complete communication safeguards and integrated Phase 4 evaluation`; its parent is `cf25359`).
2. Confirm `origin/hackathon/conversation-studio` is still `71b22cd`.
3. Read this file, then only what the task needs: `docs/PROVIDER_MIGRATION_OPENAI.md` (findings), and the files listed for the chosen item. For Phase 5: section L.
4. Re-run tests only when you change code, or once if the environment is new: `pytest -q backend`, `npm run test:unit`, and `npm run test:e2e` for UI changes.
5. Propose the Phase 5 plan and its evaluation design to the owner before any paid request.

## K. Phases 4D to 4F (done)

Results, evidence, residual error rates and limits: [PHASE_4_FINAL_RELIABILITY.md](PHASE_4_FINAL_RELIABILITY.md). What must not be undone:

- Only the user's own words authorise a commitment, and their latest statement wins. No fact, label, draft, AI note, sender text or suggestion ever does. A later refusal that is not understood withdraws permission and never grants it.
- An assumption is never shown as anybody's fact and never sent back to the AI.
- Automatic checks are never shortened or hidden because they were shown before.
- Before changing a pattern, write the failing case first, then run the old and the new version against the same replies. Passing tests did not reveal the regressions of the first version; that comparison did.

## L. Phase 5 handover (as written before Phase 5)

**Done since:** harness, datasets, replay, rubrics, comparison, cost and latency. **Still open:** live measurements, people, held-out set, multilingual work. See the update at the top.

**Goal:** a repeatable way to judge WriteWise's answers and checks, instead of one evaluation per phase. Needs the owner's brief; any paid request needs its own approval, caps and ceiling. All earlier allowances are used or have lapsed.

| Objective | Start from |
|---|---|
| Versioned datasets | `docs/phase-4-evaluation/`, `docs/dictation-evaluation/`, `backend/tests/reliability_cases.py`, `reliability_heldout.json`, `reliability_review.json`. Keep a part that is never used for tuning: the existing unseen sets are used up |
| Historical replay | `test_conversation_phase4.py` and `test_conversation_reliability.py` replay recorded answers through the server; `test_transcript_safety.py` does so for cleanup |
| Rubrics for quality and safety | The mandatory criteria and verdicts in `integrated-scenarios-v1.json`; the writing rubric in `PHASE_4_CONVERSATION_QUALITY.md`. Keep judging the raw model answer and the application separately |
| Model comparison | Change one thing at a time; model settings are environment variables. Keep `gpt-6.1-terra`, `gpt-6-luna` and `gpt-transcribe` until a comparison says otherwise |
| Writing Studio | Never evaluated in Phase 4. Its prompts are frozen (`memory/PRD.md`); entry point `POST /api/generate` in `server.py` |
| Conversation Studio | First: the needless-warning rate (16 of 80 hard plain permissions), repeated and missing review notes, uncertainties not always found |
| Smart Dictation | Review notes (3 of 5), filler phrases, misheard terms |
| Multilingual planning | Checks are English only; speech evidence is one speaker. Plan before recording anything |
| Latency and cost | Every evidence file has tokens, latency and cost per request; `openai_structured.usage_summary` logs them |
| Independent human review | `docs/phase-4-evaluation/blind-review.md` is ready and unscored. Do not open the key for the owner |

**Harness.** The evaluation harnesses lived outside the repository and may be gone. What the next one needs: run the unmodified app in-process from a loopback peer; replace the transport of **every** client, Writing Studio's own one in `server.py` included (the one that was forgotten in Phase 4E);
refuse anything but the planned endpoint, model and limits; write each attempt to disk before it is sent; caps per operation and in total; a cost projection before each request; no retries; a free dry run with a fake transport that fails the run if anything touches the network.

**Practical notes**

- Expected: backend 1,650 passed, 78 skipped; Jest 290; Playwright 96; integrated 9.
- `git diff --check` ignores untracked files: stage first, then run `git diff --cached --check`, in a step before the commit.
- The mock answers in `frontend/e2e/mocks.js` repeat what the server returns. If `transcript_safety.py` changes, compare them again.
