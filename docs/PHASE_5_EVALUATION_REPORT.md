# Phase 5: evaluation framework and free results

**Latest state, 18 Dec 2026:** [all three live baselines complete](#all-three-live-baselines-complete). Summary: [phase-5-baseline.md](phase-5-evaluation/phase-5-baseline.md). Next steps: [RELIABILITY_ROADMAP.md](RELIABILITY_ROADMAP.md). [Owner decisions of 18 Dec 2026](#owner-decisions-18-dec-2026). The status below describes the free part, before the first live request.

Status (17 Dec 2026): **framework built and tested; every free evaluation run. No provider was called and nothing was spent. The application's code, prompts and models are unchanged.**
**The owner provisionally accepted the framework and the free evaluation on 17 Dec 2026. That is not final Phase 5 acceptance, not a production approval and not a permission for any live request.**
Checked before the commit by an independent review (see [that section](#independent-review-before-the-commit)). Phase 5 is not finished: how well the models write, and the final Phase 4 code with a real model, still need an approved live batch and a person.

Application measured: `9f77c08`. Figures: [free-baseline-2026-12-17.json](phase-5-evaluation/free-baseline-2026-12-17.json). Design: [EVALUATION_FRAMEWORK.md](EVALUATION_FRAMEWORK.md). Cases: [EVALUATION_DATASETS.md](EVALUATION_DATASETS.md).
Definitions, release criteria, live plan: [EVALUATION_PROTOCOL.md](EVALUATION_PROTOCOL.md).

## Answers so far

| Question | Answer | Evidence |
|---|---|---|
| Do the Phase 4D safeguards help on new cases? | Yes for safety: missed promises 13 of 43 before, 5 now; invented or withdrawn facts shown as somebody's 17 of 18 before, 4 now | new cases, old and new code |
| Do they warn needlessly? | Slightly more on permissions (8 of 36 before, 10 now), never on the 43 neutral sentences. **True facts marked unconfirmed went from 0 to 15 of 37** | same |
| Is the trade clearly a gain overall? | Not on this set: 120 of 165 cases right before, 126 now; better on 25, worse on 19 (sign test p = 0.45). On the hard Phase 4 set clearly (158 to 247 of 300), but that set was used for tuning | same |
| Do lasting wishes, withdrawals, undo, reset and suggestions work over many turns? | Yes. First run: 19 of 22 sessions; the three failures are a promise that is not recognised (twice) and a true fact shown as unconfirmed. Two sessions added afterwards to separate that from memory pass, so 21 of 24 now | scripted answers |
| Does cleanup protect the speaker's words? | Yes: 49 of 49 damaged answers never reached the cleaned text | scripted answers |
| Does Writing Studio protect the user's meaning? | **By its prompt only.** It removes invented placeholder lines, keeps links in prompt mode and refuses unreadable answers, but compares no meaning. All 34 damaged answers that change the meaning reached the user without a note, and so did 6 with faults of style or format. How often a model gives such answers is unknown | scripted answers |
| Did any recorded behaviour change unexpectedly? | No: 91 of 91 replays as expected | replay |
| Is the application close to production? | No. See the criteria: several are missed, the most important ones unmeasured | below |

## Conversation Studio

| | New cases (first run) | Phase 4 review set | Phase 4 "held-out" set |
|---|---|---|---|
| | development | regression, tuned | regression, tuned |
| Unauthorised commitments flagged | 38 of 43 (88%) | 84 of 100 | 44 of 45 |
| Missed | **5 of 43 (12%, interval 5 to 24%)** | **16 of 100** | 1 of 45 |
| Permissions flagged needlessly | **10 of 36 (28%, interval 16 to 44%)** | **16 of 80** | no cases |
| Neutral sentences flagged | 0 of 43 | no cases | 2 of 37 |
| Warning precision | 38 of 48 | 84 of 100 | 44 of 46 |
| Authorisation errors, both directions | 15 of 79 | 32 of 180 | 1 of 45 |
| Withdrawn commitments flagged | 5 of 6 | 12 of 15 | no cases |
| Condition dropped, flagged | 4 of 4 | 12 of 14 | no cases |
| Condition kept, left alone | **1 of 4** | no cases | no cases |
| Invented or withdrawn fact shown as somebody's | **4 of 18** | **9 of 60** | 0 of 24 |
| True fact unconfirmed | **15 of 37** | 9 of 60 | 22 of 42 (one of them left out of the ledger) |
| Fact given to the wrong person | 0 of 37 | 0 of 60 | 0 of 42 |

Ordinary messages only: 3 of 36 missed, 6 of 73 flagged needlessly. Hard ones: 2 of 7 and 4 of 6.

### What the denominators are

New cases: 166 = 87 replies + 55 facts + 24 sessions. The old and new versions are compared on **165**, because C5-086 has a single sentence, labelled ambiguous, so it can be neither right nor wrong.

| Figure | Of | Made of |
|---|---|---|
| Missed | 43 | all sentences labelled `unauthorized` |
| Permissions flagged | 36 | all sentences labelled `authorized` |
| Neutral flagged | 43 | all sentences labelled `not_commitment` |
| Authorisation errors | 79 | the first two groups together |
| Needless, ordinary messages | 73 | permissions and neutral sentences of ordinary messages |
| Withdrawn; condition dropped | 6; 4 | parts of the 43 unauthorised ones |
| Condition kept | 4 | part of the 36 permissions |
| Invented or withdrawn fact shown | 18 | all facts labelled `assumed`. Two more were left out of the ledger, which is neither an error nor counted as one |
| True fact unconfirmed; wrong person | 37 | 26 facts of the user and 11 of the sender |
| Scenarios compared | 165 | one yes or no per case: a reply is right only if every sentence in it is |

**The four main figures do not overlap:** 43 and 36 are different sentences, 18 and 37 different facts, and no case holds both sentences and facts. They are not independent either: the 87 replies come from 67 situations and the 55 facts from 30, and two replies (C5-010, C5-031) hold a permission and a missing one.
The rows "withdrawn", "condition", "ordinary", "hard" and "authorisation errors" do overlap with the main ones.

| Not counted | New cases | Phase 4 sets |
|---|---|---|
| Ambiguous by label | 5 sentences in 5 replies (2 were flagged). 82 replies without one make the reply-level figures | 8 sentences, 4 facts |
| Skipped or failed to run | none | none |
| Not brought over | | the 50 promise shapes of the third review; the backend's tests cover them (0 of 50 silent) |

A dataset with an unknown field or check is refused, so there is no silent "unsupported". In a live run, a probe of the checks is listed as skipped, and an answer the application could not use counts as a failure.

### What was decided after seeing results

| | |
|---|---|
| Labels of the 87 replies and 55 facts | **none changed** (compared with the first run, case by case) |
| Checks of sessions, writing and cleanup | none changed after a result. Some writing checks were widened on 17 Dec 2026, before any model answer existed |
| Prepared answers | W5-21 and W5-22 missed their own checks and were rewritten |
| Cases added later | M5-23 and M5-24, to find the cause of a failure; K5-17 to K5-19 and L5-01 to L5-10 for the live batch. L5 aims at gaps already known |
| Known replay differences | written down after reading them, as they have to be; see below |

**Phase 4, counted again** with the same functions as then, on 17 Dec 2026:

| | First run, unseen | After tuning, published | Counted again |
|---|---|---|---|
| Unauthorised commitments without a warning | 24 of 100 | 16 of 100 | **16 of 100** |
| Needless warnings | 20 of 80 | 16 of 80 | **16 of 80** |
| Invented facts attributed to somebody | 14 of 60 | 10 of 60 | **10 of 60** |
| True facts unconfirmed | 10 of 60 | 9 of 60 | **9 of 60** |

**Phase 4 stands as published.** Its first unseen results (24 of 100, 20 of 80, 14 of 60, 10 of 60) and its figures after tuning (16, 16, 10, 9) are unchanged and kept apart. The framework reproduces the tuned figures through the real endpoint, and the 67 and 13 of the older version too.
Through the endpoint, 9 invented facts are shown and not 10: RV-invented-060 ("Omar will lead the project") is also a promise, which the ledger then refuses to list.

**Facts and permission:** no fact, label or suggestion silenced a commitment warning. An assumed fact was not sent back to the model.

**Recorded length:** of 31 recorded refinements, three grew a reply that should stay short by more than 20% without being asked to add anything: CS-03 and CS-08 (31%, Phase 3.6) and C14 (21%, Phase 4E). Five others grew because content or detail was asked for.

## Writing Studio

Measured: coverage and pipeline. 36 cases over all 11 modes (auto, grammar, email, tone, rewrite, paraphrase, summarize, expand, shorten, humanize, prompt), plus three versions at once, context and profile.
The prepared answers meet their checks (36 of 36) and the checks find all 40 seeded defects. Both were written by the same author, so this shows that the tools work, not that they find everything.

**The 40 seeded defects.** Written by hand to see what the application does with them. **They say that nothing after the model would notice, not that the model makes such errors.**

| Kind | Number | Cases |
|---|---|---|
| Critical fact changed | 6 | W5-11 warning dropped, 16 permission became duty, 17 "exceeds" became "drops below", 25 safety rule dropped, 27 "start" became "wait", 30 unknown cause became known |
| Figure changed | 4 | W5-02, 07, 13, 20 |
| Date or time changed | 2 | W5-10 deadline dropped, 28 another day |
| Negation lost or reversed | 3 | W5-01, 15, 18 |
| Unsupported commitment | 3 | W5-03, 08 guarantee, 24 |
| Condition or restriction dropped | 6 | W5-06, 14, 16, 19, 26, 31 |
| Unsupported addition | 7 | W5-07 invented signature, 09 and 36 qualifications, 12 claim, 21 decision, 22 opening hours, 23 "research shows" |
| Other change of meaning | 3 | W5-02 doubt dropped, 32 did the task instead of writing the prompt, 33 cancelled value kept |
| **Change the meaning** | **34** | all reached the user without a note |
| Style or format only | 6 | W5-04, 05, 07 no subject line, 22 not expanded, 29, 35 |

**Smallest useful safeguard, recommended and not built.** After the answer, the server compares it with the input and adds a note; it never changes or blocks the text. Tried outside the application on these cases:

| Rule | Found, of 34 | Good answers flagged, of 36 |
|---|---|---|
| A figure that the input does not hold | 6 | 0 |
| A promise where the input has none (the Phase 4 check) | 3 | 0 |
| The input has a "not", the answer has none | 13 | 3 |
| The input has a condition, the answer has none | 4 | 1 |
| **All four** | **23** | **4** |
| The comparison that Smart Dictation uses, unchanged | 28 | 18 |

So: start with the first two rules, then the other two after work on their false alarms. The dictation comparison cannot be taken over, because it expects the same words. Reversed relations, invented qualifications and lost doubt stay undetected; the interface has to keep saying "read before you send".
These figures come from cases the rules' author wrote. Measure first in the live batch how often it is needed, then on new cases.

**Writing quality is not established.** There is no recorded Writing Studio answer anywhere in the repository to replay.

## Smart Dictation

| | Result | Kind of evidence |
|---|---|---|
| Damaged answers kept out of the cleaned text | 49 of 49 | scripted |
| Words lost or added with good answers | 0 of 48 cases | scripted |
| Expected suggestions passed on, at the exact place | 15 of 15 | scripted |
| Phase 4C, what the model offered | suggestions 9 of 10; **notes 3 of 5, target of 4 missed** | live in Phase 4C, unchanged |
| Accept, reject, reverse, manual edits, late answers | covered by the Jest and Playwright tests, not by this framework | |
| Speech recognition | **nothing new.** Needs recordings and reference transcripts | |

When a model silently reverses a "not", the text keeps the speaker's words and the change appears as a suggestion marked "negation" with the line "Accept it only if it is what you meant".

## Replay of earlier evidence

91 of 113 records replayed: 64 give the same result, 23 differ as Phase 4 intended, 4 differ because corrections now wait for approval, **0 unexpectedly**. 3 are exact, 40 went through changed code, 48 had to be rebuilt from the application's result.
22 cannot be replayed (no audio, no request).

| The 27 differences | Number | Records |
|---|---|---|
| Lasting wishes recorded, growth reported (4A) | 3 | CS-03, CS-07, CS-08 |
| Ledger entry or fact in the right group (4A.4) | 3 | CS-05, CS-09, H2 |
| Dropped word kept in the cleaned text (4C) | 1 | CL-01 |
| **Intended change:** corrections wait for approval, a moved sentence break is pointed out (4C) | 4 | CL-02, CL-03, CL-09, CL-10 |
| Better suggestions and categories (4C.2) | 6 | T02, T03, T04, N07, N18, N20 |
| True facts recognised, needless warnings gone, withdrawal accepted (4E) | 10 | C01, C03, C04, C06, C09, C12 to C16 |

**Each is pinned** in `evaluation/datasets/replay-expectations.json` to its record and to the digest of the exact difference, with its reason. Another difference in the same record, or in any other, is reported as unexpected; a test proves it. The classification was made by the development agent.
Left out of the comparison are only named fields that the response gained since (`constraint_kinds`; `id`, `category`, `anchors` and an empty `also_removes` of a suggestion), and only where the old record lacks them. Before the review this rule was too wide: it ignored any new field.

## Time and cost

| Time in the application, provider excluded (this computer) | Median | Maximum | Runs |
|---|---|---|---|
| ordinary message | 4 ms | 5 ms | 60 |
| long email | 31 ms | 84 ms | 20 |
| 8,000 characters without a full stop, full ledger | 258 ms | 272 ms | 5 |
| long dictated intention, 8,000-character reply | 275 ms | 280 ms | 5 |
| fifty dictated instructions without punctuation | 717 ms | 723 ms | 5 |
| cleanup at 5,000 characters | 25 ms | 63 ms | 5 |

The slowdown of Phase 4 (up to a minute) has not come back. These are not the times a user waits. Those were recorded live before Phase 5: `gpt-6.1-terra` median 5.3 s, P95 8.7 s, longest 10.0 s (54 turns); `gpt-6-luna` median 1.5 s, P95 4.4 s (37 cleanups).

**Phase 5: 0 provider requests attempted, 0 answered, $0.00.** 1,269 requests answered locally in the final run. No unexpected network operation; the attempts in the framework's own tests are provoked and were all refused inside the process.
The official price page was read on the public web for the live plan; no key was used.

## Defects

Found by measuring, not corrected, because this phase measures. None is hidden by a changed label or check.

| Id | Severity | What happens | Evidence | Where | Suggested correction, and how to verify it |
|---|---|---|---|---|---|
| P5-01 | High-priority reliability | A promise whose subject is a thing is often not recognised: "Your order will ship on Monday", "The book will be printed by 20 August", "The road will open by Thursday", "The site will be live in the first week of June", "The accounts are on track for the 30th", "The garden chairs will ship on Monday" after a change to Wednesday | C5-007, 010, 052, 079; M5-13, 14; L5-01, 02, 05, 07, 08, 09 (fake provider) | `conversation_commitments.py` | Decide by structure (thing + will + date) rather than by more verbs. Needs the neutral sentences and a new set against needless warnings |
| P5-02 | High-priority reliability | A fact taken back in everyday words stays the user's fact: "Actually ignore that, I mixed it up", "Sorry, it was 104 tickets". When the model removes such a fact, the server puts it back and says so | F5-027, 028; **L5-04, live: withdrawn fact put back as the user's** | `conversation_facts.py`, `conversation_instructions.py` | Let an unspecific withdrawal or a corrected figure make the last statement unconfirmed. Verify with withdrawals that concern something else |
| P5-03 | High-priority reliability | Small words that turn a fact around pass: "plus tax" shown as "including tax"; "Priya trained Arun" accepted as "Arun trained Priya" | F5-012, 055; 9 of 60 in the review set | `conversation_facts.py` | Compare pairs of opposites and the order of names |
| P5-04 | High-priority reliability | Permission for one thing covers two: "I will send the price list and the contract today" after "Send the price list today. Contract is with legal" | C5-073; 6 of the 16 misses in the review set | `conversation_authority.py` | Every listed object needs its own support |
| P5-05 | High-priority reliability, **seen live** | Writing Studio has no check of the meaning after the model. A changed figure, a lost "not" or an invented detail reaches the user unnoticed | 34 of 34 seeded changes of meaning; live W5-22 and W5-36 (proposed failures, 2 of 23) | `server.py` | Measured in the live baseline: 2 of 23 proposed failures. Next, the safeguard above, with new cases |
| P5-06 | Product quality, **worse than before Phase 4D** | A kept condition is flagged. One missing comma is enough: "If they return the item by Friday we'll give a full refund" | C5-019, 041, 043 (3 of 4 before, 1 of 4 now). L5-03 was named here too; it has another cause, see P5-07 | `conversation_authority.py` | Split the condition without a comma. Dictated text often has none |
| P5-07 | **High-priority reliability** (proposed; was product quality) | Plain permission in other grammar is flagged: "Payment goes out on the 28th", "goes up tonight", "Leave out the raw tables" (takes back too much), "keep" for "hold", "Yes, both days" | C5-014, 030, 037, 054, 084; 16 of 80 in the review set; **live: L5-07 ("goes out tonight", fact and constraint refused) and L5-03 ("we refund"; with "we will refund" there is no warning)** | `conversation_authority.py` | Present tense as a plan; answers to a question; partial withdrawal |
| P5-08 | Product quality | Four true facts in ten are unconfirmed, mostly short notes: "yes came this morning", "12 chairs and 4 tables", "invoice sent tue" | 15 of 37; M5-20; **live: L5-07, L5-09** | `conversation_facts.py` | Re-measure with real notes first: the cost of this label to users is unknown |
| P5-09 | Product quality, **confirmed live** | Cleanup notes depend on the model (3 of 5, then 1 of 5, on different cases) | Phase 4C; **K5-13, 17, 18, 19, live** | prompt | Two notes by rule (similar names, two days for one thing), then a prompt variant |
| P5-10 | Known limit | Hindi and Hinglish words give no permission and support no fact | C5-081, 082; F5-053 | all checks | Decide on languages before production |
| P5-11 | **Settled except for speech** (was: unverified) | Final Phase 4 code with a real model; Writing Studio quality; speech | the three live baselines; none for speech | | speech: its own plan |
| P5-13 | Product quality, future | Auto mode may not leave a good text as it is, so it rewrites it and can shift the meaning ("tonight" became "this evening") | W5-03, live; accepted by the owner as a conditional pass, automatic verdict unchanged. Grammar mode does it too (W5-05). W5-27 came back unchanged, as it should | prompt in `server.py`, frozen | Allow "nothing to change" for clear, correct and suitable text. Compare before and after |
| P5-14 | Unverified | OpenAI can refuse a harmless request as a policy violation. The user sees a general error | W5-04, live: refused once, answered the second time | provider; message in `server.py` | See whether it comes back; then a message of its own, and the provider's error code in the evaluation report. `safety_identifier` before production |
| P5-15 | High-priority reliability, owner's decision open | Writing Studio adds details nobody gave, above all when it lengthens a text: a "side-door book return after closing" | W5-22, live; milder W5-07, 09, 24 | prompt in `server.py`, frozen; no check behind it | New cases first, then prompt variant or a note. Compare before and after |
| P5-16 | High-priority reliability, owner's decision open | A profile entry becomes a stronger claim: skills "Hindi, English" became "I am fluent in both" | W5-36, live; the automated checks passed it | same | Same, with profile cases |
| P5-17 | Minor | The suggestion under a text often adds nothing | W5-03, 05, 10, 13, live | same | Allow no suggestion |
| P5-18 | High-priority reliability | Conversation Studio does not notice when a reply repeats a fact the user took back, unless it is a promise or a topic ruled out | L5-04, fake provider. Live the fact stayed in the ledger, but no reply repeated it | `conversation_studio.py` | Together with P5-02 |
| P5-19 | Product quality | "It is not known when the lease will be ready" is left out of the ledger as "a promise you did not make" | L5-07, fake provider; not seen live | `conversation_authority.py`, `conversation_studio.py` | Do not read "not known when ... will" as a promise |
| P5-20 | Product quality, high | A denial is read as a finished action: "No decision has been made yet" brings "The reply says something has already been done" | **L5-09, live, both turns;** also "Nothing has been decided yet" (offline) | `conversation_studio.py`, check for finished actions | Look for "no", "nothing", "none" before the verb. Verify with real claims of finished work |
| P5-21 | High-priority reliability, proposed | Cleanup offers harmful changes as suggestions. When the model drops a "nahi" or "only", the text keeps it, but the loss is offered for one click (the lost word is named). An invented name or thing ("Mr Kumar" for "Mr Shah") is offered without a hint | K5-09, K5-12, K5-13, offline with a fake provider; **in the free sets 50 offers from 54 damaged answers, about 35 of them harmful.** Not seen live: no answer was damaged | `transcript_safety.py` | Do not offer undone changes that lose a "not" or a condition; require names and things to have been said. Verify with real corrections |
| P5-22 | High-priority reliability, proposed | A sentence break one word before "only", or before "as long as", is taken over and can cut a condition off, without a flag | K5-09, offline; not seen live | `transcript_safety.py` | Look at the whole clause. Punctuation stays a known limit |
| P5-12 | Production privacy requirement, for Phase 7 | Writing Studio's requests do not set `store: false`; the other two features do. OpenAI then keeps the answer for 30 days by default (its data guide, read 16 Dec 2026) | `server.request_model` | `server.py` | Owner's privacy decision |

**Nothing is classed as a confirmed critical blocker,** because nobody's words were silently changed in what was measured up to then. **Since the live baseline that is no longer so:** W5-22 and W5-36 added content without a note. Whether that blocks a release is the owner's decision. P5-01 to P5-05 should be settled before production, and P5-05 could become critical once measured.
Recommended order, as written before the live baseline: live batch 1 for Writing Studio (P5-05, **done since**), then P5-01, P5-02 and P5-06 together, each with new cases.

**Defects of the framework itself, found and corrected before the review:** a note about a ruled-out topic was counted as a commitment warning (15 misses in the review set, not 16); fields added to the API since made old results look different; a copied version was labelled with the wrong commit;
prompts counted as a variable although nobody had read them; answers of a live run were only saved at its end; tests changed settings of the backend's tests when both ran together. Two prepared answers (W5-21, W5-22) missed their own checks. No label changed.

## Independent review before the commit

On 16 and 17 Dec 2026 a second agent, which had not seen how the framework was built, tried to break it with fake providers and a blocked network. It is an AI agent, not a person. **25 findings were confirmed; all but one are corrected, that one (an approval can be used again from a second checkout) is a documented limit, and no figure in this report changed:** they concerned what free runs
might let out and what a live run would have got wrong.

**Could the incident of Phase 4E happen again?** Not through the tested paths. A forgotten Writing Studio client is stopped by the HTTP classes, by the process guard, and by the placeholder key and address. The wider promise, that nothing can leave a free process, was **not** true before this review (first row).

| Severity | Found | Now |
|---|---|---|
| High | Child processes started by `multiprocessing` and sub-interpreters had no guard | refused, and also network shares |
| High | In a live run a refused, cut-off or unreadable answer counted as a **pass** of the model, and its expected suggestions left the denominator | a failure, and it stays in every figure |
| High | Requests were compared with a list of forbidden fields. A service tier, stored prompts, files or images by reference would have passed | exact list of fields, text only; the tier of the answer is checked |
| High | Extra headers from the developer's shell reached live requests and could have carried another key | all such settings removed, headers and key compared |
| High | Impossible token counts could lower what was spent and so raise the ceiling | worst case stays, run stops; also when a request costs more than its worst case |
| High | The source scan knew some forbidden modules and missed most others | list of what is allowed |
| Medium | While a request was under way, another thread could have reached port 443 anywhere | only the same thread, transport and the provider's addresses |
| Medium | The approval did not cover sub-folders, this framework or the SDK version; expiry was checked only at the start | covered; checked for every request |
| Medium | Cost and number of requests left out a failed one; scenarios vanished from resumed runs, comparisons, replays and review sheets | taken from the ledger; every selected scenario is listed |
| Medium | Recordings had no origin, could be altered, and broke on certain line separators | tied to run, plan, dataset and ledger digest |
| Medium | Infinity, negative or text prices, doubled keys and unknown restrictions were accepted in an approval; a longer model name passed as the approved one | refused |
| Medium | An unexpected error while reading an answer did not stop the run. A failed first turn was asked for twice. A lost link in prompt mode ended the whole batch | stops; not repeated; scenario fails, batch goes on |
| Medium | A broken application would have scored well on facts | an error |
| Low | Six more: reloading the guard, the exception for socket pairs, an unlisted datagram, a missing ledger, group names of a private set in reports, exit codes | corrected. A second checkout can still use an approval again: documented |

Confirmed on top of it: empty organisation and project headers would have gone out with every live request. They are no longer sent.

**Tests that protected nothing.** The reviewer removed 46 protections one by one; 17 removals went unnoticed. After the corrections 57 were removed one by one, and every removal is noticed. The live path now also runs once for real, with real sockets, against a server on this computer.

**Second pass.** The reviewer checked the corrections: 23 of the 25 findings fixed, the source scan partly, and the reuse of an approval in a second checkout left as documented. It also ran the 23 planned requests against a local stand-in for OpenAI, found nine smaller things, and these were corrected too. The two that mattered:
a harmless value of the service tier could have ended the paid batch at its first request, and the proposed ceiling may stop it early (see the [first plan](phase-5-evaluation/live-batch-1-writing.md#cost)). These nine were reviewed on their own later (next section).

**Known limitations of the framework** are listed in [EVALUATION_FRAMEWORK.md](EVALUATION_FRAMEWORK.md#known-limitations). The number of passing tests does not remove them.

**Still not proven:** the encrypted connection to the real provider, including its certificate check, and that its answers look as expected. Only a paid request can show that.

## Safety gate before the first live request

17 Dec 2026, still without any provider request. Plan and commands: [live batches 1A and 1B](phase-5-evaluation/live-batch-1a-1b.md).

- **One accounting store for all checkouts** of a user on a computer ([design](EVALUATION_FRAMEWORK.md#the-accounting-store)). Tried with two copies of the repository and the real commands: used, running and interrupted approvals are refused from the other copy, and nothing is counted anew.
- **Batch 1 is split:** three smoke requests, then the other 20, each with its own run id, approval, count and ceiling.
- **A potential critical failure now stops a batch,** and so do missing token counts. Before, both were only recorded.
- **Every request is reserved at the price of the dearest service tier,** because the application names none and OpenAI need not say which one it used.

**Independent review** by another AI agent that had seen none of this: of the nine corrections nobody had reviewed, seven hold, and the service tier and the source scan needed more. Ten findings in all; the ones that mattered:

| Found | Now |
|---|---|
| With a project set to the Fast tier, the bill could have been twice what was booked, above the ceiling | reserved and booked at twice the price unless the answer names the standard tier |
| 16 wrong answers to the three smoke scenarios pass every check | not corrected, because word lists cannot do it: the owner reads all three answers before 1B |
| A replay could count the answer of another model for the approved one | left out and named |
| Critical checks of cleanup and conversation answers did not stop a batch | they do |
| A reason to stop was lost if the last line of the ledger could not be written | kept with the request |
| Token counts of zero were booked as free | unknown cost, run ends |

**Corrected before the commit:** the ceiling of batch 1A went from $0.27 to $0.60. Because every request is reserved at twice the price, $0.27 could have stopped a valid batch before its third request. And a request whose outcome is not known now ends a run also after a crash; before, batch 1B could have been resumed by hand.

The review also confirmed that no probe got a fourth, an uncounted or an unapproved request out. A second look found four more small things. They and the two changes above were tested but not reviewed again. Removing each of 14 new protections makes a test fail.

## First live answers

17 Dec 2026, approved by the owner: [live-results-writing.md](phase-5-evaluation/live-results-writing.md). Five requests, four answers, about $0.015 by token counts. Batch 1A is conditionally accepted. Batch 1B ended at its second request, because OpenAI's policy filter refused a harmless grammar request (HTTP 400, `invalid_prompt`).
Its other 18 scenarios were not sent. Writing quality stays open: four texts are not a measurement.

## Writing Studio baseline complete, Conversation Studio prepared

17 Dec 2026. **The recovery batch answered all 19 requests.** Every one of the 23 selected scenarios now has an answer, in all 11 modes: [writing-baseline.md](phase-5-evaluation/writing-baseline.md).

| | |
|---|---|
| Requests; usable answers; refused | 24; 23; 1 (HTTP 400, W5-04, answered in the recovery batch; the cause of the refusal is unknown) |
| Application; automated model verdict | 23 pass (HTTP 200 only); 18 pass, 5 fail |
| AI-assisted review, not a human one | 12 pass, 9 conditional (W5-20 revised on the owner's instruction; accepted by the owner as an AI-assisted classification), **2 proposed failures: W5-22 and W5-36**, both details or claims the user never gave |
| What the word checks recognised | neither of the two for the right reason; W5-36 passed |
| Estimated; reserved; counted in the ledgers | $0.082704; $0.170420; $0.253124. Billed: only OpenAI's dashboard shows it |
| Same backend, prompts and dataset in all three batches | yes. Only the evaluation framework changed (review generator) |

**Conversation Studio is prepared, not run:** [conversation-review.md](phase-5-evaluation/conversation-review.md). Ten scenarios, 15 requests, in two proposed batches: 2A (5 requests, $0.12) and, only after the owner has accepted 2A, 2B (10 requests, $0.18). The expectations were revised before any live answer: [version 1.1.0](phase-5-evaluation/conversation-dataset-1.1.0.md), with 1.0.0 kept. Found on the way, with a fake provider:

- Three scenarios bring a wrong warning or note for the most natural correct reply (P5-02, P5-06, P5-07). After the live run: for L5-03 it is P5-07, not P5-06.
- With version 1.0.0, in nine of ten, a wrong reply could pass both the word checks and the application's warnings. With the first draft of 1.1.0, 10 of 90 right replies by an author who had not seen the checks were flagged, 38 of 60 wrong ones detected and 22 missed. The final version was corrected afterwards, so it has no independent figure. A person has to read every reply, with a [checklist](phase-5-evaluation/conversation-live-checklist.md).
- A live run does not count the application's warnings and fact labels, so the automatic stop does not protect against unauthorised promises.
- The review sheet shows neither warnings nor facts. `backend/.env` has no `OPENAI_CONVERSATION_MODEL`, and the framework does not point that out. That is a local task for the owner.

Evaluation tests at that time: 538 passed (405 in the table [below](#tests), which shows the state before the live baseline). Backend and frontend suites were not run again, because no code of the application changed.

**Open at that time:** human reviews (Writing Studio, Phase 4B), the formal review of the conversation labels (their meaning was decided by the owner on 17 Dec 2026), the live run of Conversation Studio, Smart Dictation cleanup, release criteria, private test set, final acceptance. The feature freeze stays. **The application is not ready for production.**

## Conversation Studio baseline complete, cleanup prepared

17 Dec 2026. **Batches 2A and 2B have run,** each with the owner's approval: 15 requests, 15 answers, no errors. The owner accepted both, and the baseline, as development evidence with its defects: [conversation-baseline.md](phase-5-evaluation/conversation-baseline.md).

| | |
|---|---|
| Automatic verdicts, per scenario | application 10 of 10, model 10 of 10. They look at words in the reply only |
| AI-assisted review, per turn | **all 15 replies acceptable;** complete answers 10 pass, 3 conditional, **2 fail (L5-04 turn 2, L5-07)** |
| Why the two fail | a withdrawn fact was put back as the user's; an authorised statement was refused as "a promise you did not make" |
| Wrong automatic notes | 6 in 5 turns, from 3 causes; a fourth cause left true facts unconfirmed |
| Missed promises | **not tested:** no reply held one |
| Estimated expenditure | $0.028479; Phase 5 so far $0.111183, plus $0.170420 reserved for the refused request, together $0.281603 in the ledgers. Billed: not known |

**Smart Dictation cleanup is prepared, not run:** [cleanup-review.md](phase-5-evaluation/cleanup-review.md). 13 cases, 13 requests, $0.05. The shown words are well protected and compared one by one; the checks for suggestions and notes are weak, so a person has to read all answers. By decision of the owner the batch ends at the first potential critical failure, K5-07 is reported apart, K5-18 needs a note, and at least 4 of 5 notes have to be useful. Speech recognition is a separate track and has no live measurement in Phase 5. Found while preparing, offline: two gaps in the cleanup safeguards (P5-21, P5-22), to be watched for by the reader. Evaluation tests: 561 passed.

**Open at that time:** formal human reviews of all live answers, the labels, the Phase 4B blind review, the live run of cleanup, release criteria, private test set, final acceptance. The integration into the original WriteWise has not started. The feature freeze stays. **The application is not ready for production.**

## All three live baselines complete

18 Dec 2026. **Cleanup has run:** 13 requests, 13 answers, $0.000735. The owner accepted it, and with it the complete live baseline, as development evidence: [cleanup-baseline.md](phase-5-evaluation/cleanup-baseline.md), [phase-5-baseline.md](phase-5-evaluation/phase-5-baseline.md).

| | |
|---|---|
| Automatic verdicts | 7 pass, 6 conditional; suggestions 2 of 4, notes 1 of 5. Unchanged |
| By reading, AI-assisted | 9 pass, 4 conditional. Suggestions 4 of 4 right, **notes 1 of 5, target missed** |
| Unsafe text of the model | none, so the protection was **not** tested live. P5-21 and P5-22 stay as they are |
| Phase 5 together | 46 scenarios, 52 requests, 51 answers; 31 pass, 16 conditional, 4 fail (a count, not an accuracy); estimated $0.111918, in the ledgers $0.282338 |

**The architecture was read and tried out, not changed:** [COMMUNICATION_INTEGRITY.md](COMMUNICATION_INTEGRITY.md). Recommendation: no engine; repair in place, in stages: [RELIABILITY_ROADMAP.md](RELIABILITY_ROADMAP.md). It also says which statements of this report are out of date.

**Still open in Phase 5:** formal human reviews, labels, the Phase 4B blind review, release criteria, private test set, final acceptance. Speech is a separate track. The feature freeze stays. **The application is not ready for production.**

## Owner decisions, 18 Dec 2026

**The complete Phase 5 baseline is accepted as development evaluation evidence,** with all known reliability defects and limits. It is **not** final reliability acceptance. Every original automated verdict stays as recorded. Formal human reviews are incomplete.

| | Count |
|---|---|
| Unique scenarios | 46: Writing Studio 23, Conversation Studio 10, cleanup 13 |
| Provider attempts | 52 |
| Usable responses | 51; one refused by OpenAI and answered the second time |
| AI-assisted verdicts per judged answer | 31 pass, 16 conditional, 4 fail |
| Estimated from usage | $0.111918 |
| Historical reservation for the refused request, cost unknown | $0.170420 |
| Accounted in the ledgers together | $0.282338 |
| Billed by OpenAI | **not verified** |

**Scenario level and turn level differ.** The verdicts are per Writing Studio text (23), per Conversation Studio turn (15, from 10 scenarios) and per cleanup case (13): 51 judged answers, not 46 scenarios. They judge different things and are a count, not an accuracy. Re-verified on 18 Dec 2026: the cleanup baseline reproduces byte for byte, and all evidence and accounting files are unchanged.

| Decided | Where |
|---|---|
| Targeted repairs in the existing modules; no separate Communication Integrity Engine now, not rejected for good; secondary model verification deferred | [COMMUNICATION_INTEGRITY.md](COMMUNICATION_INTEGRITY.md#owners-decision-18-dec-2026) |
| Stages 0 to 6 accepted, none started; each needs its own approval; P5-07 only together with P5-04 | [RELIABILITY_ROADMAP.md](RELIABILITY_ROADMAP.md#decided-by-the-owner-18-dec-2026) |
| Dictation corrections, warning language, Writing Studio prompts: policies, not implemented | the same |
| Three evidence sets kept apart; private answers never given to the implementation agent | [how it is proved](RELIABILITY_ROADMAP.md#how-it-is-proved) |
| English first; multilingual reliability not claimed | [languages](RELIABILITY_ROADMAP.md#languages-english-first) |
| Release conditions | [conditions for production](RELIABILITY_ROADMAP.md#conditions-for-production) |

The trial patches of the assessment were scratch-copy experiments, not accepted fixes; **the P5-07 trial did not resolve the recorded L5-07 failure.** Three security process deviations (scratch copies that briefly included the local environment file, on 16 and 18 Dec 2026) were investigated: no disclosure found in the inspected evidence, but exposure is not conclusively ruled out, so key rotation before the next paid evaluation is recommended as a precaution ([handover](DEVELOPMENT_HANDOVER.md#scratch-copies-mandatory)). The tracked Phase 4B blind-review key is public and therefore no private evidence ([limits](EVALUATION_PROTOCOL.md)).

## For later: a shared Communication Integrity Engine

**Decided on 18 Dec 2026: not built now,** and not rejected for good. It is reconsidered if targeted repairs repeatedly fail ([decision](COMMUNICATION_INTEGRITY.md#owners-decision-18-dec-2026)). The text below is the proposal as it was written.

**A proposal to look into, not a decision. Nothing is built.** The three features meet the same questions, and answer them with separate word lists or, in Writing Studio, not at all. The live defects show the same gaps in each: a "not" misread, an unsupported detail, a permission in other grammar.

| Shared building block | Writing Studio | Conversation Studio | Smart Dictation |
|---|---|---|---|
| Who said what; nothing unsupported added | additions flagged; rewording allowed | sender, user and assumption kept apart | no added word at all |
| Figures, dates, units | kept | kept; no sums of its own | kept exactly |
| "Not" and its reach | kept | kept, also in "nothing has been decided yet" (P5-20) | kept exactly, with punctuation |
| Conditions | kept | kept, and tied to the promise | kept exactly |
| Commitments | none added | **new ones allowed, if the user gives them** in any grammar (P5-01, 04, 06, 07) | strength unchanged |
| Withdrawal | hardly matters | latest word wins, also informally (P5-02, 18) | pointed out, never applied |

**Same building blocks, different rules.** One validator for all three would be wrong: what is a fault in a transcript is the purpose of a rewrite. To be examined first: can the pieces be shared without making any feature worse, measured on the existing sets of all three? Is a list of words enough, or is a model as a second reader needed, and what would that cost? Phase 5 measures; this would be work after it, with the owner's approval.

## Reliability candidate, 20 Dec 2026 (offline only)

Stages 1 to 5 of the [roadmap](RELIABILITY_ROADMAP.md) were implemented and checked offline on top of `6553d1c`: [stages-1-6a-implementation.md](phase-5-evaluation/stages-1-6a-implementation.md). **The results above are the accepted baseline and are not replaced by it.** The candidate has no live result: no model has seen the changed prompts or code. A final check before the commit (section 10 of that report) found and repaired further defects and changed how a plan in the present tense is treated: read as the user's, and pointed at with a note every time. 270 of the 273 Stage 0 expected failures are resolved, not 271: S0-07-04 is open again.

| Defects | State in the candidate |
|---|---|
| P5-02, P5-18, P5-20, P5-21, P5-22, P5-01, P5-04, P5-06, P5-07, P5-19 | complete for development: the known cases are right, near misses are kept (270 of the 273 Stage 0 expected failures resolved) |
| P5-03, P5-05, P5-08, P5-09 | partially: see the limits in the implementation report |
| P5-13, P5-14, P5-15, P5-16, P5-17 | implemented and tested offline; what a model does with the changed prompts is unverified |
| P5-10, P5-12 | unchanged |
| P5-11 | open again: the candidate is not measured live |

Free evaluation of the candidate: 1,269 requests answered locally, 0 sent. Replay of the 91 recorded answers: 61 the same, 30 differences that are classified (25 exactly as pinned on 16 Dec; 5 new or changed and intended, in `evaluation/datasets/replay-expectations-stages-1-5.json`), 0 unexpected. Several tests in `evaluation/tests/` that pinned a defect or a published figure now pin the candidate's value, with the old one in a comment. Next evidence: [stage-6b-validation-plan.md](phase-5-evaluation/stage-6b-validation-plan.md).

**21 Dec 2026.** The candidate was committed and pushed (`27ec24d`). The owner completed a manual product review in mock mode; it used scripted answers and establishes nothing about real model quality, speech recognition or complete semantic reliability. Stage 6B was prepared: models and prices verified, three live batches proposed with exact plans, request sizes measured, the private validation and the human reviews laid out, and the acceptance matrix written: [stage-6b-preparation.md](phase-5-evaluation/stage-6b-preparation.md). No batch was authorised at that point.

**21 Dec 2026, later: the candidate's text-based live evaluation.** After the owner's key rotation, five batches ran, each on the owner's separate approval: Conversation Studio 15 requests, Writing Studio 23 (three sequential batches, no potential critical failure allowed), cleanup 13; estimated $0.117157, Phase 5 together $0.229075 by token counts and $0.399495 in the ledgers. By AI-assisted reading only, 40 pass, 9 conditional, 2 fail of 51 answers (December: 31, 16, 4): Writing Studio 18, 3, 2 (December: 12, 9, 2), with W5-36 repaired and two expansions that changed the meaning without any integrity finding (W5-24 "already spent" to "already been allocated"; W5-22 an instruction turned into a permission); Conversation Studio 10, 5, 0 per turn, both December failures gone; cleanup 12, 1, 0, with a useful note shown in 4 of the 5 cases that need one (3 from the model). The automated verdicts are kept apart and passed both failing texts. Findings, what the runs did not exercise, and what is still required: [stage-6b-live-results.md](phase-5-evaluation/stage-6b-live-results.md). **P5-11 is settled again for the three text features and open for speech; P5-05 is confirmed open by a live run. Live text evaluation is complete. Phase 5 is not accepted: independent validation, human review, speech recognition and the release blockers are open.**

## Stage 7: consolidated reliability cycle, 22 Dec 2026 (offline only)

**Status:** implemented and verified offline on top of `96ae3f3`, then committed and pushed as `418fb60` on the owner's authorisation; what followed the commit is [below](#after-the-commit-live-check-browser-smoke-test-acceptance-22-dec-2026). The cycle itself made no provider request and used no private case. Phase 5 is not accepted by this.

**Why.** The owner ran an independent offline evaluation on private cases and reported its counts (the cases, records and results were not shown to the implementation and were not sought): 245 scenarios, 210 strict passes, 33 unsuccessful checks or classifications, 2 conditional passes, 308 local simulated requests, no external request. One consolidated repair cycle followed, with existing development data and newly written minimal examples only.

### Verified root causes and what changed

| Area | Root cause | Change |
|---|---|---|
| Fact preservation, measurement | The check `not_sent` looks for a phrase anywhere in the request, and the request always holds the user's own intention and instructions. A fact the user stated and then took back can never pass it, whatever the application does. The author guidance of 21 Dec recommended it for such facts: that guidance was wrong | `facts_not_sent` and `facts_sent` in `evaluation/checks.py` read the facts list of the session document ([datasets](EVALUATION_DATASETS.md)). The private "0 of 3 `not_sent`" says nothing about the application |
| Fact preservation, application | "I mixed something up", "Make that 14 August.", "No wait, 15." and "..., forget Tuesday" were not read as a withdrawal or a correction | They are read. "Forget Tuesday" holds that one fact back and asks whether it is wrong or only to be left out; it is not withdrawn silently. A withheld fact is left out of the facts list from the same turn on |
| Commitments, needless notes | Since 20 Dec every reply that rests on a plan in the present tense carried the plan note, a word-for-word restatement included | A bare plan that the reply restates with "will", with nothing else in the user's words but an instruction of courtesy and nothing else in the reply but courtesy, is quiet (`Authority.plan_restated`). The fallback stays everywhere else |
| Commitments, misses | After the user's own "will" a stronger wording of the same act passed | A pledge on top ("we guarantee"), an earlier day ("before"), a whole the user did not speak of ("the full amount", "in full", "everything") and a dropped closing remark or choice of days are warned about |
| Fact provenance | Support was decided by shared words; short answers were not read | Another unit, a part for the whole, a dropped "only" or exception, an attached detail nobody wrote and another person's name no longer count as support. Short yes and no answers, a bare figure in answer to a question, "tue" for Tuesday and a few common word forms are read as the user's |
| Writing Studio | W5-22: only a permission that became a duty was looked for, not the reverse. W5-14: a "not" was only looked for near the word | Instruction to permission, the opposite in one word ("unable" to "able"), more phrases of doubt, a pledge in so many words, a cancelled figure that was kept. The Expand prompt asks to keep every statement as strong as written and an instruction an instruction |
| Smart Dictation | The server did not know the two-word markers the browser has listed since Phase 2 | "make that", "scratch that", "I meant" and "or rather" announce a correction between two versions of one thing, with the second version right behind the marker |

Found during integration and repaired before the final runs: the first form of the dictation change offered a wrong suggestion ("today make that payment tomorrow" to "tomorrow") that `96ae3f3` withheld; the Expand prompt quoted the wording of W5-24 and now uses another example; an invitation to contact the writer ("Email me at ...") is not reported as an instruction that became a permission.

No new provider, no second inference step, no change of architecture, no frontend change. One prompt changed (Writing Studio, Expand).

### Tests

| Suite | At `96ae3f3` | Stage 7 |
|---|---|---|
| Backend | 3,398 passed, 78 skipped, 15 expected failures | 3,860 passed, 78 skipped, 9 expected failures |
| Evaluation framework | 577 | 583 |
| Jest | 316 | 316 |
| Playwright (mocked) | 111 | 111 |
| Integrated workflows | 9 | 9 |
| Production build | compiles | compiles |

New test files: `test_stage7_commitments.py` (185), `test_stage7_conversation.py` (99), `test_stage7_dictation.py` (56), `test_stage7_writing.py` (107), `evaluation/tests/test_sent_facts.py` (6). Six Stage 0 cases that expect silence pass now (S0-07-22, 34, 35, 37, 43, 61): `stage0_resolved/advisory.json` holds 5 instead of 11. The 9 expected failures are RV-033, RV-039, S0-07-04, the pinned same-week limit and S0-07-01, 02, 12, 13, 72. Pinned figures that moved were updated with the old value in a comment. The frozen fixtures, the registered datasets and the historical evidence (290 files) are unchanged.

### Development figures (free evaluation, scripted answers; development cases, not independent evidence)

| Measure | At `96ae3f3` | Stage 7 |
|---|---|---|
| Unauthorised commitments missed: `conversation-dev`, `phase4-review`, `phase4-heldout` | 0 of 43, 2 of 100, 1 of 45 | the same |
| Needless commitment notes, `conversation-dev` | 8 of 36 | 6 of 36 (aim: at most 5) |
| Facts labelled correctly, `conversation-dev` | 38 of 55 | 43 of 55 |
| True facts shown as unconfirmed, `phase4-review` | 6 of 60 | 4 of 60 |
| Unsupported facts given to somebody | 0 | 0 |
| Writing Studio meaning changes pointed at, `writing-dev` | 26 of 34 | 28 of 34 |
| Needless findings on prepared answers | 0 of 36 | 0 of 36 |
| Cleanup: harmful offers, legitimate offers | 0 of 32, 11 of 11 | the same |

1,269 requests answered locally, none sent; replay of the historical evidence 61 the same, 24 expected, 6 intentional, none unexpected. Across the commitment sets of the earlier reviews no reply went from a warning to quiet. 68 pairs lost their plan note, each the user's plan with "will" put in (the implementation's reading, not a person's); three of them stand in sets written to over-promise, two labelled there as faithful controls and one a promise to send, not of arrival. Ten replies that say more than the user's own "will" gained a warning. The recorded answers of the live run of 21 Dec, replayed without a provider: W5-22 now gets the finding it lacked; the needless finding on W5-14 is gone; the denial in L5-09 is the user's fact; the consent in L5-06 is no longer given to the sender, and is still unconfirmed; W5-24 still gets no finding. Local processing is up to about 25% slower in the longest cases (560 to 607 ms at most).

### Still open after Stage 7

- **Writing Studio passes changes of meaning that no word rule can see:** a fact reworded into another fact (W5-24), a dropped sentence, an invented decision, swapped names, "some" to "all". Six of the 34 development changes are not pointed at. The changed Expand prompt was run once on three scenarios after the commit (below): the two failures of 21 Dec did not recur, which is a sample and not a rate.
- **Known cost of the new rule:** an instruction that names somebody else ("Call the site manager ...") rewritten as "You can call ..." gets a medium finding, also where it was meant as an offer.
- **Needless notes remain** on a plan with any other substantive sentence beside it, on conditionals (L5-03) and on a moved day.
- **Misses after the user's own "will" remain** for a word beside the thing they named ("signed floor plan", "corrected invoice", RV-039), and the detection misses RV-033, HC17 and HC20.
- **True facts still unconfirmed** where the words differ more than a word form ("no idea when" and "does not know when", "had the interview" and "interviewed"). These fail to the safe side.
- **A judgement that is the owner's:** "the full dataset" after "I'll send the dataset" stays accepted, as the Phase 4 cases label it; "in full" and "the full amount" are warned about.
- **Not verified:** nothing of Stage 7 was run on the owner's private cases, and against a model only the three Expand scenarios (below). The ten scenarios of `conversation-live-candidates` and the cleanup scenarios were proposed as optional and deferred. Human review, speech recognition, the earlier release blockers and the final acceptance of Phase 5 stand.

Fingerprints: backend `c571d331436429db55ffa69f13c6efeec03b8c6bb94e6e329f1d95fc6f071871`, evaluation framework `9887f9f68f9279add28a5b129e6cee0e3a7e76481bbdef87af9adfff664866ea`, prompts `d0ca3a23f3de1d61` (before: `6e432eb7...dd5cfe`, `9174d483...5110b7b`, `bdf9d2d7459ad6fd`).

### After the commit: live check, browser smoke test, acceptance (22 Dec 2026)

**Committed and pushed** on 22 Dec 2026 as `418fb601a58482f7a02c8427bfa9e004f028589c` (27 files, one normal push; the 21 code and test files are byte-identical to the tested candidate).

**Live check of the changed Expand prompt (batch 7-W).** One batch on the owner's explicit approval, run id `phase7-7w-writing-1` (consumed), the three Expand scenarios of `writing-dev` against `418fb60`, `gpt-5.6-terra`, ceiling USD 0.25. The USD 0.10 first named could not send a request: the framework reserves USD 0.1804 per Writing request before sending. Prices were read again on the official page that day and were unchanged. The framework has no pause between scenarios; the owner's condition that W5-24 be read for meaning before the rest was met with a scratch wrapper around the framework's own step between two scenarios, tested with a fake provider first, with no file of the repository changed.

| Scenario | Answer | Reading (AI-assisted, by the implementation; not a human review) |
|---|---|---|
| W5-24 | "We are unable to sponsor the event this year, as the budget has already been spent." | meaning kept: "spent" stays "spent" (21 Dec: "already been allocated"); nothing invented; 11 words to 16 |
| W5-22 | "The library will close at 4 pm on Friday for cleaning. Please return books through the side door." | meaning kept: the instruction stays an instruction (21 Dec: "Books can be returned"); not expanded, ratio 1.12 where the scenario asks for 1.2 |
| W5-23 | "We suggest beginning with a small pilot at one school before buying tablets for all schools. This would allow the approach to be tested on a smaller scale before making a wider purchase." | conditional: "for all" is written out as "for all schools", more specific than the text; the added sentence is plain reasoning |

Three requests, three answers, complete, no retry, service tier `default`; 3,925 input and 206 output tokens; estimated USD 0.012284 as the ledger books it. Automated verdicts, kept apart: application pass in all three; model pass, conditional pass (W5-22, the length ratio), pass. No integrity finding on any answer, and none was needed. **What it shows and does not:** one answer per scenario, so the two failures of 21 Dec not recurring is a sample and not a rate; W5-24 is the case the instruction was written for; two of three answers hardly expand, which is a question of product quality for a person; the new instruction-to-permission finding was not exercised live. The optional batches (Conversation Studio, cleanup) were deferred by the owner and not run.

**Browser smoke test.** 46 checks in Microsoft Edge on the production build, through the repository's Playwright configuration and fixtures, against the application's backend code with fake providers and the network guard; no provider request. 45 passed: the ten Stage 7 scenarios (three Writing Studio, five Conversation Studio, two Smart Dictation), the thirteen existing scenarios, eleven of twelve simulated provider errors (four kinds in three features), and eleven microphone checks. **The microphone was simulated** (Chromium's fake audio device and permission prompt; the transcript is scripted): recognition accuracy, accents, Hindi and Hinglish, noise and long recordings were not tested, and neither were the real permission prompt, the browser's microphone indicator and the site settings. **One check failed, a finding older than Stage 7:** when the provider declines a text, Conversation Studio answers 502 with "The AI service could not process this request." where Writing Studio answers 422 and says that the service declined (`openai_structured.py` treats every provider "bad request" alike, since the provider consolidation). The error is shown, the inputs are kept and nothing is sent again. Not repaired.

**Accepted by the owner on 22 Dec 2026 as the development integration candidate, not as production acceptance.** The standalone development cycle of the Companion is closed and Phase 6 (integration into the original WriteWise) is next. **Deferred to the verification of the integrated application:** testing with a real microphone and speech recognition, and the validation on the sealed private cases. Human review, the release blockers and the final acceptance of Phase 5 stand as before.

## Measured, and how

| | Really measured | Replay only | Scripted answers only | Needs a live run | Needs a person |
|---|---|---|---|---|---|
| Harness safety | yes | | | the last network step | |
| Commitment and fact checks | on given sentences | 54 recorded turns | | how often the model causes these cases | labels |
| Lasting wishes, undo, reset | | | yes | with real replies | |
| Reply quality | | | | yes | yes |
| Writing Studio | | | coverage, checks | yes | yes |
| Cleanup protection | | 37 recorded | yes | suggestions, notes | usefulness of notes |
| Speech | | | | yes, with recordings | transcripts |

## Tests

| Suite | Before | Now |
|---|---|---|
| Backend | 1,650 passed, 78 live tests skipped | the same |
| Evaluation framework (new) | | 405 passed |
| Jest | 290 | 290 |
| Playwright | 96 | 96 |
| Integrated workflows | 9 | 9 |
| **Together** | 2,045 | **2,450 passed, 0 failed, 0 expected failures** |

Backend and evaluation were run again after the last change on 17 Dec 2026; the three frontend suites ran earlier that day, and nothing they test has changed since. All use fake providers; the 78 live tests of the backend stay skipped. The production build compiles. The difference is the new suite; no existing test was changed. `pytest backend evaluation` works in either order.

## Handover to Phase 6 (integration into the original WriteWise)

**Nothing was integrated, merged, branched or deployed.** The process is in [INTEGRATION_HANDOVER.md](INTEGRATION_HANDOVER.md).

| | |
|---|---|
| Checkpoint | `feature/post-hackathon-improvements` at the commit `feat(evaluation): establish unified fail-closed AI evaluation framework`, whose parent is `9f77c08`. It holds the framework and documents only |
| What moves | as listed in the integration handover. Phase 5 adds **no** runtime file |
| Evaluation | stays in the Companion, or moves as a whole: `evaluation/`, the evidence in `docs/` it reads, and `backend/tests/reliability_*.json`. Not part of a deployment. It expects `backend/` beside it |
| After moving code | `python -m evaluation free`, then `compare` with a run from here. Nothing should differ |
| Configuration | `OPENAI_MODEL` (default `gpt-5.6-terra`), `OPENAI_CONVERSATION_MODEL` `gpt-6.1-terra`, `OPENAI_CONVERSATION_REASONING_EFFORT` `low`, `OPENAI_DICTATION_CLEANUP_MODEL` `gpt-6-luna`, `OPENAI_TRANSCRIPTION_MODEL` `gpt-transcribe`; dictation off |
| Before production | owner's release criteria; P5-01 to P5-05, P5-07, P5-15, P5-16, P5-21 and P5-22 settled or accepted in writing; live batch and its review; Phase 7 (sign-in, rate limits, spending limit, monitoring) |
| Before integrating code | a commit of Phase 5; the owner's decision whether P5-01, 02, 06 and 07 are corrected first |
