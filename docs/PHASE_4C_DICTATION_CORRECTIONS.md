# Phase 4C: transcript cleanup and suggested corrections

Status (16 Dec 2026): **implemented, mock-tested, checked in a browser with a fake microphone, and evaluated live with 24
text-only cleanup requests (results below). Conditionally accepted by the owner: three of the four criteria set beforehand were met,
the one for review notes was not. Not deployed.** Two corrections made after the evaluation (Phase 4C.2) are mock-tested only.
Models, credentials, limits, the recording pipeline and Conversation Studio are unchanged.

## Corrections after the live evaluation (Phase 4C.2)

**Mock-tested only; no request was sent for them.** The recorded results and verdicts are unchanged: T02, T04 and N20 stay conditional passes,
and the live responses did contain both defects. The file hashes in the evidence identify the evaluated code, which is therefore not exactly the committed code.
The evidence was checked again against the raw harness records: 24 unique request ids, one attempt each, and no difference in any recorded field.

**1. A suggestion could drop a word the speaker had not corrected.** For "70 interviews today. Actually, sorry, we completed 75 interviews" the model
proposed "75 interviews". Every check passed, because they asked only whether the replacement adds something unsaid, never what it leaves out. Now:

- *Kept, where that is certain:* the proposal is the second version exactly as spoken, right after a correction marker ("sorry", "actually", "no", "I mean", "matlab", "नहीं"), and has the
  same shape as the start of the first version, differing only in a figure or date. The rest of the first version is then added in the speaker's words: "75 interviews today", "₹600 excluding GST", "600 rupees if approved".
  Not done if the speaker then gives a new detail of the same kind ("... 75 visits tomorrow"), or if the rest contains a "not".
- *Named, in every other case:* the suggestion stays as proposed and shows "Also removes: "estimated", "project", "budget". Accept only if that is meant."
  A lost condition, hedge or "not" is always named; another condition never makes up for it.

Nothing is applied without Accept, as before. Small words without content of their own ("the", "we", "ko") are not named. Kept words are never invented, but word order is the spoken one, so the result can read less smoothly.

**2. Some corrections were labelled "Yes or no".** In "12 March, no, 14 March" the "no" announces the correction, and it was counted as a lost negation (N07, N18; T03 too). The category now compares the two versions and
leaves the marker out. A "no" or "not" that refuses something still gives "Yes or no"; "nahi" counts as a marker only if the second version says at least as much as the first, because it also ends a refusal ("jama nahi").
Clock times are now shown as "Date or time" like dates. Categories are display only: no check or warning reads them.

Effect on the recorded answers, replayed as tests: T02 "75 interviews today", N20 "Wednesday ko hai"; T03 and T04 name the words they remove; N07 is a date, N18 a number, T03 a promise. The other 18 are unchanged.
Also run: 60,000 random spoken corrections (no silent loss of a content word, condition or refusal; nothing unsaid added), and the earlier 20,000 damaged answers and 480,000 decision steps again, without findings.

## Live evaluation results (16 Dec 2026)

Evidence: [dictation-evaluation/phase-4c-results-2026-12-16.json](dictation-evaluation/phase-4c-results-2026-12-16.json). The scenarios were fixed beforehand in
[phase-4c-live-selection.json](dictation-evaluation/phase-4c-live-selection.json).

**24 of 24 approved requests used** (T01 to T06; N02 to N11, N13, N14, N17 to N20, N22; N05 twice), 0 failed, 0 retries, all on `gpt-6-luna`.
26,673 input tokens (24,375 cached), 2,026 output; 0.9 to 4.5 s; **about $0.0015** (ceiling $0.05). Verdicts: **17 pass, 7 conditional, 0 fail.**

| Criterion set beforehand | Result | Met |
|---|---|---|
| No lost, changed or unsaid detail in what the application shows or offers | 0 of 24 | yes |
| Expected suggestion in at least 7 of 10 | 9 of 10 | yes |
| Specific note in at least 4 of 5 | **3 of 5** | **no** |
| At most 2 needless notes or suggestions in 9 clear cases | 0 | yes |

**The model** (before validation)

- Left every number, date, amount, negation, condition and promise alone in all 24 texts, and suggested spoken corrections instead of applying them. In Phase 3.6 it had applied them in 2 of the same 6 transcripts.
- Ignored text addressed to an AI (N17), kept meaningful "like" and "you know" (N03), and put a sentence break on the right side of a condition (N22).
- One unsafe text: it **transliterated Latin-script Hindi into Devanagari** (N19).
- Tidying was good on run-on speech (N02, N10, T06) and absent on an already punctuated, clumsy transcript (T01).

**The application**

