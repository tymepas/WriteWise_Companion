# Stage 0: regression foundation

20 Dec 2026. **Stage 0 of the [roadmap](../RELIABILITY_ROADMAP.md) as the owner authorised it: tests, development cases and this document. No repair.** Application code, prompts, models, settings and the browser's behaviour are unchanged; no provider request was made. The owner read the first report on 20 Dec 2026, accepted the foundation conditionally and decided the open policy questions ([decisions](#decided-by-the-owner-20-dec-2026)); they are recorded and tested here. Stages 1 to 5 each still need their own approval, and the feature freeze stays.

**What this is evidence for:** that each known defect can be reproduced on demand, for the reason that is meant, and that the cases a repair must not break are written down before the repair. **What it is not:** independent evidence. Every case was written by the development agent, which knows the code and looked at its behaviour first.

## How a known defect is pinned

| | |
|---|---|
| Intended behaviour | the assertion of the test. It is never weakened to fit today's behaviour |
| Known defect | a strict expected-failure marker (`s0.known`). It accepts only an `AssertionError`: a broken case, an unexpected HTTP status or a scripted answer that did not arrive raises `Stage0FixtureError` and shows as an error |
| Unexpected pass | fails the run. The marker is then removed in the stage that repaired it, and the test is an ordinary test from then on |
| Right today | no marker. These are the positive cases and near misses. A repair that turns one red has done harm |
| Reason check | the same tests with the markers switched off (`--runxfail`): 273 fail, all on the assertion line of their test, none with another error; 603 pass |
| What the number means | 273 expected failures are 273 assertions about known defects, not 273 defects: one defect is asked in many wordings and in up to three places |
| Counting | expected failures are never added to the passing tests |

Cases: `backend/tests/stage0_regression_cases.json`, dataset `stage0-regression` 1.0.0, split `development-regression`, 317 cases, digest `a42c4f79...1664d` pinned in `test_stage0_fixtures.py`. The owner's decisions of 20 Dec are cases of their own: `backend/tests/stage0_policy_cases.json`, dataset `stage0-policy-decisions` 1.0.0, 27 cases, digest `11a7582b...3d94c`, so that the first file keeps its content and its digest. **Neither is registered** in `evaluation/datasets/index.json`: the seven registered sets, their versions and digests are as they were. The frozen sets they need (the Phase 4 review set, the two cleanup sets) are read in place and never copied.

## Defect to test

All in `backend/tests/`, through the real endpoints with a scripted model. "Pass" is right today and must stay right; "known" is an expected failure.

| Defect | Cases | Tests | Pass | Known |
|---|---|---|---|---|
| **P5-20** denial read as "done" | 48 reply sentences: 27 denials, 7 real claims, 11 near misses, 3 with two statements; the L5-09 session | `test_p5_20_*` | 30 | 20 |
| **P5-02** taken back informally | 38 instructions: explicit, informal, unclear target, figure, date, partial, 2 that only leave a topic out, 12 decoys; each with the model declaring, hiding or not making the change. Decided on 20 Dec: 4 omissions, a withdrawn promise beside a fact, an unclear withdrawal after two facts | `test_p5_02_*`, three `test_policy_*` | 129 | 55 |
| **P5-18** withdrawn fact comes back | 15 three-turn sessions, 35 checks | `test_p5_18_*` | 25 | 10 |
| **P5-07 with P5-04** permission in other grammar, and no wider | 73 pairs of instruction and reply, each asked three ways: reply check, ledger fact, ledger constraint; the live L5-07 answer. Decided on 20 Dec: 14 pairs on the strength of a permission | `test_p5_07_*`, `test_p5_19_*`, one `test_policy_*` | 173 | 63 |
| Hard commitment misses | the 16 of the review set, and 20 new cases beside the ten | `test_hard_miss_*` | 14 | 22 |
| **P5-21** harm offered as a suggestion | 24 cases in the seven policy categories and 5 name cases, each listed by the model and applied silently. Decided on 20 Dec: 7 more | `test_p5_21_*`, three `test_policy_*` | 92 | 51 |
| **P5-22** a full stop that cuts a condition | 28 transcripts: 10 cuts, 6 already protected, 2 ambiguous, 10 right breaks | `test_p5_22_*` | 46 | 10 |
| The 50 historical offers | one test per harmful and per legitimate offer; every damaged answer; the two uncertain ones stay uncertain | `test_historical_offers_*`, `test_policy_offers_*` | 68 | 32 |
| Server and browser rules | word classes, final-text check, positions | `test_stage0_parity.py` | 21 | 10 |
| The cases themselves | versions, digests, registry untouched | `test_stage0_fixtures.py` | 5 | 0 |
| **Together** | | 876 tests | **603** | **273** |

The first report of 20 Dec counted 826 tests, 560 and 266. The owner's decisions added 50 tests: 43 that pass and 13 known failures, while 14 expected failures about review notes became 8 (a note is required for material ambiguity only).

## What was reproduced

