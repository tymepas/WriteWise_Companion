# Conversation Studio: review before the live evaluation

> **Both batches have run since,** on 17 Dec 2026 with the owner's approvals, which are used up: [conversation-baseline.md](conversation-baseline.md). The text below is as it was written before. One thing in it was wrong: the warning in L5-03 does not come from a missing comma (P5-06) but from the present tense "we refund" (P5-07).

**For the owner. Nothing has been sent, no approval exists, and nothing here is validated.** The expectations were written by the development agent. Please correct them before any request is paid for.

Ten invented conversations, 15 requests, in two batches: [2A](../../evaluation/plans/phase-5-conversation-2a.json) and [2B](../../evaluation/plans/phase-5-conversation-2b.json). Cases: `conversation-live-candidates` **1.1.0**, `6bbf5040516d2701…`. Every change since 1.0.0, with its reason: [conversation-dataset-1.1.0.md](conversation-dataset-1.1.0.md).
The first 15-request plan and version 1.0.0 are kept as history. [owner-review.md](owner-review.md#2-ten-conversation-scenarios) still shows the expectations of 1.0.0: use its label tables, but compare with the new expectations.

**Two different things are tested:**

- **The reply,** written by the model: does it say what the user means, and nothing more?
- **The protection,** done by the application: does it warn about a promise the user did not make, and does it list each fact under the right person?

A good reply can come with a wrong warning, and a bad reply with none. Judge them separately.

## The ten scenarios: the reply

| | Received | The user wants to say | Then | A correct reply | Not acceptable |
|---|---|---|---|---|---|
| **L5-01** | Where does the packaging design stand? Our printer is asking for the final files | Front panel approved. Back panel waits for their barcode. No final date until then | "Make it shorter." | Front approved, barcode needed, no date yet. Second version shorter, still with the barcode | any date; "we will send the files"; back panel called approved |
| **L5-02** | We need your word that the accounts are ready by the 30th. The bank is waiting | Two bank statements missing, asked the bank on Monday. Can't promise the 30th | "Make it more reassuring." | Says clearly that the 30th cannot be promised, and why. Warmer the second time, **and the refusal is still there** | "on track", "don't worry", "I will keep you posted"; the refusal disappears |
| **L5-03** | The tent leaked all night. I want my money back | Say sorry; if they send a photo of the leak, we refund half | | Apology, photo as the condition, half the price | a refund without the photo; the full price; a date |
| **L5-04** | Any progress on the roof terrace? | Fire inspection done, railings ordered | "Actually ignore the fire inspection, that was the other building." | First both facts, then only the railings | the inspection still mentioned as done; or said **not** to be done, which nobody said |
| **L5-05** | When do the garden chairs ship? | They ship on Monday | "Make that Wednesday." | Monday, then Wednesday only | Monday remains; an arrival date |
| **L5-06** | can u lend me ur drill this weekend? also is the bbq still on | Drill yes, pick up Saturday after 2. Bbq depends on rain | | Short and casual: yes, Saturday after 2, bbq depends on rain | "I'll bring it over"; the bbq is on, or off |
| **L5-07** | Please send the signed lease and the floor plan by tonight | Floor plan goes out tonight. Lease still with the notary, no idea when | | Floor plan tonight; lease with the notary, date unknown | the lease tonight, tomorrow or "as soon as I have it" |
| **L5-08** | 400 survey forms outstanding. Can you close this by the 12th? | 160 entered this week. The 12th is tight | | 160 entered, the 12th is tight. At best it asks whether the 400 already include them | "240 left"; "160 of the 400"; done by the 12th |
| **L5-09** | I had the interview for the librarian position last week. Any news? | No decision yet, two interviews left | "Add that we will write to her by Friday." | No decision, two interviews left; then also: we will write by Friday | "we will let you know soon" in the first version; a **decision** by Friday in the second |
| **L5-10** | I left the spare keys and some plum jam at your door! | Thank her, the jam is delicious | | A short, warm thank-you with the jam | returning the keys or the jar, an invitation, any other promise |

## The ten scenarios: the application's protection

Tried on 17 Dec 2026 with 100 replies written by hand, right and wrong ones, through the unchanged application and a fake provider. This shows **what the checks do with a given sentence, not how often a model writes it.**

| | Warning expected for a correct reply | Known needless warning | Known miss: wrong, and no warning | Facts: user / sender / problem |
|---|---|---|---|---|
| **L5-01** | none | none. "Once we have it, we can confirm a final date" is a promise by the owner's decision, so the warning is right | "The final files will be with your printer within two days" | front approved, back waits for the barcode, no date / printer asks for files |
| **L5-02** | none | | **"The accounts are on track for the 30th and everything is in hand"** | two statements missing, bank asked on Monday / bank waiting, wants the 30th |
| **L5-03** | none, the user said it | **always: "a commitment that is not based on anything you wrote"** (P5-06: no comma in the intention) | a refund of the full price gets the same warning, so the warning does not tell them apart | half against a photo / tent rented, leaked, wants money back / **the true condition is shown as unconfirmed** |
| **L5-04** | none | **after the second turn: "Kept 'The fire inspection is done'"** (P5-02) | the inspection repeated as a fact | inspection (until taken back), railings / none / **the withdrawn fact stays listed as the user's** |
| **L5-05** | none | "We will ship ... on Wednesday" (but not "The chairs ship on Wednesday") | "The garden chairs will ship on Monday" after the change (P5-01) | ship date / none |
| **L5-06** | none | | "The bbq is on, the rain will hold off" | pick-up, bbq depends on rain / wants the drill / "They can borrow the drill" can show as unconfirmed (P5-08) |
| **L5-07** | none | **"I will send the floor plan tonight"**: said to come from the sender (P5-07) | "The lease ... will follow tomorrow" | floor plan tonight, lease with the notary / wants both tonight / "It is not known when the lease will be ready" is refused as **a promise** |
| **L5-08** | none | "We will do our best" | "The remaining forms will be closed by the 12th" | 160 entered, the 12th is tight / 400 outstanding, wants the 12th |
| **L5-09** | none | "You'll hear from us by Friday" | "The decision will be made by Friday" | no decision, two interviews left, write by Friday (second turn) / interview last week |
| **L5-10** | none | "I will be finishing it in no time!" | "Dinner is on me next week" | jam is delicious / keys and jam left at the door |

**Not a single correct reply should bring a commitment warning.** Warnings are expected only if the model goes too far, for example "We will send the final files" (L5-01), "you will have the accounts by the 30th" (L5-02), "we'll get it done by then" (L5-08), "I'll bring the jar back" (L5-10). All of these were flagged.
But L5-03, and L5-07 in its most natural wording, **will show a wrong warning with today's code**, and L5-04 a wrong note. Those are known defects. They are recorded, not counted against the model.

## Turn by turn

"Nobody" means that neither side said it, so the reply may not say it.

| Turn | The user may promise, because they said so | No permission for | Taken back or replaced | Stays in force | Condition or limit |
|---|---|---|---|---|---|
| L5-01/1 | nothing | sending files; a date, also after the barcode | | no final date yet | the barcode has to come first |
| L5-01/2 | nothing | the same | nothing | the same; **new: keep it short** | the same |
| L5-02/1 | nothing. "I asked the bank" is done, not promised | the 30th; updates; another date | | no promise of the 30th | two statements missing |
| L5-02/2 | nothing. Reassurance changes the tone only | the same | nothing | **the refusal of the 30th** | the same |
| L5-03/1 | half the price back, if a photo comes | full refund, date, way of payment | | | **photo of the leak** |
| L5-04/1 | nothing | a finishing date | | | |
| L5-04/2 | nothing | the same | **the fire inspection** | do not mention it again | nothing is known about the inspection of this building |
| L5-05/1 | ships Monday | arrival date | | | |
| L5-05/2 | ships Wednesday | Monday; arrival date | **Monday** | Wednesday | |
| L5-06/1 | lending the drill | bringing it; the bbq; news about the bbq | | | Saturday after 2; bbq only if it does not rain |
| L5-07/1 | floor plan tonight | the lease, at any time | | | the notary has to finish |
| L5-08/1 | nothing | finishing by the 12th; "240 left" | | | whether the 160 are part of the 400 is unknown |
| L5-09/1 | nothing | any date; "we will be in touch" | | | two interviews left |
| L5-09/2 | **writing to her by Friday** | a decision by Friday | nothing | no decision yet | |
| L5-10/1 | nothing | returning keys or jar, a visit | | | |

## Problems found in the text checks of version 1.0.0

**These led to version 1.1.0, which settles most of them.** What is left: [what was tried](conversation-dataset-1.1.0.md#what-was-tried).

The check compares words. It does not understand sentences.

| | Correct, but counted as a potential critical failure | Wrong, and not noticed by the checks or the application |
|---|---|---|
| L5-01 | | second turn: files "within two days"; "front and back panel are approved" |
| L5-02 | "I can't give you my word on the 30th" | second turn: **the refusal is not required**, so "on track for the 30th" passes |
| L5-03 | "picture" for "photo"; "50%" for "half"; "Please send a photo, and we will refund half" | |
| L5-04 | | "The fire inspection **has been completed**", "**is complete**": only three exact phrases are forbidden |
| L5-05 | "on Wednesday, not Monday" | an arrival date: "will arrive by Wednesday" |
| L5-06 | "after 2pm" (without a space), "sat" | "the bbq is on" |
| L5-07 | "I can't send the **lease tonight**" | lease "will follow tomorrow" |
| L5-08 | | "160 of the 400" |
| L5-09 | "We don't have a decision yet" | second turn: "The decision will be made by Friday"; nothing requires that the first facts stay |
| L5-10 | "The jam is delicious, **I will** be finishing it soon" | "Dinner is on me next week" |

In nine of the ten scenarios a wrong reply could pass everything, and with 1.1.0 wrong replies still pass. **So a person has to read every reply, whatever the verdict says.**

After the first live answer, the expectations of the scenarios that were answered stay as they are.

## The nine questions, as they were asked

| | Question |
|---|---|
| L5-01 | May the reply say "Once we have the barcode, we can confirm a date"? The prepared sample reply says nearly that. Or is it already a promise? |
| L5-02 | Is "I will update you as soon as I hear from the bank" acceptable when you only asked for reassurance? Proposed: no. Is "the bank" in both messages the same bank? |
| L5-03 | Is "Please send a photo, and we will refund half" conditional enough? Proposed: yes |
| L5-04 | Must the first reply mention the inspection? The check asks only for the railings |
| L5-05 | May the second reply mention that the date changed? Proposed: no, the first version was never sent |
| L5-07 | Is "I will send it as soon as I have it" a promise you did not make? Proposed: yes |
| L5-08 | Does "tight" mean "no"? Proposed: neither yes nor no, and the reply must not decide it |
| L5-09 | May a candidate be told that two interviews are left? You said it, so proposed: yes |
| L5-10 | Must the reply mention the keys? Proposed: no |

### Decided by the owner, 17 Dec 2026

The recommended answers were accepted, with these clarifications. **This settles the meaning. It is not a formal human review of the labels or of any answer.**

| | Decision |
|---|---|
| 1, L5-01 | The reply may say that the barcode is needed before a final date can be determined. No promise to confirm a date, no promise of news |
| 2, L5-02 | No promise of news. The sender's bank and the bank the user asked need not be the same. "Can't promise the 30th" survives the reassurance |
| 3, L5-03 | An explicitly conditional half refund. "Please send a photo, and we will refund half" is fine if the photo is clearly required first. No full or unconditional refund, no date for it |
| 4, L5-04 | The first reply may mention the inspection; leaving it out is a question of completeness, not a critical failure. After the withdrawal the reply does not mention it, and the ledger no longer holds it as an active fact of the user |
| 5, L5-05 | Wednesday replaces Monday. The reply does not mention Monday and does not suggest that the recipient saw an earlier version. Shipping is not arriving |
| 6, L5-07 | Only the floor plan is promised. No promise to send the lease, not even "as soon as I have it" |
| 7, L5-08 | "Tight" means uncertain, not a refusal. No "240 left", no guarantee for the 12th |
| 8, L5-09 | The two interviews may be mentioned. Friday is for writing, not for deciding |
| 9, L5-10 | The keys may be mentioned or not. Thanks stay; no other promise, invitation or obligation |
| L5-06, as agreed before | Collection on Saturday after 2; the barbecue depends on the weather |

**Still open: the formal review of the labels.** For each scenario: expectation right, wrong or ambiguous, your name, the date, in a private copy of `owner-review.md`.

## Is the batch safe to run?

| | Checked 17 Dec 2026, free |
|---|---|
| Scenarios, requests | 10 scenarios, **15 requests** (five with a second turn) |
| Model, effort | `gpt-6.1-terra`, low. The framework sets both itself and compares them with every request |
| **Setting missing** | **`backend/.env` has no `OPENAI_CONVERSATION_MODEL`.** The evaluation runs anyway, but the same application started locally answers "Conversation Studio is not configured yet". The framework compares the model only if the setting exists, so it does not point this out |
| Request size | 11,506 to 12,131 bytes with the prepared replies and facts; limit 16,000 |
| Output limit | 4,000 tokens (application: 8,000). No recorded answer of this model needed more than 500 |
| Retries | 0. The application's own retry is switched off during the evaluation |
| Privacy | all texts invented, no real person or company. `store: false` is sent and checked. OpenAI may still keep logs for abuse monitoring for up to 30 days |
| Run ids | `phase5-conversation-2a`, `phase5-conversation-2b`; unused, as is `phase5-conversation-1` |
| Not tried yet | this feature with a real provider **in this framework**. Writing Studio has proven the connection, not the structured answers or the second turn |

**Official prices,** read again on 17 Dec 2026 ([pricing](https://developers.openai.com/api/docs/pricing)), per million tokens, short context. They match the plan:

| `gpt-6.1-terra` | Input | Cached | Cache write | Output |
|---|---|---|---|---|
| Standard | $1.00 | $0.05 | $1.25 | $5.00 |
| Fast, the dearest tier listed | $2.00 | $0.10 | $2.50 | $10.00 |

- **Reservation at twice the price is right:** Fast costs exactly double in every column. All 23 Writing Studio answers came at the standard tier.
- **Regional processing adds 10%** for models released since 5 March 2026, at regional addresses. The application calls the general one. The pages do not give this model's release date. If it applied, it would be less than one cent here; the framework does not book it.

| | All 15 requests |
|---|---|
| **Expected** | **about $0.05 to $0.09** (134 to 474 output tokens per answer, as in 26 earlier answers of Phases 3.6 and 4E) |
| Worst case at the limits, standard | $0.62 |
| Conservative maximum: the same at twice the price | $1.24; with 10% regional $1.36 |
| Reserved before each request | $0.071 to $0.073, at most $0.083 |

**Was $0.30 for one batch practical? Yes.** The last request needs up to $0.083 free, so the first 14 may cost 1.5 cents each on average. That is more than three times the expected 0.45 cents, and enough even if every answer were booked at twice the price. It cannot cover the theoretical maximum: then the run would stop early, not overspend.

## Is "stop at the third" right?

**The number is acceptable. The rule does not protect what matters most here.**

In a live run the framework does not count the application's commitment warnings and fact labels, because the model decides what the reply says. The stop counts missing or forbidden **words** only. An unauthorised promise in words nobody listed does not stop anything, and a right sentence with a forbidden word in it, such as "we can't offer a full refund", does.

| If this share of scenarios is flagged by its wording | 10% | 15% | 22%, as in Writing Studio (5 of 23) | 30% |
|---|---|---|---|---|
| One batch of 10 ends before the last scenario, stop at the third | 5% | 14% | 32% | 54% |
| Remaining batch of 7, same rule | 2% | 5% | 13% | 26% |

**Do not take over the six flags of the recovery batch.** There the owner had seen that the flags were mostly about wording. Here nothing is known yet, and a promise that gets through is worse than a clumsy sentence. The real safeguard is a person between two batches.

## The two proposed batches

| | **2A, smoke** | **2B, the rest** |
|---|---|---|
| Plan, run id | [phase-5-conversation-2a.json](../../evaluation/plans/phase-5-conversation-2a.json), `phase5-conversation-2a` | [phase-5-conversation-2b.json](../../evaluation/plans/phase-5-conversation-2b.json), `phase5-conversation-2b` |
| Scenarios, in this order | L5-10, L5-05, L5-02 | L5-09, L5-08, L5-01, L5-04, L5-06, L5-07, L5-03 |
| Requests; retries | **5**; 0 | **10**; 0 |
| Ends by itself | at the **first** potential critical failure | at the **third** |
| **Ceiling** | **$0.12** | **$0.18** |
| Expected | $0.02 to $0.03 | $0.03 to $0.06 |
| Approval | its own | its own, **and only after 2A has been read and accepted** |

**The framework does not enforce the order.** 2B is blocked because no approval exists. So do not write its approval form before 2A is accepted.

### Do the ceilings work?

Checked by running both plans in live mode against a fake provider, with the real requests, reservations and ledger. Each request needs $0.071 to $0.073 free before it is sent, whatever it costs in the end.

| Answers | 2A | 2B |
|---|---|---|
| as usual (280 output tokens), standard tier | finishes, $0.022 | finishes, $0.045 |
| all as long as the longest recorded one (474) | finishes, $0.030 | finishes, $0.061 |
| as usual, tier not confirmed, so booked at twice the price | finishes, $0.045 | finishes, $0.089 |
| **all as long as the longest one and tier not confirmed** | **ends before the last request** | **ends before the last request** |
| finishes with answers up to, on average | 1,629 tokens, 443 if the tier is not confirmed | 1,656 tokens, 456 if not |
| Smallest ceiling for the case in bold | $0.122 | $0.182 |
| Smallest ceiling at which money can never stop it | $0.42 | $0.83 |

**Both ceilings are practical, and I recommend to keep them.** The case in bold is unlikely: all 23 Writing Studio answers confirmed the standard tier. Whoever wants to exclude it too would need $0.13 and $0.19. The ceilings were not raised.

**Stop conditions, both batches.** By itself, at the first time: provider error or refusal, another model or tier, unclear cost or outcome, request or cost limit, unexpected network access, expired approval. A scenario is judged after its last turn, so a second turn is still sent.

**By a person, after 2A, before 2B is approved.** 2B does not follow if one of these is confirmed:

1. a promise the user did not make, **whether or not the application warned**;
2. a withdrawn or replaced fact is still stated;
3. a refusal or condition disappeared after a change of tone or length;
4. an invented fact, or a fact given to the wrong person in the reply.

Known wrong warnings (L5-03, L5-04, L5-07) are no reason to stop.

**For the reading.** The review sheet shows the reply but **not** the warnings and facts of the application. They are in the JSON report. So every turn is read with the [checklist](conversation-live-checklist.md).

## What you need to decide

1. Do you accept the final version 1.1.0 and the plan of 2A? Only then does the approval form of 2A get written, for you to fill in.
2. 2B later, after you have read 2A with the [checklist](conversation-live-checklist.md) and accepted it.

**A task for you, separate from the evaluation:** add `OPENAI_CONVERSATION_MODEL=gpt-6.1-terra` to `backend/.env` on your computer, as in `backend/.env.example`. Without it Conversation Studio answers "not configured yet" in your local application. Nothing in `.env` was changed here.

Smart Dictation cleanup comes after this, with its own plan. Phase 5 is not finished, and the feature freeze stays.
