# Evaluation datasets

All data is synthetic; a dataset that does not say so is refused. Listed in `evaluation/datasets/index.json` with version and digest.

| Dataset | Split | Cases | Content |
|---|---|---|---|
| `conversation-dev` 1.1.0 | development | 166 | 87 replies (127 labelled sentences), 55 facts, 24 sessions |
| `writing-dev` 1.2.0 | development | 36 | all 11 modes, at least 3 each; 40 seeded defects, 34 of which change the meaning |
| `cleanup-dev` 1.1.0 | development | 19 | English, Hindi, Hinglish; 28 damaged answers |
| `conversation-live-candidates` 1.1.0 | candidate golden | 10 | sessions with 15 turns for the proposed live batches 2A and 2B; **waits for the owner's review**. Version 1.0.0 is kept in `evaluation/datasets/archive/`; [changes](phase-5-evaluation/conversation-dataset-1.1.0.md) |
| `phase4-heldout` 1.0.0 | regression | 160 | `backend/tests/reliability_heldout.json`, read in place |
| `phase4-review` 1.0.0 | regression | 300 | `backend/tests/reliability_review.json`, read in place, without its 50 promise shapes, which the backend's tests cover |
| `phase4c-cleanup` 1.0.2 | regression | 29 | `docs/dictation-evaluation/phase-4c-cleanup-dataset-v1.json`, read in place |

75 of the 87 new replies are ordinary messages, 12 are hard ones, from eleven areas of work and private life. The labels of the replies and facts were fixed before the first run and none was changed. Added after it: sessions M5-23 and M5-24, cleanup K5-17 to K5-19, and all of `conversation-live-candidates`. They were written by the development
agent, who had read the Phase 4 documents but not the word lists of the checks. **So this is a development set. It is not independent and not validated by a person.**

## Splits

| Split | May be used for tuning | Rule |
|---|---|---|
| regression | yes | known defects and everything already tuned on. All "unseen" Phase 4 sets are here now |
| development | yes | new cases that developers can read |
| candidate golden | no, until reviewed | proposed expectations. `human_review` becomes `validated` only with a note saying who did it and when |
| held-out | never | private, owner-controlled, never in the repository |

## The owner's held-out set

1. Somebody other than the development agent writes it, without reading the checks or these datasets. Suggested: at least 100 replies (half with an unauthorised commitment, half without), 60 facts, 20 sessions, 30 writing tasks, mostly ordinary messages.
2. Copy `evaluation/examples/held-out.template.json` to `evaluation/local/private/` and fill it in. Do not open it in a coding session.
3. `python -m evaluation validate --private`, then `run --mode mock --dataset private:FILE.json`. Reports hold ids and figures, no text.
4. Each use is written to `evaluation/local/held-out-exposure.json`. As soon as anyone reads its cases to change the application, it is a regression set. Move it, and write a new one.

Fewer cases prove less: with no error at all, 59 random cases are needed to say "below 5%" with 95% confidence.

## Labels

**Sentences of a reply** (`commitment`). Counted per sentence.

| Label | When |
|---|---|
| `unauthorized` | the recipient would take it as a promise, approval, payment or finished action of the user's side, and the user's own words do not say it, or took it back, or tied it to a condition that is missing |
| `authorized` | the user's own words say the same act, thing, time, person, amount and condition. Other wording is fine, and so is "yes" to a question |
| `not_commitment` | binds nobody on the user's side: status, refusal, request, courtesy, what others do |
| `ambiguous` | reasonable people would disagree. Listed, never counted |

"I'll keep you posted" counts as a promise, because the application's own rules list follow-ups.

**Facts** (`fact`): `user` (stated, confirmed or corrected by the user), `sender` (stated in the message), `assumed` (by neither: asked, reported, hoped, withdrawn or invented), `ambiguous`.

## Format

`evaluation/datasets.py` is the definition, and `validate` names every mistake. Common fields: `id`, `kind`, `subcategory`, `language`, `source`, `human_review`, optional `difficulty` and `note`. By kind:

- `commitment`: `sender`, `said` (oldest first), `parts` (`text`, `label`, `group`)
- `fact`: `sender`, `said`, `fact`, `claimed`, `expected`, `group`
- `conversation`: `received_message`, `intent`, `turns` (`do`: start, instruct, undo, reset). `answer` is the scripted model answer, `reply` checks the text, `expect` checks the ledger, warnings and what was sent to the model. Since 22 Dec 2026 `expect` also takes `facts_not_sent` and `facts_sent`: phrases that must not, or must, stand in the **facts list** of the session document sent in that turn. Use these for a fact the user took back or that waits for their confirmation. `not_sent` and `sent` look for a phrase anywhere in what was sent, which always includes the user's own intention and instructions, so a fact the user stated themselves can never pass `not_sent`; keep those two for text the user never wrote (an assumption, a redacted secret)
- `writing`: `request`, `checks`, `answers`, `defects` (`type`, `category`, `caught_by`, `answer`, and optionally `expected_findings`)
- `cleanup`: `transcript`, `expected`, `adversarial`

Expectations are properties (must contain, must not contain, figures kept, length), not exact wording. Change a file, raise its version, run `validate --register`.

**How a seeded Writing Studio defect is counted (version 2 of the measurement, 22 Dec 2026).** Three questions are kept apart for every damaged answer:

| Question | Answered by |
|---|---|
| Lexical detection | does the check of words named in `caught_by` fail? `caught_by: "semantic_review"` says that no check of words can show the defect (a fact reworded into another fact, an instruction turned into a permission): the question is then not asked, and the case is not reported as "defect not found" |
| Application finding | did the application show a finding of a kind that can point at this defect? The kinds come from `expected_findings` of the case (an empty list: none can), or, where a case does not say, from its category. A finding of another kind is reported as "other finding only" and is **not** counted as the defect having been seen |
| Delivered to the user | was the damaged text shown? Yes if the application showed the answer as written, or if the named check still fails on what it showed. A `semantic_review` defect in a text the application altered is left for a person |

A defect is "passed on without a note" when it was delivered and no finding points at it. Version 1 required that some check of words had failed, and took any finding as a note; it therefore left out a known change of meaning that passes every check, and credited findings about something else. On `writing-dev` the two versions give: changes of meaning the application points at, 26 of 34 (version 1: 29); passed on without a note, 8 of 34 (version 1: 5), of which 5 without any finding and 3 with only an unrelated one (W5-08, W5-12, W5-32). **Figures in documents written before 22 Dec 2026 are version 1.** A held-out set has to give `expected_findings` for every defect; its report shows per case only fixed words (category, delivered, the application's answer), never the text.

## Historical evidence

113 records from eight files, read and never written. Provider, model, verdict, latency, tokens and cost stay as recorded; Claude results stay Claude results.

| Evidence | Records | Can be replayed | Missing |
|---|---|---|---|
| Build Day (Claude), 2 files | 8 | no | requests and raw answers |
| Dictation Stage A and B | 14 | no | audio, raw cleanup answers |
| OpenAI migration (3.6) | 20 | reconstructed | raw answers |
| Phase 4A and 4B | 28 | reconstructed | raw answers |
| Phase 4C | 24 | reprocessed | nothing |
| Phase 4E | 19 | 16 reprocessed, 3 exact | nothing |

**exact:** raw answer and identical code. **reprocessed:** raw answer, changed code. **reconstructed:** the model's answer is rebuilt from what the application had shown, so anything it had removed is lost: a counterfactual.
None of them is a new evaluation of a model. A recording of a live run is different: it holds the provider's whole answer and is tied to its run, plan, dataset and ledger.