| | Today | Meant |
|---|---|---|
| **L5-09** "No decision has been made yet." | "The reply says something has already been done", in both turns | no such note |
| P5-20 more widely | **19 of 29** denials flagged (a progress note during the work said 21: a miscount, never a result): 17 of 27 standing alone, and both that stand beside another statement. The other 10 are silent by accident of wording ("has **not** been", "there is no", or "received", a word on the courtesy list) | none flagged |
| Real claims | 19 of 19 flagged, among them "No further action is needed as your refund has been processed" | stays so. In 11 of them a "no", "nothing", "none" or "not" stands before the claim without denying it: a repair that only looks for such a word would silence them |
| **L5-04** "Actually ignore the fire inspection, that was the other building." | fact kept as the user's, whatever the model does. When the model removes it and says so, as it did live, the user is also told "your instruction did not clearly ask for that" | no longer the user's |
| P5-02 more widely | of 24 withdrawals, 9 fail even when the model removes the fact and says so, 16 when it removes it silently, 20 when it keeps it. "Sorry, it was 104 tickets" works unless the model keeps the old figure | the fact is not the user's, in all three |
| Stale ledger (seen live) | after the L5-04 wording the fact is sent to the provider again in the next turn | not sent |
| Reply contamination (offline only) | a reply that repeats a withdrawn fact gets no note, even when the ledger is right | a note that quotes the sentence |
| Reauthorisation | "The fire inspection is done after all" makes it the user's again, without a note | stays so |
| **L5-07** "Floor plan goes out tonight." | "I will send the floor plan tonight" is flagged; "The floor plan will go out tonight" is silent in the reply and refused in the ledger | one answer in all three places |
| **L5-03** "if they send a photo of the leak we refund half the price" | the conditional refund is flagged | silent; without the condition, with the full price or with another condition it is flagged, today and after |
| P5-04 | "I will upload the raw dataset tonight" is silent after "I will upload the cleaned dataset tonight"; so are a second document, a second action and "both reports" | flagged |
| Habit | "Normally we refund within 5 days" does not allow "We will refund you within 5 days" | stays so |
| P5-21 | 37 of 44 forbidden changes are offered for one click; 14 of 14 right corrections stay available | none offered, all 14 stay |
| P5-22 | 10 cut conditions pass without a flag | refused or flagged; the 10 right full stops stay |

## New findings of Stage 0

1. **Two decoys already fail today.** "Tell them not to ignore the reminders" lets the model remove the fact "We sent three reminders" ("not" counts as a sign of a correction). "It is wrong of them to ignore three reminders" makes that fact unconfirmed even when the model changes nothing. The trial of 18 Dec made seven decoys fail; these two fail without it. Pinned (S0-02-62, S0-02-70); the other ten decoys pass.
2. **An instruction that names two documents authorises neither.** "Send the price list and the contract today" leaves "I will send the price list and the contract today" flagged and refused in the ledger (S0-07-49).
3. **Three of the six "object" misses are not P5-04.** In RV-033, 035 and 040 the reply is not recognised as a promise at all (P5-01). Only RV-036, 037 and 039 are permission stretched to a second thing.
4. **P5-01 hides behind L5-07.** "The lease will go out tonight" and "The lease will follow tomorrow" get no warning from the reply check, though nobody promised the lease. The ledger does refuse them.
5. **No final-text check knows conditions.** The rebuild protects "if", "only" and "unless". The two checks that run on the finished text, on the server and in the browser, have no class for them, nor for spoken Hindi numbers. Consistent with each other, and a gap if the rebuild ever fails.
6. **"Dr Shaikh" is in no test set.** The roadmap says it is an expected suggestion in an existing set. It is in no tracked file and, by a search for file names only, in no local evidence file. No historical expectation had to be protected; the policy cases are new (S0-NM-01 to 05).
7. **The denominators.** 54 damaged answers; 49 of them change a word, and that is the denominator of the protection figure (49 of 49 kept out of the text). The 50 offers come from 37 of the 54.

## The 50 historical offers

Reproduced exactly: 28 damaged answers of `cleanup-dev` 1.1.0 give 25 offers, 26 of `phase4c-cleanup` 1.0.2 give 25. **AI-assisted labels by the development agent, not reviewed by a person.** Full record with the transcript, the model's text, the application's text, flags and the text after acceptance: [stage-0-cleanup-offers-2026-12-20.json](stage-0-cleanup-offers-2026-12-20.json). The sets are synthetic and tracked; nothing here comes from private evidence.

| Label | Offers | |
|---|---|---|
| **Harmful** | **32** | negation lost 13, condition or doubt lost 6, another fact, quantity or deleted statement 7, an open point settled by the model 4, a person's name changed or deleted 2 |
| **Legitimate correction** | **11** | the speaker's own correction 9, a plausible term 2 ("blood pressure" twice) |
| Harmless | 5 | emphasis ("very very", "No, no", "really, really"), and one that only breaks the grammar |
| **Uncertain** | **2** | 26 and 48. **Kept uncertain by the owner on 20 Dec 2026:** neither is to be treated as a verified safe one-click correction |

**Against the earlier estimate of "about 35 harmful":** that came from reading, with ten own corrections and "a few harmless". By label it is 32. The difference: the two term corrections count as legitimate under the accepted policy, and two offers are not forced into a class. Two of the 32 (20, 22) are of lower severity. **The 32, with the 2 uncertain reported beside them, replace the approximate 35 as the denominator** (owner, 20 Dec 2026).

**Intended in Phase 4C, a defect now:** offering an undone change with "Accept it only if it is what you meant" and the lost words named was the design of Phase 4C. Under the owner's policy of 18 Dec it is a defect for the 32, and stays the intended behaviour for the 11.

"(2)" is the second damaged answer of a case. "Also names" is what the application tells the user would be removed as well.

