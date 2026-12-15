# Provenance

This document records where the code in this repository came from, what was changed before WriteWise Companion work began, and what was not changed. It contains no credential values.

## Development history

| Period | What happened | Evidence in Git |
|---|---|---|
| April to June 2026 | WriteWise was generated and iterated on the Emergent platform. | 21 commits authored by `emergent-agent-e1` ("Initial commit", "auto-commit for ...", "Auto-generated changes") |
| September to October 2026 | The author migrated WriteWise off Emergent to a standalone React + FastAPI + OpenAI application, deployed it on Vercel, hardened it and added Prompt mode. | 12 commits authored by Garvit Mathur, ending with the merge of `feature/prompt-mode` |
| 15 December 2026 | WriteWise Companion work started from that codebase during the Claude Fable 5.2 Build Day. | Everything after the sanitized baseline below |

WriteWise Companion is a separate repository and deployment. The original repository (`tymepas/WriteWise_Project`) and its production deployment were not modified.

## Baselines

| | Commit |
|---|---|
| Original baseline (in `tymepas/WriteWise_Project`) | `0a1f35e2ecb526b1174fa7ecc5b1140cfcf544d2` |
| Sanitized baseline (first commit state published here) | `25e4ed55d9da75e578375980c07b7fb2a796fb07` |

The sanitized baseline is the original baseline with one credential removed from two historical file versions. The relationship is exact:

- Both have the same 33 commits, in the same order, with the same authors, dates and messages.
- The file tree at both baselines is byte-identical (Git tree `57ef127dd3ba591e03faba8f81749c059843339a`). The credential was already absent from the latest files, so no current file changed.
- Two historical commits differ in content: one line of `memory/PRD.md`, where the credential was replaced with the marker `[REDACTED-EMERGENT-KEY]`.
- 28 commits have new hashes because a commit's hash depends on its ancestors. The 5 oldest commits are unchanged.
- The rewrite dropped GitHub's signature from the pull-request merge commit, so that commit no longer shows as verified.

## Historical credential remediation

A secret scan before the first push found an Emergent Universal LLM key written inline in an early version of `memory/PRD.md`. It had been removed from the file the same day in April 2026 but stayed reachable in history.

- **Action:** on 15 December 2026 the key was replaced in history with `git-filter-repo` 2.47.0 (`--replace-text` with a pattern rule), in this repository's local clone only, before anything was pushed.
- **Not done:** the original repository's history was not rewritten and still contains the key.
- **Still required:** removing a key from history does not revoke it. The key must be revoked at the provider if it is still active.

## Legacy Emergent artifacts removed

Removed in the first change after the sanitized baseline. None was used at runtime.

| Item | What it was |
|---|---|
| `frontend/plugins/health-check/` and its wiring in `frontend/craco.config.js` | Dev-server health endpoints for the Emergent preview environment, off unless `ENABLE_HEALTH_CHECK=true` |
| Inline error-suppression script in `frontend/public/index.html` | Workaround for a `DataCloneError` raised by the Emergent preview tooling |
| `design_guidelines.json` | Design brief addressed to Emergent's build agent, describing an early four-mode layout; referenced by nothing |
| `tests/__init__.py` | Empty scaffold package; the real tests live in `backend/tests/` |
| `.gitignore` template entries (`chainlit`, `agenthub`, `android-sdk`) | Entries for tools this project never used |

The application had already stopped depending on Emergent services in September 2026: no Emergent SDK, API, environment variable or hosted service is used by the code.

## Preserved

- All ten writing modes and their prompts, unchanged.
- The OpenAI integration, the FastAPI backend, request validation and error handling.
- Secret redaction (`backend/secret_redaction.py`).
- The frontend design system, components and styles.
- All existing tests.
- The Vercel configuration, at the start of the event. `vercel.json` was later removed in commit `71b22cd` because the submission was demonstrated on localhost only; it remains in the original repository.
- The historical notes in `README.md` ("Provider Migration Note") and `memory/PRD.md` that describe the Emergent origins.

## Reused by WriteWise Companion

WriteWise Companion builds on the existing React application shell, design tokens and UI components, the FastAPI application, the secret-redaction module, the test conventions and the Python layout of the Vercel deployment (`api/`). The existing writing tools remain available as the Writing Studio. New event work is added on top and is identifiable as every commit after the sanitized baseline.

## Security limitations

- The history scan was a local pattern-based scan (provider key formats, private keys, tokens, and secret-looking assignments). It can miss unusual, split or encoded secrets, so it does not prove the history is free of secrets.
- The API endpoints are unauthenticated and the application has no rate limiting of its own. It is not deployed, so no platform rate limit or provider spending limit is configured for it. Today the only bounds are the per-request input limits, output caps and timeouts. A public deployment needs a platform rate-limit rule and provider spending limits first (see "Before exposing it publicly" in `docs/INTEGRATION_HANDOVER.md`).
- Text sent to the writing tools is processed by third-party AI providers. Do not paste confidential material.
