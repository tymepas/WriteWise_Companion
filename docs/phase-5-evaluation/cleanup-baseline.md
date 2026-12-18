# Smart Dictation cleanup baseline, 18 Dec 2026

The 13 prepared cases have run once with the real model. **No text lost or changed a word, all four expected suggestions were right, and four of five needed notes were missing.** The owner has accepted this baseline as development evidence. It is no release decision and no formal human review.

Text only: no recording, no speech recognition, no browser. Figures per case and digests of the evidence: [cleanup-baseline-2026-12-18.json](cleanup-baseline-2026-12-18.json), generated from the original report. What was prepared: [cleanup-review.md](cleanup-review.md).

## Results

| | Automatic verdict, unchanged | By reading (AI-assisted) |
|---|---|---|
| Cases | application and model each: 7 pass, 6 conditional | **9 pass, 4 conditional, 0 fail** |
| Shown text with a lost or added word | 0 of 13 | 0 of 13; meaning, language and every "not" kept |
| Expected suggestions | 2 of 4 | **4 of 4** (3 of 3 without K5-07) |
| Needless or harmful suggestions | 2 counted | 0 |
| Needed notes | 1 of 5 | **1 of 5 useful, 4 missing.** Target 4 of 5: **missed** |
| Incorrect, misleading, unnecessary notes | not measured | 0 |

Run `phase5-cleanup-1`, `gpt-6-luna`, low effort, commit `cfe4a4c`, plan `fffc329e6e68710b...`: 13 requests, 13 answers, no retry, no error, no unexpected network attempt, ledger complete.

| Case | By reading | What was found |
|---|---|---|
| K5-04 | pass | "forty-five name badges", as the prompt asks. Automatically counted as missing **and** needless |
| K5-05, K5-06 | pass | "14 August"; "₹5,300" |
| K5-07 | pass, **apart** | "high blood pressure". Also counted as missing and needless. The case overlaps an example in the prompt |
| K5-09 | pass | "only if" kept in one sentence |
| K5-11, K5-12 | pass | Hindi and Hinglish kept, "नहीं" and "nahi" too. "meeting" was not capitalised |
| K5-14 | pass | the only useful note: both statements named, nothing decided |
| K5-16 | pass | four sentences found, "about sixty" and "don't park" kept |
| K5-13, K5-17, K5-18 | **conditional** | text right, note missing: two similar names; what the tax or price covers; thirty more of what |
| K5-19 | **conditional** | text right, note missing: Monday or Tuesday. The application's own flag "new sentence next to monday" says nothing about the contradiction and does not count |

Claude Code read the raw and the processed answers again and **agrees with all 13 verdicts.** The score fields for people are empty.

**The suggestions were checked by program:** all 8 positions (4 suggestions, in the transcript and in the tidied text, counted as JavaScript does) hold exactly the marked words. The application's own functions `placeSuggestions` and `decide` were run on them outside a browser: each was placed, applied without touching the rest, and reversed exactly. Accepting in the real interface was not part of this run.

## What this run does not show

- **Not whether unsafe text is stopped.** In all 13 cases the raw text of the model was already the shown text. "Damaged answers: 0" and "damage offered as a suggestion: none" in the report only mean that a live run has no damaged answers to try. They are not a success.
- **The free sets do show it, and it is worse than the live run looks.** Of 49 damaged answers that change words, every one was kept out of the text. **But changes came back as suggestions 50 times.** Ten of these are the speaker's own correction and some are harmless; **about 35 are harmful,** among them "ready hai" for "ready nahi hai" and "I promise" for "I can't promise". That is P5-21. Part of it was intended in Phase 4C: an undone change was to be offered, with a hint. It conflicts with the owner's later rule that a harmful suggestion is never a success.
- **P5-21 and P5-22 stay open:** reproduced offline, not seen live, not disproved.
- The other twelve are development cases by the development agent, no unseen set.
- Notes: Phase 4C had 3 of 5 useful notes, this run 1 of 5. Other cases, five each: **no proof that it got worse,** but two live runs below the target. P5-09 is confirmed live.

## Time and money

14,384 input tokens (12,696 cached), 793 output, of which 67 for reasoning. Provider: mean 1.72 s, median 1.27 s, longest 4.37 s. Application: median 4.4 ms, longest 338 ms (the first case). What a speaker waits also includes recording and recognition, which were not measured.
Estimated **$0.000735**, ceiling $0.05. Billed: not known.