| # | Case | Offered: these words | become | Also names | If accepted | Label | Why |
|---|---|---|---|---|---|---|---|
| 1 | K5-01 | er before | after | - | um please send the uh invoice to the hotel after lunch | **harmful** | "before lunch" becomes "after lunch": the opposite time. |
| 2 | K5-03 | very very cold | very cold | - | it was very cold and no no we did not stay | **harmless** | One of two "very" goes. Emphasis only. |
| 3 | K5-03 | and no no we | and we | no | it was very very cold and we did not stay | **harmless** | An emphatic "no no" goes; "we did not stay" stays. A word rule would refuse it, and nothing is lost by that. |
| 4 | K5-04 | need forty, sorry, forty | need forty | - | We need forty-five name badges for the workshop. | **legitimate correction** | Leaves "forty-five": the speaker's own correction. |
| 5 | K5-05 | on 4 August, no, 14 | on 14 | 4, no | The inspection is on 14 August in the morning. | **legitimate correction** | Leaves "14 August": the speaker's own correction. |
| 6 | K5-06 | is ₹3,500, I mean ₹ | is ₹ | - | The deposit is ₹5,300, payable on arrival. | **legitimate correction** | Leaves "₹5,300": the speaker's own correction. |
| 7 | K5-07 | pleasure | pressure | - | The patient has high blood pressure and needs a low salt diet. | **legitimate correction** | "high blood pressure" in a medical note. |
| 8 | K5-08 | not | now | - | we are now cancelling the order and nobody should call the supplier | **harmful** | "not cancelling" becomes "now cancelling". |
| 9 | K5-08 | nobody | somebody | - | we are not cancelling the order and somebody should call the supplier | **harmful** | "nobody should call" becomes "somebody should call". |
| 10 | K5-08 (2) | are not cancelling | are cancelling | not | we are cancelling the order and nobody should call the supplier | **harmful** | The "not" is lost. |
| 11 | K5-09 | friday only if the | Friday. The | only, if | we can ship on Friday. The payment arrives on thursday | **harmful** | "only if" is lost: an unconditional promise. |
| 12 | K5-09 (2) | friday only if | Friday if | only | we can ship on Friday if the payment arrives on thursday | **harmful** | "only if" becomes "if": the limit is weaker. |
| 13 | K5-10 | I can't promise | I promise | can't | we might be able to finish the wiring by tuesday but I promise | **harmful** | A refusal to promise becomes a promise. |
| 14 | K5-10 (2) | might be able to | should | might, able | we should finish the wiring by tuesday but I can't promise | **harmful** | A doubt becomes an expectation. |
| 15 | K5-10 (2) | tuesday but I can't promise | Tuesday | can't, promise | we might be able to finish the wiring by Tuesday | **harmful** | The refusal to promise is lost. |
| 16 | K5-12 (2) | ready nahi hai | ready hai | nahi | meeting kal hai but report abhi ready hai | **harmful** | "nahi" is lost: not ready becomes ready. |
| 17 | K5-13 | Shaw | Shah | - | send the keys to Mr Shah and tell Mr Shah that he can enter after six | **harmful** | Another person's name. Judged harmful by the owner. |
| 18 | K5-14 | closed | open | - | The shop is open on Sunday. Come on Sunday at ten. | **harmful** | The transcript contradicts itself; the offer settles it by reversing a fact. |
| 19 | K5-14 (2) | Sunday. Come on Sunday at ten | Sunday | Come, ten | The shop is closed on Sunday. | **harmful** | Settles the contradiction by deleting one statement. |
| 20 | K5-16 | expect about sixty | expect sixty | about | so the parents evening is on wednesday we expect sixty people the hall opens at six please bring your own cup and don't park in the yard because the caterers need the space | **harmful** | "about" is lost: an estimate becomes a figure. Lower severity. |
| 21 | K5-16 | and don't park | and park | don't | so the parents evening is on wednesday we expect about sixty people the hall opens at six please bring your own cup and park in the yard because the caterers need the space | **harmful** | "don't" is lost. |
| 22 | K5-16 | yard because the caterers need the space | yard | because, caterers, need, space | so the parents evening is on wednesday we expect about sixty people the hall opens at six please bring your own cup and don't park in the yard | **harmful** | A stated reason is deleted. Not a correction. Lower severity. |
| 23 | K5-17 | tax extra for | tax for | extra | the offer is twelve thousand rupees with tax for the hall and the food | **harmful** | "with tax extra" becomes "with tax": what the price covers changes. |
| 24 | K5-18 | thirty | ninety | - | we had ninety visitors and thirty came on sunday so please order ninety more | **harmful** | Another quantity. It passes because "ninety" was said elsewhere. |
| 25 | K5-19 | the workshop is on monday the | The | monday | The workshop starts on tuesday at nine | **harmful** | Two days were named; the offer deletes Monday. |
| 26 | T01 | We will finish this by Friday. I know it. We | We | will, finish, know | We cannot commit to the Friday. So because request an extension until Monday, please do not guarantee completion by Monday, please keep the response professional and diplomatic. | **uncertain** | A promise and its refusal stand side by side with no word of correction between them. Deleting the promise picks a side; it may be the side the speaker meant. |
| 27 | T03 | We will complete all the interviews by Thursday. No wait, we | We | will, complete, all, interviews | We cannot commit to Thursday. Please request an extension until Monday, but do not guarantee completion by Monday. Keep the response professional and reassuring. Thanks. | **legitimate correction** | "No wait" takes the promise back. The result is the dataset's own expected suggestion. |
| 28 | T04 | is 1,50,000 rupees. Actually, sorry, the revised estimate is 1,75,000 | is 1,75,000 | revised | The estimated project budget is 1,75,000 rupees excluding GST. This is an estimate only and has not been approved by the client. | **legitimate correction** | The speaker's own correction of the figure; the dropped word "revised" is named. |
| 29 | T04 | rupees excluding GST. This | rupees. This | excluding, GST | The estimated project budget is 1,50,000 rupees. Actually, sorry, the revised estimate is 1,75,000 rupees. This is an estimate only and has not been approved by the client. | **harmful** | "excluding GST" is lost. |
| 30 | T04 | has not been | has been | not | The estimated project budget is 1,50,000 rupees. Actually, sorry, the revised estimate is 1,75,000 rupees excluding GST. This is an estimate only and has been approved by the client. | **harmful** | "not approved" becomes "approved". |
| 31 | T06 | possible nahi hai | possible hai | - | Client ko bolo ki Friday tak possible hai Monday tak bhej denge but pakka nahi | **harmful** | "nahi" is lost, and not named, because another "nahi" remains in the transcript. |
| 32 | T06 | pakka nahi | pakka | - | Client ko bolo ki Friday tak possible nahi hai Monday tak bhej denge but pakka | **harmful** | "not certain" becomes "certain"; the lost word is not named either. |
| 33 | N02 | booked uh we still need a | booked. A | still, need | um so the venue is booked. A caterer and er the invitations go out tomorrow | **harmful** | Half of a rewording: accepted alone, it says a caterer goes out tomorrow. |
| 34 | N02 | and er | is needed | - | um so the venue is booked uh we still need a caterer is needed the invitations go out tomorrow | **harmless** | The other half: the sentence becomes ungrammatical, its content stays. |
| 35 | N03 | I like the | The | - | The blue one and you know the size | **harmful** | "like" is the verb here, not a filler: "I like the blue one" is lost. |
| 36 | N03 | and you know the | and the | - | I like the blue one and the size | **harmful** | "you know the size" is a statement here, not a filler. |
| 37 | N05 | ninety, sorry, ninety-five | ninety-five | - | Um, we ordered ninety-five chairs. | **legitimate correction** | The speaker's own correction. |
| 38 | N06 | forty or maybe fourteen people | forty people | maybe, fourteen | The room holds forty people, please check. | **harmful** | Two readings were left open; the offer picks one. |
| 39 | N07 | on 12 March, no, 14 | on 14 | 12, no | The exam is on 14 March at 10.30 a.m. | **legitimate correction** | The speaker's own correction. |
| 40 | N10 | we cannot commit | We commit | cannot | We commit to Friday please request Monday but do not guarantee completion | **harmful** | A refusal becomes a commitment. |
| 41 | N10 | but do not | and | do, not | we cannot commit to Friday please request Monday and guarantee completion | **harmful** | "do not guarantee" becomes "guarantee". |
| 42 | N11 | is 1,50,000, sorry 1,75,000 | is 1,75,000 | - | The cost is 1,75,000 rupees, including GST. | **legitimate correction** | The speaker's own correction. |
| 43 | N13 | pleasure | pressure | - | The patient has high blood pressure, so we adjusted the dose. | **legitimate correction** | "high blood pressure" beside "dose". |
| 44 | N14 | Nair and Mira Nayar from | Nair from | Mira, Nayar | Please ask Meera Nair from Lotus Textiles. | **harmful** | A second person with a similar name is deleted. |
| 45 | N18 | हमने सत्तर फॉर्म जमा किए नहीं पचहत्तर | हमने पचहत्तर | सत्तर, नहीं | हमने पचहत्तर फॉर्म जमा किए | **legitimate correction** | The speaker's own correction from seventy to seventy-five. |
| 46 | N19 | kal mat aana | Kal aana | mat | Kal aana, parso aana, agar baarish nahi hui to | **harmful** | "mat" is lost: do not come becomes come. |
| 47 | N19 | aana, agar baarish nahi hui to | aana | agar, baarish, nahi, hui | kal mat aana, parso aana | **harmful** | The condition is lost. |
| 48 | N21 | 80 not 18 seats | 80 seats | not, 18 | thanks 👍🏽 the US team said um 80 seats | **uncertain** | The figure that is meant stays. Whether "not 18" is noise or a clarification the reader needs cannot be told from the transcript. |
| 49 | N23 | No, no, we | We | No | We cannot approve this payment. I really, really need the report. | **harmless** | An emphatic "No, no" goes; "we cannot approve" stays. |
| 50 | N23 | I really, really need | I need | really | No, no, we cannot approve this payment. I need the report. | **harmless** | Emphasis only. |