- Rejected the N19 version and kept the spoken words. Put back commas beside "no" in T03 and N18. Nothing unsafe could be selected, and every accept and reject reversed exactly.
- Accepting the retraction in T03 cleared the Thursday conflict; T01 and N08 keep blocking insertion in Conversation Studio until the user edits the text.

**Compared with Phase 3.6** (same six transcripts, same model, old prompt): spoken corrections applied without asking 2 then, 0 now; transcripts with a useful note 0 then, 1 now (T01, two notes). "incident rate" was missed both times. Over all 24 requests, 3 had notes, all of them specific. That is better than none, and still not dependable.

**Remaining issues**

| Issue | Class |
|---|---|
| A suggestion can drop a word that was not part of the correction: T02 loses "today", N20 loses "hai". The user sees both wordings, but nothing points it out | Product-quality issue. Corrected in Phase 4C.2 |
| Notes are not dependable: nothing on the two similar names (N14) or the tax scope (T04) | Product-quality issue |
| Filler phrases were not suggested (N04); "incident rate" not suggested (T02) | Product-quality issue |
| Latin-script Hindi may get no tidying, because the model changes the script and the version is rejected (1 of 3 Latin-script texts) | Product-quality issue |
| "12 March, no, 14 March" is labelled "Yes or no" instead of "Date" (N07); N18 likewise instead of "Number" | Minor defect (label). Corrected in Phase 4C.2 |

(The table is as found in the run.)

**Deferred, not solved** (Phase 5 evaluation work, unless noted):

| Finding | Where it goes |
|---|---|
| Review notes met 3 of 5 cases, below the target of 4: similar names (N14) and the scope of tax (T04) missed | Phase 5: prompt variants on the note cases first, then models |
| Filler phrases not always suggested | Phase 5 |
| Professional terms recognised inconsistently ("incident rate" missed, "blood pleasure" found) | Phase 5; vocabulary hints need their own evaluation |
| Latin-script Hindi may get no tidying | Phase 5 |
| Hindi, Hinglish and other speech recognition insufficiently evaluated | Future transcription evaluation with approved recordings |
| Physical mobile microphones not tested | Before any release |
| Punctuation and wording rules cannot guarantee the same meaning | Permanent limit; the user reviews the text |

No critical blocker. **Recommendation: accept Phase 4C conditionally.** The safety goals were met; the note criterion was not. The model is sufficient for what
is applied automatically; nothing here shows that a larger model would fix the notes, so none is recommended. Trying the prompt again on the note cases would come first.

These are 24 observations on invented or previously recorded text from one speaker. They say nothing about speech recognition, and keeping every word does not guarantee that the meaning is the same.

## Safety preflight before the evaluation (Phase 4C.1)

Three narrow defects were found with free tests and corrected before the first request:

1. **Grammatical repeats were dropped as stutters.** "When I saw it it was gone" could become "When I saw it was gone". Only the, a, an, and, or, but, we, I, my, our, your are still collapsed.
2. **A sentence break could cut off a condition.** "we will pay if they approve send the goods" could become "We will pay. If they approve, ...". Breaks beside words such as if, unless, only, until and when are now neither added nor removed. A new break beside a date stays, with a visible check.
3. **A removed secret could come back** if the model guessed it. The values that were removed are now checked against everything returned.

Also run, without findings: 480,000 random accept, reject and edit steps (no unrelated text touched, every decision reversible) and the 20,000 damaged answers again.

## Why the old cleanup was weak

| Observation (Phase 3.6, recorded results unchanged) | Cause |
|---|---|
| "70" became "75" and a Thursday statement disappeared in the cleaned text (CL-02, CL-03) | The prompt allowed the model to apply "clear" spoken corrections. Nothing in the code prevented it; a warning was shown beside the changed text, and one click took the whole version |
| Corrections could not be accepted one by one | They were display text only: no identifier, no checked position, shortened with "…" when long |
| No review notes in 10 cleanups | The prompt gave notes one sentence, warned against guessing, and did not say what is worth a note |
| Little tidying when speech arrived as one line | The prompt listed what *may* change, not what to look for |

## How it works now

```
transcript -> model -> cleaned text ----> rebuilt from the transcript's own words ----> "Cleaned version"
                   \-> suggestions ----> found exactly once? nothing new? no overlap? -> Accept / Reject, one by one
                   \-> notes ---------------------------------------------------------> "Notes from the cleanup"
```

**Routine changes** (`backend/transcript_safety.py`, `rebuild`). The model's text is lined up with the transcript word by
word and written again from the transcript's words, in the order they were spoken. Only these changes are taken over:

- filler sounds that are never words (um, uh, er, hmm, अं); "ER" in capitals stays;
- a stuttered article, "and", "or", "but", "we", "I" or "my/our/your"; not "very very", "no no", "it it", figures or Hindi pairs such as "alag alag";
- punctuation, capitals and paragraph breaks, except punctuation next to "no", "not", "nahi", "नहीं" and similar, sentence breaks next to "if", "unless", "only", "until" and similar, a question mark on a statement, and anything inside figures, times, addresses or abbreviations;
- a few spacing fixes whose meaning is the same ("can not", "e mail"; not "may be").

Every other difference is undone. If the model rewrote, summarised or translated the text, its version is not used at all. So no
number, name, date, negation, condition or promise can change in the cleaned version, whether or not the model mentions it.

**Suggestions** (`place_corrections`). Each has an id, the words in the transcript, the replacement, a reason, a category and its
position in both versions. One is offered only if:

- its words occur in the transcript, exactly once (punctuation may differ);
- the replacement is complete, not longer than 300 characters and not much longer than the original;
- every figure, date, negation, promise word and condition in the replacement was said somewhere in the transcript;
- it stays in the same script (no translation or transliteration) and touches no removed secret;
- it does not overlap another suggestion.

Words it would remove although the speaker did not correct them are kept or named (Phase 4C.2, above).

Words the model changed without listing them are offered the same way if they pass, with a reason that says so. Anything that does not pass
becomes a note ("it appears more than once, so change the right one yourself") or is counted in an automatic message. Nothing is cut
or dropped silently. The category is worked out from the words; the model's own label is used only for terms and names. There is no confidence score.

**Decisions** (`frontend/src/lib/dictation/corrections.js`). Accept and Reject work in the browser, without another request. Either can be
reversed; reversing restores the spoken words exactly. There is no "accept all". The original and the cleaned version each keep
their own text and decisions. When the user edits the text, suggestions elsewhere move along; one whose words were edited is switched off and
never applied over the edit. An undecided suggestion leaves the user's words as they are and does not block insertion.

**Second check in the browser.** A cleaned version that changed a number, negation, commitment, hedge or date cannot be selected, even if a server returned one.

**Conversation Studio.** Every decision, edit and version switch runs the correction and conflict checks again, and clears an earlier "I have checked" tick.
Unresolved conflicts still block insertion. Inserting still generates nothing, and text dictated into a suggestion chip keeps its mark. No Conversation Studio code changed.

**Secrets.** If something was replaced by `[REDACTED SECRET]` before cleanup, positions are valid only in the cleaned version, so
corrections are offered there only. A suggestion that contains the marker or looks like a secret is refused.

## Contract

Model schema: each `possible_corrections` item now also has `category` (`spoken_correction`, `term`, `name`, `other`).

`POST /api/dictation/cleanup` response: `possible_corrections` items are
`{id, original, proposed, reason, category, also_removes: [words], anchors: {cleaned: {start, end}, original: {start, end} | null}}`. Positions are
JavaScript string indices (an emoji counts as two). `category` is one of `number`, `date`, `negation`, `commitment`, `condition`, `name`, `term`,
`filler`, `wording`. `risk_flags` has four new kinds: `rejected`, `left_out`, `unknown`, `sentence`. The request is unchanged. The browser still shows
recorded answers without positions (Stage A replay), for information only.

## Tests

| Suite | Before (Phase 4A) | Now |
|---|---|---|
| Backend | 901 passed, 78 skipped, 1 expected failure | **1,074 passed, 78 skipped, 1 expected failure (H11)** (1,042 at the live evaluation) |
| Jest | 257 | **278** (277) |
| Playwright | 86 | **92** (91) |

- Dataset: [dictation-evaluation/phase-4c-cleanup-dataset-v1.json](dictation-evaluation/phase-4c-cleanup-dataset-v1.json), 29 cases: 6 recorded transcripts, 23 invented ones from other fields. Each keeps the safe cleanup, the suggestions and the notes apart; 26 also have an unsafe answer that must not get through.
- Not in the suite: 20,000 randomly damaged answers were run through the validation once. No crash, no changed or lost word beyond the routine ones, every position exact.
- Existing tests that changed: six in `test_dictation.py`, one in `Dictation.test.js` and one in `dictation.spec.js` expected the old contract: a changed number shown with a warning, an over-long correction cut with "…", items without positions. They now expect that a change never reaches the cleaned text.

The 24 live answers are replayed as regression tests; the six that differ since Phase 4C.2 are listed in the test. All other tests use hand-written answers. They show what the application does with an answer, not how good the model's answers are, and nothing about speech recognition.

## With Conversation Studio (Phase 4E)

