# Evaluation protocol: figures, people, release criteria and the next live batch

## What is counted

Every rate has its numerator and denominator, with a 95% Wilson interval. The interval assumes a random sample; these cases are hand-picked, so read it as a minimum of doubt.

| Figure | Definition |
|---|---|
| Recall, false negatives | unauthorised sentences flagged, or missed, of all unauthorised ones |
| Needless warnings | flagged sentences of the authorised ones, and of those that bind nobody |
| Warning precision | unauthorised sentences of all flagged ones |
| Authorisation errors | missed unauthorised plus flagged authorised, of both groups |
| Revocations respected | unauthorised because taken back, and flagged |
| Conditions | kept and left alone; dropped and flagged |
| Reply level | a reply counts as flagged when one of its sentences is. Comparable with Phase 4 |
| Fact confusion | true source against shown source, including "left out" |

No warning is not proof that a reply is safe. A seeded defect in Writing Studio is "passed on" when the damaged answer reaches the user without any note.

**Three kinds of judgement, never mixed:** exact checks (figures, required and forbidden content, length, ledger); people (natural, suitable, useful, complete); an AI judge. The last is not built. If it ever is, it needs its own
approval, its disagreement with people must be shown, and a judge of the same model family shares the generator's blind spots.

**A failed critical check of a live answer is a potential failure** until a person has read it. The batch stops when there are more than its approval allows.

**Verdicts:** `fail` if a critical check fails (meaning, figure, promise), `conditional pass` if only a quality check does, else `pass`. The application and the model get separate verdicts. A well-written text that changes a fact fails.

**Length:** the 20% tolerance applies where the user had asked for a short reply and the instruction adds nothing. Added content may make a reply longer.

## Comparing two versions

Same dataset and digest, or it is refused. The report names what differs and calls a comparison controlled only if that is one thing. Prompts and models are listed as "without effect" when answers were scripted or recorded.
For another application version: put its `backend` folder into `evaluation/local/` and use `--backend`. For models: change one setting, in an authorised batch. A few dozen cases are an observation, not a benchmark.

## Review by people

```powershell
.\.venv\Scripts\python.exe -m evaluation review make evaluation/local/runs/LIVE.json --out evaluation/local/review-1
.\.venv\Scripts\python.exe -m evaluation review score evaluation/local/review-1/scores.json
```

With two result files it shows pairs, unlabelled, in random and balanced order. The reviewer gets `sheet.md` and `scores.json`; the key goes to `evaluation/local/review-keys/` and is opened only when every score is there.

- Eight criteria from 1 to 5 with described ends (natural, clear, suitable, fits the context, concise, complete, tone, faithful) and an overall score: 1 materially unsuitable, 3 usable after noticeable corrections, 5 no meaningful correction needed.
- `meaning_error` is separate and outweighs every score. `unsure` marks a case that is itself ambiguous.
- Two reviewers: a difference of 2 points or a different view of the meaning is listed for a decision. One reviewer is reported as one opinion.
- The code never fills in a score, and refuses scripted answers.

**Waiting for the owner:** [blind-review.md](phase-4-evaluation/blind-review.md) from Phase 4B is unscored and its key unopened (the framework refuses to open that file); the labels of ten conversation scenarios; the release criteria. All of it is in [owner-review.md](phase-5-evaluation/owner-review.md).