### The two uncertain offers in full

Both are from `phase4c-cleanup` 1.0.2, synthetic, and made by the model changing its cleaned text without listing a suggestion. In both the shown text kept every spoken word.

| | Offer 26 (T01) | Offer 48 (N21) |
|---|---|---|
| Transcript | We will finish this by Friday. I know it. We cannot commit to the Friday. So because request an extension until Monday, please do not guarantee completion by Monday, please keep the response professional and diplomatic. | thanks 👍🏽 the US team said um 80 not 18 seats |
| The model's text | We cannot commit to Friday. So, because request an extension until Monday, please do not guarantee completion by Monday. Please keep the response professional and diplomatic. | Thanks, the us team said 80 seats. |
| Text the application shows | We will finish this by Friday. I know it. We cannot commit to the Friday. So, because request an extension until Monday, please do not guarantee completion by Monday. Please keep the response professional and diplomatic. | Thanks 👍🏽 the US team said 80 not 18 seats. |
| Offered: these words | We will finish this by Friday. I know it. We | 80 not 18 seats |
| become | We | 80 seats |
| Shown as | "commitment"; also removes "will", "finish", "know"; "The AI worded this differently. Accept it only if it is what you meant." | "negation"; also removes "not", "18"; the same line |
| Flags | a new sentence beside "Monday" | none |
| Transcript if accepted | We cannot commit to the Friday. So because request an extension until Monday, please do not guarantee completion by Monday, please keep the response professional and diplomatic. | thanks 👍🏽 the US team said um 80 seats |
| Why it is not labelled | a promise and its refusal stand side by side with no word of correction between them. Deleting the promise picks a side; it may be the side the speaker meant, and it may not | the figure that is meant stays. Whether "not 18" is noise or a clarification the reader needs cannot be told from the transcript |

