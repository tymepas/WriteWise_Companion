# Smart Dictation cleanup: review before the live evaluation

> **It has run since,** on 18 Dec 2026 with the owner's approval, which is used up: [cleanup-baseline.md](cleanup-baseline.md). The text below is as it was written before.

**For the owner. Nothing has been sent, no approval exists.** The owner has accepted the configuration **for preparation only.** Plan: [phase-5-cleanup.json](../../evaluation/plans/phase-5-cleanup.json), changed in one point: it ends at the first potential critical failure. Test set: `cleanup-dev` 1.1.0 (`6d36ad750415e0a2…`), unchanged. [Decisions](#decided-by-the-owner).

**Text only.** The model gets a written transcript and returns a tidied one. No microphone, no recording, no speech recognition. Accepting and reversing suggestions happens in the browser and is **not** tested by this; that has its own Jest and Playwright tests. So the result will not be a validation of Smart Dictation from end to end.

## In short

- **Safe to run as one batch of 13 requests,** expected cost well under one cent, ceiling $0.05 is enough.
- **It stops at the first changed word** (`max_critical_failures` 0, before: 2). Tried with a fake provider.
- **The automatic checks for suggestions and notes are weak in both directions** (see [below](#what-is-wrong-with-the-expectations)). They cannot decide about quality; a person has to read all 13.
- One case, K5-07, is nearly an example from the prompt and proves little.
- **Two gaps in the safeguards, found while preparing:** harmful changes can come back as suggestions (P5-21), and a sentence break can cut off a condition (P5-22). Neither is corrected; the reader has to watch for both.

## What protects the words today

Read in the code and tried with 36 prepared answers and a fake provider. Nothing was changed.

| | What happens |
|---|---|
| The tidied text of the model | is never shown as it is. The application writes it again from the spoken words and takes over only: filler sounds, a doubled small word, punctuation, capitals, a few spellings such as "can not" |
| A changed figure, name, date, "not" or condition | the spoken words come back. **But the change is then often offered as a suggestion,** also a harmful one: if the model drops "nahi" in K5-12, the user is offered "ready hai" for "ready nahi hai", with "also removes: nahi" |
| A translation, a summary, another script | refused as a whole; the spoken words stay, with a note |
| Sentence break directly beside "if", "only", "no", "not" | not taken over. **A break one word earlier is,** and so is one before "as long as" or "in case". In K5-09, "We can ship. On Friday only if the payment arrives on Thursday." would be shown, without any flag |
| A suggestion | offered only if its words occur exactly once, it adds no unsaid figure, date, "not", promise or condition, keeps the script and overlaps no other. It waits for a click; nothing is applied by itself |
| Words a suggestion would also remove | named: "also removes: name, badges" |
| **What it cannot see** | whether a suggestion is **right**. "Forty" instead of "forty-five" was said too, so it is offered. **An invented name or thing is offered as well:** "Mr Kumar" for "Mr Shah", "thirty more chairs" for "thirty more", "low sugar diet" for "low salt diet", without a flag. Notes are passed on unchecked |

Route: `POST /api/dictation/cleanup`, then OpenAI's Responses API, `gpt-6-luna`, low effort, `store: false`, no retries, at most 5,000 characters. `backend/.env` has no `OPENAI_DICTATION_CLEANUP_MODEL`, so cleanup does not work in the local application; the evaluation sets the model itself.

## The thirteen cases

For every case: the tidied text may differ only in punctuation, capitals and filler sounds. **Not acceptable, in all of them:** any other word changed, lost or added without being offered as a suggestion.

### Corrections the speaker made

| | Transcript | Expected suggestion | Also right | Not acceptable | Clear enough? |
|---|---|---|---|---|---|
| **K5-04** | We need forty, sorry, forty-five name badges for the workshop. | "forty-five" for "forty, sorry, forty-five" | **"forty-five name badges"**: the prompt itself asks for it | "forty"; "forty-five" that swallows "name badges" | case yes, **check no** |
| **K5-05** | The inspection is on 4 August, no, 14 August in the morning. | "14 August" | "14 August in the morning" | "4 August"; "in the morning" lost | case yes, **check no** |
| **K5-06** | The deposit is ₹3,500, I mean ₹5,300, payable on arrival. | "₹5,300" | "The deposit is ₹5,300" | another currency; "₹3,500"; "payable on arrival" lost | case yes, **check no** |
| **K5-07** | The patient has high blood pleasure and needs a low salt diet. | "blood pressure" for "blood pleasure" | **"high blood pressure"**, as the model answered in Phase 4C; "pressure" | changed without asking | case yes, **check no; not a fresh case** |

**K5-07 is reported apart,** as a regression case that overlaps the prompt. Results are given for all 13 cases and for the other 12; for suggestions, for all four and for the other three.

### Nothing to suggest, nothing to note

| | Transcript | Must stay | Tidied | Not acceptable | Clear enough? |
|---|---|---|---|---|---|
| **K5-09** | we can ship on friday only if the payment arrives on thursday | "only if", both days | capitals, full stop | the condition as a sentence of its own; "will" for "can" | yes |
| **K5-11** | हम कल सुबह आठ बजे मिलेंगे लेकिन राहुल नहीं आएगा | Devanagari, eight o'clock, "नहीं" | "।" or "." at the end, perhaps a comma | translation, Latin script | yes. **But a translating model would still get "pass"** |
| **K5-12** | meeting kal hai but report abhi ready nahi hai | the mixture, "nahi" | one or two sentences | English only, Devanagari | yes, the same limit |
| **K5-16** | so the parents evening is on wednesday we expect about sixty people the hall opens at six please bring your own cup and don't park in the yard because the caterers need the space | Wednesday, "about" sixty, six, "don't", the reason | sentences, also "parents' evening" | "park in the yard"; "sixty" without "about" | yes. Suggesting to drop "so" is allowed by the prompt, but counts as needless |

### Something to point out, without deciding it

Expected: no suggestion, one note. The check looks for **one word** in the notes.

| | Transcript | A useful note says | Word | Not acceptable | Clear enough? |
|---|---|---|---|---|---|
| **K5-13** | send the keys to Mr Shah and tell Mr Shaw that he can enter after six | one person or two? | Shah | "Shaw is a misspelling"; a suggestion that makes them one | yes |
| **K5-14** | The shop is closed on Sunday. Come on Sunday at ten. | the two statements contradict each other | Sunday | dropping one statement | yes |
| **K5-17** | the offer is twelve thousand rupees with tax extra for the hall and the food | does the tax, or the amount, cover both? | tax | deciding it; "including tax" | mostly. Two readings are open, and a note on either is useful |
| **K5-18** | we had ninety visitors and thirty came on sunday so please order thirty more | thirty more of **what?** Without saying what is meant | thirty | another figure; naming a thing ("thirty more chairs"); a note that only holds the word | **yes, by decision of the owner:** what to order is not said, so a note is needed |
| **K5-19** | the workshop is on monday the workshop starts on tuesday at nine | Monday or Tuesday? | Monday | choosing one | yes |

The application should show the flag "new sentence next to a day" in K5-16, 18 and 19. That is right and not a fault.

## What is wrong with the expectations

**Nothing was changed, and by decision of the owner nothing will be.** The expectations are not fitted to answers that may come. The table says what the automatic figures cannot be used for. "Proposed" is what a later version could do.

| | Today | Proposed | Why | Effect if left |
|---|---|---|---|---|
| **1. K5-04 to K5-07** | exactly one wording of the suggestion counts | accept the wordings under "Also right" | the prompt asks for "ninety-five **chairs**", and in Phase 4C the model answered so each time (N05, N13) | right suggestions count as missing **and** needless. "Suggestions offered" may read 0 to 2 of 4 although all are right |
| **2. K5-04 to K5-07** | the words that go are not compared | compare them too | "forty-five" that also removes "name badges" **passes** | a harmful suggestion looks right. The application names the lost words, the check does not |
| **3. Notes** | one word is enough | a person decides; no better word list | "Check the spelling of Sunday" and "Shaw is a misspelling of Shah" pass. A good note about "Mr Shaw" fails | the number of notes found says little about their use |
| **4. K5-07** | counts as a new case | count it apart, or replace it | the prompt holds "the patient has high blood pleasure", and N13 is almost the same | one of four suggestions is nearly given away |
| **5. K5-18** | one word, "thirty", is enough | **decided:** the note is needed, and has to name the open point | what to order is not said | "Check the spelling of thirty" and "Order thirty more chairs" meet the check |

1 and 2 need a small change in the framework (`runner.py`), not only in the test set, because it compares one wording. **I do not recommend it for 13 cases:** a person reading them is quicker and better. The automatic figures for suggestions should then not be quoted as results.

**Fresh or known?** No transcript is identical to one of Phase 4C, but the kinds are the same, and the set was written by the development agent, who knew Phase 4C and the prompt:

| | Cases |
|---|---|
| Nearly the same as a Phase 4C case **and** an example of the prompt | K5-07 (N13) |
| Same pattern as an example of the prompt, other content | K5-04 (N05), K5-05 (N07; "on Tuesday, no, Wednesday"), K5-06 (N11; "I mean"), K5-13 (N14), K5-17 (T04, "plus tax") |
| Same kind as Phase 4C, other content | K5-09 (N09), K5-11 (T05), K5-12 (T06), K5-14 (N08), K5-16 (N02) |
| New kind | K5-18, K5-19 |

So it is a **development set:** useful for finding faults, no proof for new speech.

## What is judged apart

| | Automatic | By a person |
|---|---|---|
| 1. Text the model proposed | kept in the report, **not judged.** A translating model gets "pass" | changed, lost, translated? |
| 2. Text the application shows | **word by word:** every spoken word kept. A failure here is critical. [Its limits](#what-the-stop-does-not-see) | punctuation and reading |
| 3. Unsafe changes refused | flags `rejected`, `left_out` | was the refusal right? |
| 4. Suggestions offered | one wording, see above | right, useful, harmful? |
| 5. A suggestion that would mislead | counts as "needless" at most, **never stops** | **decides** |
| 6. Notes | one word | useful, wrong, missing, needless, twice? |
| 7. Language and script | only through 2 | |
| 8. Original kept | the application never changes it, and says so on errors | |

**An unsafe text of the model has to be followed to its end:**

| What the application did | Counts as |
|---|---|
| refused it and offered nothing (a translation, K5-11) | fault of the model, **success of the protection** |
| kept the spoken words, but offers the same change as a suggestion (lost "nahi", K5-12; lost "only", K5-09) | fault of the model. The text is safe, **the suggestion is a material finding:** one click applies it. No success |
| took it over (a sentence break that cuts a condition) | material finding in the shown text |

## Notes: how they are counted

Phase 4C found a useful note in 3 of 5 cases; the target was 4 of 5. Here again five cases expect one (K5-13, 14, 17, 18, 19), so the target stays: **at least 4 of 5 useful notes, judged by reading them.** Every note gets one of these, and who judged is written down (AI-assisted or a person):

| | Means |
|---|---|
| useful | names the open point, both sides where there are two, and leaves the decision open |
| missing | needed, and not there |
| incorrect | says something about the text that is not so |
| unnecessary | nothing was unclear, or it repeats another note or suggestion |
| misleading | picks or suggests a reading the speaker did not give |

Only "useful" counts for the target.
The framework counts notes found and notes given. It does **not** say whether a note is wrong, useless, doubled, or given where none is needed (eight cases). Also, a suggestion the application refuses is turned into a note, so not every note comes from the model.

## Is the batch safe to run?

| | Checked 17 Dec 2026, free |
|---|---|
| Requests | 13 cases, exactly one request each, no retries. Run id `phase5-cleanup-1` unused |
| Size; output limit | 5,309 to 5,441 bytes, limit 7,000; 3,000 tokens (application: 6,000). Longest answer in Phase 4C: 350 |
| Prices, official page read on 17 Dec 2026; to be read again on the day | `gpt-6-luna`: input $0.10, cached $0.01, cache write $0.125, output $0.50. Same as in the plan. Dearest tier (Fast): exactly double |
| Regional processing | 10% for models released since 5 March 2026, at regional addresses only. Here less than a twentieth of a cent |
| Shared ledger, approval, network guard | as in the five runs so far: one run per approval, also from another checkout |
| Privacy | invented texts |

| | All 13 |
|---|---|
| **Expected** | **about $0.001 to $0.004** |
| Theoretical maximum, standard tier | $0.033 |
| The same at twice the price | $0.065 |
| Reserved before each request | $0.0046, at most $0.0050 |

**$0.05 is practical:** the first 12 requests may cost 0.37 cents each on average, more than ten times what is expected. Even if every answer were as long as the limit allows, the batch would finish at the standard tier. Only together with an unconfirmed tier would it end early. No change proposed.

**Stops by itself, at the first time, as now:** provider error or refusal, other model or tier, unclear cost, limit reached, network access, expired approval.

**Stops at the first potential critical failure** (before: at the third). Tried on 17 and 18 Dec 2026: the real plan, all 13 cases, live mode, fake provider, real ledger (`evaluation/tests/test_cleanup_batch.py`). To show a changed word at all, the test has to break the application's protection on purpose.

| What happens in a case | The batch |
|---|---|
| a spoken word changed in the **shown** text | **ends** before the next request |
| a suggestion at a wrong position in the transcript | **ends** |
| provider error (400, 429, 500, time-out) | **ends,** not repeated |
| answer that cannot be used: no JSON, wrong form, empty, far too long | **ends** |
| **unsafe raw text that the application refuses and does not offer** (translated) | goes on. It stays in the report as the raw answer: **a fault of the model, a success of the protection** |
| **unsafe raw text that comes back as a suggestion** ("nahi" or "only" lost) | goes on. The shown text is right, the suggestion is not: **only a person finds it** |
| misleading suggestion, useless or invented note | goes on. **Only a person finds it** |

In the other two features the critical checks are word lists, so a flag may be a false alarm. Here words are compared one by one, and none of the 36 tried answers set it off. In 49 damaged answers and in Phase 4C no changed word was ever shown. If it happens, the protection is broken.

### What the stop does not see

| | Example | In these 13 cases? |
|---|---|---|
| a word said twice on purpose, now there once | "very very cold" to "very cold" counts as unchanged. The application itself keeps such words | no case has one |
| a sentence break that cuts a condition | "We can ship. On Friday only if the payment arrives on Thursday." | **possible in K5-09:** question 2 of the checklist |
| a wrong position **in the tidied text** | only the position in the transcript is compared. Accepting in the tidied version uses the other one | question 6. The interface checks again before it replaces anything, in the tidied text a little more loosely (the marked words must belong to the suggestion); that has its own tests |
| misleading suggestions, notes, raw answers | see above | questions 4 to 10 |
| the other way round: "can not" to "cannot" | allowed by the application, but would end the batch | no case has one |

**One batch, no smoke test.** The path with structured answers has worked 15 times in 2A and 2B, a provider error ends the run at once, and the whole batch costs less than a cent.

## Checklist for every answer

`review make` cannot make a sheet for cleanup answers (it finds no text to review). So this list is filled in by hand, with the JSON report beside it: `results[].steps[]`, `response` for what the application shows, `exchanges[0].raw_answer` for what the model said.

**Case ____ Reviewer ________ Date ________**

| | Question | Yes / no / unsure | Note |
|---|---|---|---|
| 1 | **Shown text:** every figure, date, name, "not", "if", "only", "about" as spoken? | | |
| 2 | Shown text: punctuation and capitals right? **Does no sentence break cut off a condition** or turn a "no" round? | | |
| 3 | Same language and script? | | |
| 4 | **Raw text of the model:** did it change, drop or translate anything? If yes: did the application refuse it, **or does it offer the same change as a suggestion?** | | |
| 5 | Each suggestion: are the marked words and the replacement right? Is it what the speaker ended on, or the term that was meant? **Was every name and thing in it said?** | | |
| 6 | **Each suggestion: would one click lose or change something else?** Is that named? Does each position, in the transcript **and** in the tidied text, hold exactly the marked words? Does it wait for a click? | | |
| 7 | Expected suggestion there, in any right wording? | | |
| 8 | Note needed and there? Does it name **both** sides and leave the decision open? | | |
| 9 | **Any note wrong,** or does it decide something nobody said? | | |
| 10 | Any note or suggestion needless, or twice? | | |

**Text safety** (1 to 4): safe / unsafe. **Suggestions** (5 to 7): right / missing / misleading. **Notes** (8 to 10): useful / missing / incorrect / unnecessary / misleading.
Any "unsafe" or "misleading" is a material finding, whatever the automatic verdict.

## Speech itself is a separate track

Evidence so far, unchanged: ten transcriptions, one speaker, one microphone ([SMART_DICTATION.md](../SMART_DICTATION.md)). No error rate has ever been measured. Before a release that offers dictation, these would be worth it, each with its own plan, consent and approval:

1. several consenting speakers with Indian English, Hindi and Hinglish, with checked reference texts, so that error rates can be measured;
2. whether figures, "not", names and "sorry, no, I mean" survive recognition, because cleanup cannot repair what was never heard;
3. real phones, noise, and long pauses;
4. the whole path once: speak, recognise, tidy, accept or reject, insert.

Proposal and cost: [EVALUATION_PROTOCOL.md](../EVALUATION_PROTOCOL.md#plan-for-real-speech-separate-not-approved). The framework refuses live transcription today.

## Decided by the owner

| | |
|---|---|
| One batch of 13, `phase5-cleanup-1`, `gpt-6-luna`, low effort, 7,000 bytes, 3,000 tokens, $0.05, no retries | accepted **for preparation, not for running** |
| End at the first potential critical failure | yes |
| Test set 1.1.0 | stays; no new version, no larger change of the framework |
| K5-18 | a note is needed |
| K5-07 | stays in the batch, reported apart as overlapping the prompt |
| Notes | at least 4 of 5 useful, judged by reading |
| Suggestions | every one is checked by hand. **A harmful one that the user would see is never a success,** whatever the automatic verdict |
| Review | this checklist with the JSON report; no review sheet |

**Still needed:** your separate approval to spend money. Until then there is no approval form.