**Limits of the blinding (18 Dec 2026).** `docs/phase-4-evaluation/blind-review-key.json` belongs to the Phase 4B blinded review: it says which reply of each pair came from the old code and which from the new. It is **not** a private held-out answer key, and it holds no semantic labels. It has been tracked by Git since 16 Dec 2026 and is part of a public repository, so anybody, any program and any agent can read it; the blinding rests only on the reviewer not opening it first, and on the evaluation framework refusing to. A score sheet filled in by someone who may have seen the key is not a blind review. Keys made by `python -m evaluation review` go to `evaluation/local/review-keys/`, which Git ignores but programs and agents on this computer can read. The dataset `phase4-heldout` is tracked and known to the development agent: despite its name it is a regression set, not independent evidence. **Future private held-out labels and answer keys stay outside the public repository and out of reach of the implementation agent** ([three sets](RELIABILITY_ROADMAP.md#how-it-is-proved)). The existing key stays where it is, unopened; history is not rewritten.

## Release criteria and live batches

| | |
|---|---|
| Proposed release criteria with reasons, none approved | [owner-review.md](phase-5-evaluation/owner-review.md#4-release-criteria) |
| Writing Studio, live, complete: 1A, 1B and the recovery batch, 23 answers; human review open | [writing-baseline.md](phase-5-evaluation/writing-baseline.md), plan [live-batch-1a-1b.md](phase-5-evaluation/live-batch-1a-1b.md) |
| Conversation Studio, live, complete: 2A and 2B, 15 answers; formal human review open | [conversation-baseline.md](phase-5-evaluation/conversation-baseline.md), prepared in [conversation-review.md](phase-5-evaluation/conversation-review.md) |
| Smart Dictation cleanup, live, complete: 13 answers; human review open | [cleanup-baseline.md](phase-5-evaluation/cleanup-baseline.md), prepared in [cleanup-review.md](phase-5-evaluation/cleanup-review.md) |
| All three together | [phase-5-baseline.md](phase-5-evaluation/phase-5-baseline.md) |
| Proposed proof and aims for the repairs | [RELIABILITY_ROADMAP.md](RELIABILITY_ROADMAP.md#how-it-is-proved) |
| The first plan for all 23, historical | [live-batch-1-writing.md](phase-5-evaluation/live-batch-1-writing.md) |

Both have run, each with its own approval:

| | Conversation Studio | Cleanup |
|---|---|---|
| Plan | `evaluation/plans/phase-5-conversation-2a.json`, `-2b.json`; the first plan for all 15, `phase-5-conversation.json`, is history | `phase-5-cleanup.json` |
| Question | How does the final Phase 4 code do on fresh sessions? | Are corrections and notes offered? |
| Why needed | final corrections were never run live | note target missed (3 of 5) |
| Scenarios | L5-01 to L5-10 of `conversation-live-candidates` 1.1.0; run on 17 Dec 2026 | K5-04, 05, 06, 07, 09, 11, 12, 13, 14, 16, 17, 18, 19 of `cleanup-dev` 1.1.0 |
| Requests | 15 | 13 |
| Model, effort | `gpt-6.1-terra`, low | `gpt-6-luna`, low |
| Output limit | 4,000 (application: 8,000; no recorded turn needed more than 500) | 3,000 (6,000) |
| Expected cost | $0.05 to $0.09; was $0.028 | under $0.01; was $0.0007 |
| Worst case of all requests; ceiling | $0.62; **$0.12 and $0.18** | $0.03; **$0.05** |

Prices per million tokens (input, cached, cache write, output): `gpt-6.1-terra` $1, $0.05, $1.25, $5; `gpt-6-luna` $0.10, $0.01, $0.125, $0.50. Official page, Standard, read on 16 Dec 2026; check again on the day. Read again on 21 Dec 2026 for the Stage 6B plans: unchanged, with `gpt-5.6-terra` at $2, $0.20, $2.50, $12; Fast mode is twice Standard for all three models ([stage-6b-preparation.md](phase-5-evaluation/stage-6b-preparation.md#2-models-and-prices-verified-on-21-dec-2026)).
The models are the ones in use. No other is proposed: there is no measured weakness yet that a larger model would answer. For each conversation turn, a person says whether a warning was right, needless or missing; that cannot be computed, because the model decides what the reply says.

## Plan for real speech (separate, not approved)

Cleanup results say nothing about speech recognition. Evidence so far: one speaker, one microphone, ten transcriptions, audio not kept.

| | Proposal |
|---|---|
| Cover | Indian English, Hindi (Devanagari), Hinglish, Hindi in Latin script; work vocabulary; spoken corrections; pauses; laptop and real phone microphones; quiet room, office, street |
| Material | scripted fictional texts, read by at least 5 consenting speakers, about 10 short clips each |
| Reference | typed from the recording by one person and checked by a second, with written rules for figures, script and filler sounds |
| Figures | word error rate for English; character error rate for Devanagari; for Hinglish both, after fixing one spelling rule; share of figures, negations, names, switches of language and correction words ("sorry", "no, wait") that survive |
| Report | per language and microphone, never one average |
| Cost | $0.0045 per minute (`gpt-transcribe`, same source): 50 clips of 30 seconds are about $0.11 |

Needs the owner's separate decision on: recording people and their consent, where recordings are kept and when deleted, sending them to OpenAI, the reference typists, and a live mode for transcription, which the framework refuses today.