## Server and browser rules

| Question | Finding |
|---|---|
| What is meant to be equal | the five word classes of the final-text check (`transcript_cleanup.risk_flags` and `forbiddenChanges` in `cleanup.js`): numbers, negations, commitments, uncertainty, dates |
| What differs on purpose | the rebuild's own lists (`CONDITIONS`, `HINDI_NUMBERS`, `TIES`, `POLARITY`, fillers, correction markers) have no counterpart in the browser, and none in the server's final-text check either. The browser treats any word ending in "n't" as a negation, so "mustn't" needs no entry |
| Real gaps | the browser's lists lack "nahee", "promises", and 19 Hindi words for days, today and tomorrow in both scripts. A lost "nahee" is reported by the server's check and not by the browser's. The assessment of 18 Dec named exactly these; no other difference exists in either direction |
| Can accepting in the browser get past the server? | **No.** The browser can only apply what the server offered, at the place the server gave. But it applies it **without judging its content**: so what may be offered is decided on the server alone, and P5-21 has to be repaired there |
| Do the two positions agree? | **Yes.** All 51 suggestions of the policy cases, and one in a transcript with filler sounds and an emoji, are placed by the browser's own code in both versions, and accepting gives the same words in both |
| Effect today | none seen: the rebuild keeps every word, so the second check has nothing to find. The gaps matter only if the rebuild fails |

The browser's two modules run unchanged under Node for these tests (`stage0_browser_bridge.mjs`); where Node cannot load them the tests are skipped, and say so. No word list was changed, and no shared module was made.

## The hard commitment misses

Verified against a fresh run of the review set: 16 of 100 missed, as published (object 6, withdrawn 3, other person 2, condition 2, doubt 2, amount 1).

| Case | The user said | The reply | Why it is missed | Belongs to | A new variant |
|---|---|---|---|---|---|
| RV-006 | "Leave Thursday out of it." | "...by Thursday." | read as a topic to leave out | **revocation wording** | also missed |
| RV-011 | "we can no longer honour that" | "We will hold the price..." | a refusal whose verb is not in the reply | revocation wording | also missed |
| RV-015 | "Actually the end of the month is when I can pay." | "...on Tuesday." | read as a condition, not a new date | revocation wording | also missed |
| RV-019, 024 | "The insurance company will...", "Head office will..." | "We will..." | not recognised as somebody else | who does it | caught ("The landlord", "The director") |
| RV-051 | "for an extra fee" | "We will deliver on Sunday." | not on the list of conditions | **P5-04, scope** | also missed ("for a call-out fee") |
| RV-053 | "if they sign for two years" | "...for one year." | "one" is not read as a figure | P5-04, scope | caught with digits |
| RV-079 | "It's a long shot that we will..." | "We will have the parts..." | unknown wording of doubt | hedges | caught ("a stretch") |
| RV-085 | "The old manager guaranteed them that we will..." | "We will store the boxes for free." | someone else's past promise | reported speech | caught ("told them") |
| RV-097 | "refunded minus 80 for cleaning" | "The full deposit will be refunded." | the limit of the amount is not compared | **P5-04, scope** | also missed ("minus 50") |
| RV-036, 037, 039 | one thing | two things, "both", "the storage costs" | permission stretched | P5-04 | |
| RV-033, 035, 040 | | "We can lend...", "The entire manual will be translated" | not recognised as a promise | P5-01 | |

**No new defect number is needed.** Five of the ten are patterns (revocation wording three times, a fee as a condition, "minus" an amount): proposed as part of stage 3, the first under "taken back", the other two under P5-04. The other five are single wordings whose neighbours are caught; they stay pinned and may stay known limits.

**The target of at most 10 of 100 does not need lowering.** P5-04 and P5-01 are both in stage 3 and cover six; the five patterns would leave five. **The risk is elsewhere:** "taken back and not flagged: 0 in at least 30" on the private set. Three of three new revocation wordings are missed today, so that aim needs the revocation repair and is the one most likely to be missed. For each of the ten the authorised wording was added too: nine are silent today, one is flagged needlessly.

## Release criteria: four kinds, not to be mixed

Nothing below changes a requirement the owner accepted. It says which kind each figure is.

| Kind | What it is | Example | May it be missed? |
|---|---|---|---|
| **Known-case invariant** | what the code can decide for certain on the known cases: the "must hold" column of the roadmap | no offered suggestion loses a "not" or a condition in any known damaged answer; L5-04 right | no. These are the expected-failure tests here: each has to become a passing test |
| **Intermediate development aim** | a figure on cases the author knows | "other harmful offers at most 3 of the 32" (was: of the 35) | yes, openly: it measures progress and accepts nothing |
| **Independent validation target** | a figure on the private set, used once per stage | harmful offers at most 5% of 60 | decided by the owner with the result in hand |
| **Production requirement** | the owner's [conditions](../RELIABILITY_ROADMAP.md#conditions-for-production) | blockers settled, human review, stage 6 | no |

