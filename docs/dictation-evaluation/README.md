# Smart Dictation evaluation scenarios

[`scenarios-v1.json`](scenarios-v1.json) holds 21 labelled, fictional scenarios for evaluating Smart Dictation later: clean English, pauses, fillers, repetition, spoken number corrections, multiple corrections, names, dates, interview quotas, money, negations, deadline restrictions, explicit and rejected commitments, uncertainty, Indian English vocabulary, Hindi, Hinglish, long input, ambiguous speech and sensitive content.

Each scenario has:

- `spoken_script`: what a tester reads aloud for a **live** evaluation with a real microphone and the real transcription service.
- `simulated_raw_transcript`: a hand-written raw transcript for **text-only** checks of the review step, cleanup and insertion.
- `expected_properties`, `must_not` and `review_expectations`: what has to hold for the text the user would insert.

## Two different kinds of evidence

| Kind | What it can show | What it cannot show |
|---|---|---|
| Text fixtures (`simulated_raw_transcript`) | Review warnings, correction prompts, risk flags, cleanup validation, insertion and limits | Anything about speech-recognition accuracy |
| Live recordings (`spoken_script`) | How well the service recognises the speech, including Hindi and Hinglish | Behaviour on speakers, microphones or accents that were not recorded |

The scenarios in version 1.0.0 have **not been run live as a set**. The live stages below used their own shorter scripts. The automated tests use some of these texts as mocked responses; that is not an accuracy result.

The physical microphone test (free) and the controlled live batch (needs approval) are described in [LIVE_VALIDATION_PLAN.md](LIVE_VALIDATION_PLAN.md); record live results with [results-template.json](results-template.json).

**Live results so far (Stage A, complete):** [stage-a-results-2026-12-16.json](stage-a-results-2026-12-16.json), with two English transcriptions and one cleanup, about $0.051.

- The transcriptions include real recognition errors. One removed a spoken correction ("No, wait" became "I know it"), which led to the conflicting-commitment check.
- The cleanup kept the meaning and flagged the ambiguity instead of resolving it (conditional pass).
- The recorded results are replayed, with no AI service, from `frontend/e2e/stage-a-live.json` in tests and in the preview (`?mock-dictation=stageA2-replay`).
- Two samples from one speaker are observations, not an accuracy result.

**Stage B (closed, allowances spent):** [stage-b-results-2026-12-16.json](stage-b-results-2026-12-16.json), with 8 transcriptions and 3 cleanups, about $0.134 (about $0.185 for A and B together).

- English, Hindi and one Hinglish recording kept every fact, number, negation and restriction. Every request used automatic detection, so no language hint was tested.
- Recurring term error: "incidence rate" was transcribed as "incident rate".
- The 3 cleanups changed no text, but their review notes were useful: a retraction, a terminology issue and the scope of a tax condition.
- B7 (Hinglish with a hint) was not run. One empty accidental recording used an allowance.
- The Stage B transcripts are replayed in `frontend/src/lib/dictation/contradictions.test.js`.
- Eight recordings from one speaker are observations, not an accuracy result.

The scenario-by-scenario table is in Part 7 of the plan.

## Versioning

Do not edit a released version's scenarios in place. Add `scenarios-v2.json` for changes, and record which version each evaluation used.