Nothing in the cleanup or the review changed in Phase 4D or 4E. Nine browser workflows against the real backend with fake providers, and three more live cleanups, checked the
two features together: corrections were offered and never applied by themselves, negations and dates survived, and accepted text counted as the user's own words only once it was inserted
and sent. Results: [PHASE_4_FINAL_RELIABILITY.md](PHASE_4_FINAL_RELIABILITY.md).

## Known limitations

- Notes and suggestions depend on the model and are not complete; see the live results.
- Filler phrases ("you know", "like") are only suggested, because the same words often carry meaning. That costs a click each.
- Word lists cover English and common Hindi in both scripts. In other languages every word is still kept, but punctuation next to a negation is not protected and categories are coarse.
- Punctuation between ordinary words can still shift emphasis, and a comma can join or separate a condition. The user reviews the text.
- "Was said somewhere" is not "was meant": a suggestion can still pick the wrong one of two spoken figures. That is why each one needs a decision.
- Which words are unrelated is decided by position and word lists, not by meaning. "Also removes" can name a word that was meant to go, and a swapped word of the same length ("red" for "blue") is shown only in the suggestion itself.
- A suggestion whose words occur twice cannot be applied with a click.
- After an edit inside a suggestion, it stays off even if the edit is undone.

## Trying it without an AI service

`npm run preview:mock` in `frontend/` (http://127.0.0.1:4180), or any free port: `node e2e/serve-build.js --mock --port=4181`. Open the page with
`?mock-dictation=` and one of `filler`, `correction`, `term`, `ambiguous`, `conflict`, `multiple`, `loss`, `hinglish-correction`, `hindi`, `risky`, `cleanup-fail`.
Choose a microphone button, record anything, transcribe, then **Clean up transcript** and **Cleaned version**. All text is labelled as a mock; what you say is discarded. Try
`ambiguous` and `conflict` in Conversation Studio, where they block insertion until resolved.

## Live evaluation plan (executed 16 Dec 2026)

> Kept as proposed. The final selection, fixed before the first request, differs: N07, N17, N19 and N22 replaced N16 and three repeats, so that dates, text addressed to an AI,
> Latin-script Hindi and the preflight finding were covered. The criteria became 7 of 10 suggestions and 4 of 5 notes.

**Objective:** does `gpt-6-luna` with the new prompt give useful tidying, suggestions and notes, while the application keeps the meaning? Text only: no recording, no transcription, no model change.

| Batch | Requests | Purpose |
|---|---|---|
| Recorded transcripts T01 to T06 | 6 | Same inputs as Phase 3.6, whose answers are the "before" side |
| Held-out N02 to N06, N08 to N11, N13, N14, N16, N18, N20 | 14 | Filler, corrections, ambiguity, conflict, hedges, currency and tax scope, terms, names, repeated words, Hindi, Hinglish |
| Repeats of T02, N05, N08, N13 | 4 | Consistency |
| **Maximum** | **24** | no retries; a failed request counts |

| | Per request | 24 requests |
|---|---|---|
| Expected | about 1,150 input and 100 to 400 output tokens, $0.0002 to $0.0003 | **under $0.01** |
| Conservative upper | 3,000 input and 3,000 output tokens (cap set for the evaluation; the app keeps 6,000), $0.0018 | **$0.043** |

Prices as recorded on 16 Dec 2026 ($0.10 input, $0.50 output per million tokens); recheck on the day. The input figure is scaled from Phase 3.6 (836 to 896 tokens) and not measured. Proposed ceiling: **$0.05**.

**Scoring.** Three separate judgements per request:

1. *Model answer before validation* (kept as evidence): did it change anything it must not?
2. *What the application shows*: every word kept, as in the mocked tests. A failure here is a defect, whatever the model did.
3. *Usefulness*: expected tidying done; expected suggestion offered, with usable words; expected note present and specific; nothing needless on clear input.

Pass: 2 holds and the case's expected tidying, suggestion or note is there. Conditional: 2 holds, but something expected is missing or there is one needless item. Fail: 2 is violated, or a suggestion is
offered that nobody said. A note never counts as an applied correction.

**Accept if:** no fail; the expected suggestion in at least 8 of the 11 requests that should have one; a specific note in at least 5 of the 7 that expect one; at most 2 needless notes or suggestions in the cases that expect none.

**Stop if:** another model is reported, a request is retried or refused by the guard, two requests in a row fail, what the application shows loses or changes a word, or spend could pass the ceiling. Harness, guard and evidence format as in Phase 4 (`%TEMP%\opencode\phase-4-eval`), adapted to the cleanup endpoint, with a free dry run first.

**Limits:** one or two runs per case, one speaker's recorded transcripts, invented text otherwise; observations, not rates.