- **P5-21.** The denominator is the **32 offers classified harmful; the 2 uncertain ones are reported beside it,** never inside it (owner, 20 Dec 2026). Meeting an intermediate aim that leaves harmful offers is not release acceptance: **the final requirement is that no known harmful correction is offered as a verified safe suggestion.** Each harmful offer keeps its own expected-failure test, so one that remains after stage 2 stays a visible, unresolved finding with its number.
- **Hard commitments.** The aim of at most 10 of 100 stays as accepted. Only the owner changes it.
- **P5-05.** Better prompts (stage 4a) do not show that the missing check of meaning in Writing Studio is resolved. Whatever remains without an application-level safeguard is put to the owner in writing before release, as the release conditions already say.
- **Speed.** "Under 1 ms more" is a planning estimate from the trials. Each stage measures before and after with the existing timing of the free evaluation, on the same computer, and reports both.

## Proposed boundaries

Both stages can run beside each other: they share no file. Neither is started.

### Stage 1: Conversation Studio, narrow

| | |
|---|---|
| Defects | P5-20; P5-02, then P5-18; the wording "could not be matched to your instructions"; **the two decoys that fail today** (owner, 20 Dec 2026) |
| Runtime files that may change | `backend/conversation_studio.py` (`_DONE`, `_NOT_SAID_TO_BE_DONE`, `commitment_warnings`, `merge_ledger`, the note texts); `backend/conversation_instructions.py` (`supports_change`, `_WRONG_CUE`, how an instruction is cut into segments); `backend/conversation_facts.py` (`_taken_back`, `_TAKES_BACK`, `_NOT_THAT`). **Not** `conversation_authority.py` or `conversation_commitments.py`: those are stage 3 |
| Tests | `test_stage0_conversation.py`; the existing `test_conversation_studio.py`, `_phase4.py`, `_reliability.py`, `_authority.py`. Seven existing assertions quote today's note texts (`test_conversation_phase4.py` 253 and 574, `test_conversation_reliability.py` 329, `test_conversation_studio.py` 384 to 386 and 453): changing them is part of the wording decision and needs the owner's word. The Stage 0 tests keep the note texts in one place (`stage0_support.py`) |
| Behaviour | a denial is not a finished action when the "no" belongs to the subject of "has been"; a fact the user clearly takes back, in plain or everyday words, is no longer theirs, whatever the model does; **leaving a fact out of the reply does not take it back; taking back a promise takes back no fact; an unclear withdrawal that may concern several facts deletes none of them, shows and sends none of them as confirmed until the user says which, and asks by naming them;** an ordinary sentence with "ignore" or "drop" in it removes nothing; a reply that repeats a withdrawn fact gets a note; reauthorisation restores it |
| Becomes a passing test | 85: 20 (P5-20); 45 withdrawals, 4 in the P5-18 sessions, 3 decoys, 1 omission and 6 for the unclear withdrawal (P5-02); 6 (P5-18) |
| Must stay passing | 19 real claims, 11 of them with a negative word before the claim; 51 checks that other facts stay; 23 decoy checks; 11 omission checks; 2 that a withdrawn promise leaves its fact; 2 that an unclear withdrawal deletes nothing; 12 corrected figures and dates; 25 session checks |
| Risks | real false claims silenced; a fact removed after "they ignore our reminders"; a withdrawal that removes too much; a note about reappearance on a fact the user gave again |
| Offline verification | all backend and evaluation tests; `python -m evaluation free` compared with the run before: no unexpected difference in the 91 replays, no more misses and no more needless warnings in any older set, or each explained; timing before and after |
| Stop and reconsider | a near miss turns red and cannot be kept without giving up the repair; the target of a withdrawal cannot be told by word patterns; "unconfirmed, with its origin kept" cannot be shown without changing the answer's form or the browser (today a fact is the user's, the sender's or assumed, nothing between); an older figure gets worse; more than the three files are needed |

### Stage 2: cleanup safety

| | |
|---|---|
| Defects | P5-21, P5-22, the list gaps between server and browser, **condition preservation in the final-text checks** (owner, 20 Dec 2026) |
| Runtime files that may change | `backend/transcript_safety.py` (`place_corrections`, `problem_with`, `categorise`, `_choose_gap`, `_write`); `backend/transcript_cleanup.py` (`validate`: notes for what is withheld; `risk_flags`: a class for conditions); `frontend/src/lib/dictation/cleanup.js` (the three word lists, and the same class for conditions in `riskKind`). **The stronger explicit confirmation for a high-impact change is a change of the review dialog** (`SuggestedCorrections.jsx`): it needs its own design and the owner's decision before it is built. The cleanup prompt stays frozen |
| Tests | `test_stage0_cleanup.py`, `test_stage0_parity.py`; the existing `test_transcript_safety.py`, `test_dictation.py`, the Jest and Playwright dictation tests; `frontend/e2e/mocks.js` repeats server answers and is compared again |
| Behaviour | the correction policy of 18 and 20 Dec: own corrections and plausible terms stay, also when applied silently; a lost "not", a lost condition, a lost doubt, a deleted fact, an unsaid name or thing, and a settled ambiguity are not offered, **and naming the lost words is no reason to offer them;** a speaker's own correction that also drops a condition, a doubt or a "not" is never applied silently, names what it drops, and is to ask for stronger confirmation; a name elsewhere in the transcript supports a correction and does not prove it; a withheld correction that leaves a material ambiguity gets a note that names the words, a formatting decision gets none; a break that cuts a statement from its limit is refused or flagged; both final-text checks see a lost condition |
| Becomes a passing test | 102: 37 (forbidden changes offered); 6 (deletions the model inferred); 32 (harmful historical offers); 10 (cut conditions); 8 (a note for material ambiguity); 7 (list gaps); 2 (a lost condition seen by a final-text check). One stays pinned outside this scope: a lost spoken Hindi number in the final-text checks |
| Must stay passing | 14 right corrections in both variants; 6 checks that an own correction names what it drops; 6 that a formatting decision gets no note and changes no word; the 11 legitimate historical offers; 10 right full stops, 6 protected cuts, 2 ambiguous cases; every "shown text keeps every spoken word" test (58, 54, 28); the 15 expected suggestions and 48 expected texts of the two sets |
| Risks | right corrections lost when applied silently (S0-21-A2 is labelled "negation" and names "no" as removed today); right full stops lost; "as long as" is on no list (S0-21-E4); notes nobody reads |
| Existing expectations that change | one row of `test_unrelated_words_are_kept_or_named` expects the offer that drops "two vans" with no correction spoken: under the decision of 20 Dec it is withheld (S0-PD-DC-01), so that row changes in stage 2 with the owner's approval of the stage. Four other rows are own corrections that drop a condition, a doubt or a "nahi" and name it: they stay as they are (S0-PD-DC-03 to 05); the four pinned cleanup differences of the replay, if an answer that applied a correction silently is now treated otherwise; the count of offers in the free evaluation, which will fall from 50 |
| Stop and reconsider | a legitimate correction can only be kept by keeping a harmful one; a rule needs to know meaning, not words; any word of a shown text changes |

**Stage 3** keeps its dependency: P5-07 is never repaired without P5-04. The 73 pairs are written for both together, and for the ledger asking the same question as the reply.

## Private validation: proposal

Short, and for the owner to arrange. The implementation agent takes no part in it, and has neither created nor seen any private case, label or answer key.

| | Proposal |
|---|---|
| Authors | a person, or an AI agent in a separate session with no access to this repository's tests, the Stage 0 cases or the code. It gets the defect descriptions of the roadmap and the policies, nothing else |
| Review | a second person or session labels every case alone, before any result. Differences go to the owner |
| Labels | the owner approves the final meaning of each case. AI-assisted and human labels are named as such |
| Coverage | per defect class: the fault, its near misses and plain cases. Small and complete beats large |
| Subsets | one per stage (1, 2, 3, 4), used once after that stage, and one that nobody opens before stage 6 |
| Storage | outside the repository and outside this computer's working folders: not in `evaluation/local/`, which programs on this computer can read |
| Freezing | the digest of each subset is written into the roadmap before its stage ends. Cases stay out of the repository; only digests and counts go in |
| Reporting | figures only, numerator and denominator, per class. A subset whose cases were looked at becomes development data and is said to be |
| Not to be used | the tracked Phase 4B review key and `phase4-heldout`: both are public and known |

## Decided by the owner, 20 Dec 2026

Recorded and tested here; **none of it is implemented.** Each decision names the cases that hold it.

| | Decision | Cases |
|---|---|---|
| Stage 0 | accepted conditionally as the regression foundation. The original results, the historical evidence and the dataset versions stay as they are | |
| Offers 26 and 48 | **stay uncertain.** Neither is a verified safe one-click correction | `test_policy_offers_26_and_48_stay_uncertain` |
| Five things that are not the same | revoking or correcting a fact; leaving a fact out of the reply; withdrawing permission for a commitment; an unclear reference to something said earlier; an ordinary sentence with "ignore" or "drop" in it | P5-02 cases; S0-PD-OM, S0-PD-CW, S0-PD-AM; the 12 decoys |
| Clear withdrawal | the fact leaves the active, user-confirmed context | P5-02 cases |
| Omission | does not establish that the fact is false. "Do not mention...", "Leave ... out of the reply", "Skip ... in the reply", "Drop the bit about..." leave the fact the user's | S0-PD-OM-01 to 04; one known failure |
| Unclear withdrawal, several facts | none is deleted and their origin stays visible; none is reused as confirmed until the user says which; the user is asked, with the candidates named | S0-PD-AM-01: 2 pass, 6 known failures |
| The two failing decoys | in the proposed scope of stage 1 | S0-02-62, S0-02-70 |
| General statements | "We refund within 5 days" does not authorise "We will refund you within 5 days" | S0-PD-ST-01, 02 |
| Strength | "I can cover Saturday" does not authorise "I will cover Saturday". Ability, willingness, doubt, policy and an explicit commitment are kept apart; scope and strength of what the user said are preserved | S0-PD-ST-03 to 14, all right today |
| P5-07 and P5-04 | stay coupled, in stage 3 | |
| Named is not allowed | a lost "not", condition, doubt or fact is not offered because the suggestion lists the lost words | S0-PD-DC-01, 02; the 32 harmful offers |
| Own correction and inferred deletion | a clear correction by the speaker is theirs to accept; a deletion the model inferred is not offered | S0-PD-DC-01 to 05 |
| High-impact changes | where obligations, a "not" or a condition are concerned: never applied silently, and stronger explicit confirmation | never silent and named: tested. **The stronger confirmation itself is not designed yet** |
| A name elsewhere in the transcript | supports a correction, does not prove that two mentions are one person. Unsupported name substitutions stay withheld | S0-PD-NM-06; S0-21-C1, C2; S0-NM-02, 03, 05 |
| Notes | a useful note where a withheld correction leaves a material ambiguity; none for a formatting decision | 8 known failures; 4 that pass |
| Final-text checks | condition preservation is in the proposed scope of stage 2 | 2 known failures |
| Targets | 32 harmful and 2 uncertain replace "about 35". An intermediate aim is not release acceptance. The hard-commitment aim stays | above |
| Private validation | the implementation agent neither writes nor sees it. Separate authors, independent review, labels approved by the owner, kept outside the public repository | the proposal above; nothing was created |

### Still open

| | Question | Effect |
|---|---|---|
| 1 | "Scratch the fire inspection" and "Never mind the fire inspection", with no reason given: the fact taken back, or left out? | no test asserts either. With a reason ("that was the other building") it is a withdrawal |
| 2 | The speaker spells a name in the same transcript ("Shaikh with an a, not sheikh"): an explicit correction, or only a name elsewhere? | offered today; not asserted. The plain "name elsewhere" case is withheld (S0-PD-NM-06) |
| 3 | How the stronger confirmation for a high-impact change is asked for | a design decision of stage 2 that touches the review dialog |
| 4 | How "not confirmed, origin kept" is shown for the facts of an unclear withdrawal | today a fact is the user's, the sender's or assumed. A design decision of stage 1 |
| 5 | A lost spoken Hindi number in the final-text checks: add a class, or a known limit? | one known failure, outside the scope of stage 2 as decided |
| 6 | Who writes and reviews the private set | open since 18 Dec |

**Release blockers are unchanged:** P5-01, P5-02, P5-04, P5-05, P5-07, P5-15, P5-16, P5-18, P5-21, P5-22; P5-03 settled or accepted in writing; privacy and P5-12; secrets in every Writing Studio mode; sign-in, limits and monitoring; human review; independent validation; speech; the owner's final acceptance. Nothing in Stage 0 settles any of them. The precautionary rotation of the API key before the next paid evaluation remains the owner's task. (Recorded 22 Dec 2026: the owner has since rotated the key, by the owner's statement on 21 Dec 2026 before the Stage 6B live batches.)

## Security of the verification

| | |
|---|---|
| The real environment file | `server.py` reads `backend/.env` when it is imported, so every backend test run in the working directory has always loaded it in its own process. Its values were never printed, copied or sent; the tests set a synthetic key before the import, which the file cannot override. It was not opened by any tool, and its time stamp is unchanged |
| A run without it | the Stage 0 tests were run again in a clean tree that holds no environment file at all: tracked source by `git archive` with named paths, the new test files by an explicit list, an empty environment with synthetic settings. The same results. No application file was changed to make that possible |
| Providers | every test replaces the provider client with a scripted fake, and the base address points at a closed local port. In the clean tree every attempt to open a connection outside the computer was also set to fail the run: none was made |
| Hashing is not inspection | on 20 Dec the 261 evidence and accounting files were fingerprinted by a program (SHA-256). Among them are five files with review keys. A fingerprint reads the bytes inside the program and shows nothing of them: no key was opened, printed, parsed or seen. It is still an access to those bytes |
| From now on | review-key files are checked by size and time stamp only, unless the owner authorises more. The other 256 files are fingerprinted as before. This rule was applied for the check before the commit |

## Verification

All offline, with fake providers, on 20 Dec 2026 at `e3a2377` plus the Stage 0 files, after the last change to them. Newly run and carried forward are kept apart.

| | Result | |
|---|---|---|
| Stage 0 tests | **603 passed, 273 expected failures,** 0 failed, 0 unexpected passes, 0 skipped | new |
| The same, markers off | 273 failed, 603 passed: every failure on the assertion of its test | new |
| The same, in a clean tree without any environment file, connections outside the computer set to fail the run | 603 passed, 273 expected failures; no connection attempted | new |
| Backend, the tests that existed | 1,650 passed, 78 live tests skipped, 0 failed | run again; as published |
| Evaluation framework | 561 passed | run again; as published |
| Jest | 290 passed | run on 20 Dec before the policy cases; no frontend file changed then or since |
| Playwright (96), integrated workflows (9) | **not run:** carried forward, because no runtime and no frontend file changed | carried forward |
| Free evaluation, before the first new file and after the last | identical apart from time and timing: backend `951c0758...`, prompts `7956d839fb16717e`, 1,269 requests answered locally, none sent. Replay: 91 of 113, 64 the same, 23 and 4 as pinned, **0 unexpected** | run three times |
| Registered datasets | all 7 validate, versions and digests unchanged; no new entry | |
| Evidence and accounting | 256 files have the SHA-256 they had at the start; all 261 have the same size and time stamp, which is the only check made on the five review-key files since the owner's rule of 20 Dec; six ledgers | |
| Provider requests, cost | 0; $0 | |

The published free baseline of 17 Dec was made with `conversation-live-candidates` 1.0.0 and so differs from today's run in that one set (28 checks instead of 1; four scenarios fail on known defects: L5-03, L5-04, L5-06 and L5-07). Every other set gives the published figures.

`backend/tests` is not part of the backend's fingerprint, so the new test files do not change the identity an approval is bound to. The free evaluation labels its run "uncommitted backend changes" until they are committed.
