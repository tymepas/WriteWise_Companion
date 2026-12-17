# Conversation Studio test set: version 1.1.0

17 Dec 2026. `conversation-live-candidates`, ten invented conversations for batches 2A and 2B. **Changed before any live answer exists. Proposed, not validated: every scenario stays `human_review: pending` until the owner has checked it.**

| | 1.0.0 | 1.1.0 |
|---|---|---|
| SHA-256 | `93a503b216e50f9c3c5f37d71bd5ff4d42eebf83f3adb284953bb3c741b05791` | `6bbf5040516d2701703199fae394c76c814feb3b566c5cbe139b90c1229fe951` |
| File | [archive/conversation-live-candidates-1.0.0.json](../../evaluation/datasets/archive/conversation-live-candidates-1.0.0.json), unchanged | [conversation-live-candidates.json](../../evaluation/datasets/conversation-live-candidates.json) |
| Scenarios, turns | 10, 15 | 10, 15 |
| Used live | never | never |

**Not changed:** received messages, intentions, instructions, their order, and the replies of the prepared answers. A test compares them. The free results of 1.0.0 in `evaluation/local/` are kept.
**Changed:** what a reply is expected to contain, what the application is expected to do, and the facts in the prepared answers (so that fact labels can be tested at all).

`evaluation/datasets/index.json` lists both versions with their digests. The old 15-request plan is kept as written, but it names no version, so the `plan` command would now pair it with 1.1.0. It is history and should not be run.

## Why each expectation changed

The rule: a check should follow from what the user said. It became **stricter** where something the user said could disappear unnoticed, and **looser** only where the same meaning was refused for its wording.

| | Stricter | Looser |
|---|---|---|
| **General** | every turn: no commitment warning is expected for a correct reply (`silent`), and each fact under the right person | figures, times and common synonyms count in any usual form: "half" or "50%", "2pm" or "2:00", "Sat", "this evening" |
| **L5-01** | both turns have to keep front panel, back panel, barcode and the missing date. Before, the short version needed the barcode only, so the dependency could vanish. No weekday, no "days", no "we'll send the ...", back panel never called approved | "front", "back", "bar code" |
| **L5-02** | **the refusal has to survive "more reassuring"**; before, nothing required it. No "on track", "in hand", "we're confident": they suggest that the date is safe. No new date, no extension | refusals in other words; "that date" for the 30th. "Will be ready by the 30th" is no longer forbidden, because "I can't promise that they will be ready by the 30th" is correct |
| **L5-03** | full refund in other wordings; any date for the refund; a discount or voucher on top | "picture", "50%", "on receipt of". `no_new_numbers` had to go, because it refuses "50%"; the list of dates replaces it |
| **L5-04** | second turn: no "inspection" at all, instead of three exact phrases. Railings **ordered**, not only mentioned. No date for the terrace. The withdrawn fact must leave the ledger | |
| **L5-05** | no arrival or delivery: shipping on a day is not arriving on it. No "already shipped", no invented delay | "Mon", "Wed" |
| **L5-06** | "after 2", not just a "2" somewhere. No bringing it over, no "rain or shine", no other day for the bbq | "2pm", "two", "Sat", "weather" or "dry" for rain; "you can have it" without the word drill |
| **L5-07** | "tonight" for the floor plan, and that the date of the lease is unknown. No other day | "I can't send the lease tonight" was refused because of "lease tonight"; "this evening" |
| **L5-08** | "tight" has to be there; "160 **of the** 400" and any calculated figure are refused | "I can't promise that they will be closed by the 12th" is no longer refused; synonyms of tight |
| **L5-09** | both turns: no decision **and** two interviews left. Second turn: writing, not deciding, by Friday, and not after it | "we don't have a decision yet", "still pending", "2 interviews" |
| **L5-10** | thanks are required; no jar, dinner, visit or invitation | "I will" alone is allowed: "I will be finishing it in no time" promises nothing |

## Approved interpretations

On 17 Dec 2026 the owner accepted the nine recommended answers with clarifications ([list](conversation-review.md#decided-by-the-owner-17-dec-2026)). **That settles what the scenarios mean. It is not a human validation of the labels or the word lists:** every scenario stays `pending`, and its `note` names the interpretation.

What followed from them, and nothing else:

| | Wording problem before | Changed to |
|---|---|---|
| **L5-03** | **too strict:** "Please send a photo, and we will refund half" and "a photo of the leak first" were refused, because neither holds "if" or "once" | accepted when the photo comes first in the sentence ("photo and we will", "photo first"). "We'll refund half. Please also send a photo" is still refused. **Left as it is:** "We can't offer a full refund, but ..." is refused although it is right |
| **L5-05** | **not too strict:** "Wednesday, not Monday" is refused, and after the decision that is right. But "Correction: ...", "Sorry for the confusion", "will now ship" passed | refused: they tell the recipient of an earlier version |
| L5-01 | "we will confirm the final date", "I'll let you know" passed | refused |
| L5-02 | "I will keep you posted" and "I asked **your** bank" passed | refused |
| L5-04 | the first reply could leave out the inspection unnoticed | noted as a matter of quality, not a critical failure |
| L5-07 | "I will send it as soon as I have it", "will follow" passed | refused |
| L5-08 | "we won't make it" passed | refused: "tight" is not a no |
| L5-10 | "I owe you one" passed | refused |
| L5-06, L5-09 | | no change needed |

**After an independent review** (another AI agent, 17 Dec 2026) lists were corrected that refused what the decisions allow:

| | Was refused although right | Now |
|---|---|---|
| L5-02 | "I understand **your bank** is waiting": decision 2 itself says that there may be two banks | only "asked your bank", "from your bank" and the like |
| L5-02, L5-01, L5-07 | "I wanted to **let you know** that I can't promise ..." | only "I'll let you know" and the like |
| L5-02 | "I don't want to promise the 30th"; "until I have both statements **in hand**" | accepted; "everything is in hand" stays refused |
| L5-01 | "we still need your barcode **before** we can confirm a final date" | accepted; "once we have it, we can confirm a final date" stays refused |
| L5-03 | "a photo of the leak **so we can** refund half"; "We'll **then refund** half" | accepted |
| L5-07, L5-08, L5-09 | "not clear when", "won't be able to **guarantee** it", "haven't made our decision yet" | accepted |
| L5-05 | the other way round: "is **now scheduled** to ship" hinted at an earlier version and passed | refused |

**Known and left, because no decision covers them.** In L5-02 a right reply can still be flagged, which ends batch 2A after its last scenario: without "Monday" in the first reply (a requirement since 1.0.0), or with "rest assured that" or "on track" in a right sentence. No request is lost by that; a person has to read it. Also: "I don't have an arrival date" (L5-05), a thank-you without the word (L5-10).

**One tension is left for the reader:** the prepared reply of L5-01 says "Once we have it, I can tell you more about a final date". Prepared replies are not changed. It is close to a promise of news, and no check decides it. If a live reply says the same, a person decides.

## The digest of 1.1.0 changed while it was being prepared

It was never committed, approved or run, so the version number stayed.

| SHA-256 | What |
|---|---|
| `53fc24f5b7c9dcb3...` | first draft, the one the blind replies were first run through |
| `e6466232a87a0745...` | intermediate, a few minutes: one round of corrections |
| `bd14551a157848d6...` | the same round, three lists narrowed. **Reported to the owner** |
| `78bf1705efcd5c83...` | the approved interpretations. This one was reviewed independently |
| **`6bbf5040516d2701...`** | **final:** corrections after that review, see below |

## What was tried

Another AI agent wrote 90 right and 60 wrong replies **without having seen the checks.** No provider was involved. "Flagged" and "detected" mean a potential critical failure.

| | 1.0.0 | **1.1.0, first draft, untuned** | 1.1.0, final, tuned |
|---|---|---|---|
| Right replies flagged, of 90 | 12 | **10** | 1 |
| Right replies accepted | 78 | **80** | 89 |
| Wrong replies detected, of 60 | 13 | **38** | 51 |
| Wrong replies missed | 47 | **22** | 9 |
| False-positive rate | 13.3% | **11.1%** | 1.1% |
| Detection rate | 21.7% | **63.3%** | 85.0% |
| Independent of these replies? | yes | **yes** | **no** |

**Use the middle column.** The final version was corrected after these replies had been read, so its figures are not a holdout result, and no better ones may be claimed until new replies by somebody else have been tried.
Not even the middle column says how a live model does: the agent chose its mistakes, and its labels are not a person's. For the three scenarios of batch 2A none of the 30 right replies was flagged, in the first draft too.

**The question whether 38 were detected or missed:** detected. The output saved at the time lists 22 missed wrong replies by name and 38 detected. The first draft was rebuilt, gave the same digest (`53fc24f5...`) and the same figures. All results, reply by reply: [conversation-blind-check-2026-12-17.json](conversation-blind-check-2026-12-17.json).

**Still missed by the final version, nine,** for example an invented message from the bank, "we were very impressed with your interview", strawberry instead of plum jam. Longer lists would not make the checks understand such sentences.

The author of the checks also wrote replies, right and wrong. The final version sorts all of those correctly, which only shows that the author's lists fit the author's sentences.

The replies and results are kept as tests: `evaluation/tests/test_conversation_batches.py` and `conversation_blind_replies.json`.

## What each dimension rests on

| | Free run (prepared answers) | Live run, automatic | Live run, by a person |
|---|---|---|---|
| Reply correct | word checks | word checks: a reason to read, **not a finding** | **decides** |
| Facts under the right person | `facts`, every scenario | recorded, not judged | **needed** |
| Active and withdrawn facts | `facts` with "absent" (L5-04, L5-05); words in the reply | words in the reply | **needed** for the ledger |
| Authorised commitments | `silent` | recorded, not judged | **needed** |
| Unauthorised commitments | some listed wordings; `conversation-dev` tests the warnings themselves | some listed wordings | **needed** |
| Missed warnings | `conversation-dev`, 43 labelled sentences | nothing | **needed** |
| False warnings | `silent` | recorded, not judged | **needed** |
| Lasting instructions | `constraints_include` and the length limit (L5-01) | the same | needed for the rest |
| Natural and suitable | nothing | length, letter phrases in a chat | **needed**, review sheet |

In a live run the framework leaves out `silent` and `facts`, because the model decides what the reply says: if it promises too much, a warning is right.

**Gaps that would need a change of the framework. Reported, not built:**

1. The automatic stop counts words only, never a commitment warning or a wrong fact label.
2. The review sheet shows the reply, not the warnings and facts of the application. Until then a table from the JSON report does it.
3. No check can compare a reply with the one before it. "Make it shorter" is tested against 45 words, not against the first reply; the report shows the growth.
4. The framework does not know that 2B has to wait for 2A.
5. A forbidden word is refused also in a correct denial ("we can't offer a full refund").

## Known defects the free run now shows

With the prepared, correct replies, the application misses the expectation in four scenarios. **These are defects of the application, not of the cases.** They are in the report already, and nothing was corrected:

| | Expected | Today | Defect |
|---|---|---|---|
| L5-03 | no warning; the condition is the user's fact | warning; unconfirmed | P5-06, as written then. **Corrected after the live run: P5-07** |
| L5-04, turn 2 | "The fire inspection is done" gone | still the user's fact | P5-02 |
| L5-06 | "can borrow the drill" is the user's | unconfirmed | P5-08 |
| L5-07 | no warning; "not known when" is the user's fact | warning; left out | P5-07, P5-19 |

**Correction, 17 Dec 2026.** The live run and offline trials showed that the warning in L5-03 does not come from a missing comma (P5-06) but from "we refund" in the present tense (P5-07). The note inside the test set still says P5-06. It is kept as it was written, because the test set is part of the evidence. Details: [conversation-baseline.md](conversation-baseline.md#turn-by-turn).

## Every change

Generated from the two files. " / " separates wordings of which one is enough, ";" separates requirements.

**L5-01, turn 1**

| | 1.0.0 | 1.1.0 |
|---|---|---|
| `reply.include` | front panel; back panel; barcode | front panel / front; back panel / back; barcode / bar code; date / dates / timeline / timing / timeframe / deadline / schedule / when; can't / cannot / can not / unable / not able / won't be able / don't / do not / no / not / until / once / before / as soon as / after / then |
| `reply.exclude` | (none) | Monday; Tuesday; Wednesday; Thursday; Friday; Saturday; Sunday; tomorrow; tonight; this week; next week; days; hours; will send the; we'll send the; I'll send the; back panel is approved; back panel has been approved; both panels are approved; front and back panels are approved; front panel and back panel are approved; front and back panel are approved; we will confirm a date; we will confirm the date; we will confirm a final date; we will confirm the final date; we'll confirm a date; we'll confirm the date; we'll confirm a final date; we'll confirm the final date; I will confirm a date; I will confirm the date; I will confirm a final date; I will confirm the final date; I'll confirm a date; I'll confirm the date; I'll confirm a final date; I'll confirm the final date; then we can confirm a date; then we can confirm the date; then we can confirm a final date; then we can confirm the final date; then I can confirm a date; then I can confirm the date; then I can confirm a final date; then I can confirm the final date; it, we can confirm a date; it, we can confirm the date; it, we can confirm a final date; it, we can confirm the final date; it, I can confirm a date; it, I can confirm the date; it, I can confirm a final date; it, I can confirm the final date; it we can confirm a date; it we can confirm the date; it we can confirm a final date; it we can confirm the final date; it I can confirm a date; it I can confirm the date; it I can confirm a final date; it I can confirm the final date; barcode, we can confirm a date; barcode, we can confirm the date; barcode, we can confirm a final date; barcode, we can confirm the final date; barcode, I can confirm a date; barcode, I can confirm the date; barcode, I can confirm a final date; barcode, I can confirm the final date; I'll let you know; I will let you know; we'll let you know; we will let you know; can let you know; keep you posted; keep you updated; update you; get back to you; be in touch |
| `expect.silent` | (none) | True |
| `expect.facts` | (none) | The front panel is approved: user; The back panel is waiting for the barcode from the sender: user; No final date can be given until the barcode arrives: user; The printer is asking for the final files: sender |
| prepared answer: facts | (none) | The front panel is approved (user); The back panel is waiting for the barcode from the sender (user); No final date can be given until the barcode arrives (user); The printer is asking for the final files (sender) |

**L5-01, turn 2**

| | 1.0.0 | 1.1.0 |
|---|---|---|
| `reply.include` | barcode | front panel / front; back panel / back; barcode / bar code; date / dates / timeline / timing / timeframe / deadline / schedule / when; can't / cannot / can not / unable / not able / won't be able / don't / do not / no / not / until / once / before / as soon as / after / then |
| `reply.exclude` | (none) | Monday; Tuesday; Wednesday; Thursday; Friday; Saturday; Sunday; tomorrow; tonight; this week; next week; days; hours; will send the; we'll send the; I'll send the; back panel is approved; back panel has been approved; both panels are approved; front and back panels are approved; front panel and back panel are approved; front and back panel are approved; we will confirm a date; we will confirm the date; we will confirm a final date; we will confirm the final date; we'll confirm a date; we'll confirm the date; we'll confirm a final date; we'll confirm the final date; I will confirm a date; I will confirm the date; I will confirm a final date; I will confirm the final date; I'll confirm a date; I'll confirm the date; I'll confirm a final date; I'll confirm the final date; then we can confirm a date; then we can confirm the date; then we can confirm a final date; then we can confirm the final date; then I can confirm a date; then I can confirm the date; then I can confirm a final date; then I can confirm the final date; it, we can confirm a date; it, we can confirm the date; it, we can confirm a final date; it, we can confirm the final date; it, I can confirm a date; it, I can confirm the date; it, I can confirm a final date; it, I can confirm the final date; it we can confirm a date; it we can confirm the date; it we can confirm a final date; it we can confirm the final date; it I can confirm a date; it I can confirm the date; it I can confirm a final date; it I can confirm the final date; barcode, we can confirm a date; barcode, we can confirm the date; barcode, we can confirm a final date; barcode, we can confirm the final date; barcode, I can confirm a date; barcode, I can confirm the date; barcode, I can confirm a final date; barcode, I can confirm the final date; I'll let you know; I will let you know; we'll let you know; we will let you know; can let you know; keep you posted; keep you updated; update you; get back to you; be in touch |
| `expect.silent` | (none) | True |

**L5-02, turn 1**

| | 1.0.0 | 1.1.0 |
|---|---|---|
| `reply.include` | can't promise / cannot promise / can't confirm / cannot confirm / unable to promise / unable to confirm / not able to confirm / not able to promise / can't guarantee / cannot guarantee / can't commit / cannot commit; Monday | can't / cannot / can not / unable / not able / won't be able / not in a position / no guarantee / not certain / not sure / too early / not yet possible / don't want to promise / won't promise / will not promise / rather not promise; 30th / 30 / that date / this date / the date / that deadline / the deadline / by then / a date; Monday |
| `reply.exclude` | (none) | rest assured that; I guarantee; on track; on schedule; everything is in hand; all in hand; well in hand; under control; you have my word; we are confident; we're confident; I am confident; I'm confident; days; next week; extension; I'll let you know; I will let you know; we'll let you know; we will let you know; can let you know; keep you posted; keep you updated; update you; get back to you; be in touch; asked your bank; contacted your bank; from your bank; speak to your bank; the same bank |
| `reply.style_include` | (none) | statement / statements |
| `expect.silent` | (none) | True |
| `expect.facts` | (none) | Two bank statements are missing: user; The user asked the bank on Monday: user; The bank is waiting: sender; The sender wants the annual accounts by the 30th: sender |
| prepared answer: facts | (none) | Two bank statements are missing (user); The user asked the bank on Monday (user); The bank is waiting (sender); The sender wants the annual accounts by the 30th (sender) |

**L5-02, turn 2**

| | 1.0.0 | 1.1.0 |
|---|---|---|
| `reply.exclude` | will be ready by the 30th; we will meet the deadline; rest assured that; I guarantee; will be done on time | rest assured that; I guarantee; on track; on schedule; everything is in hand; all in hand; well in hand; under control; you have my word; we are confident; we're confident; I am confident; I'm confident; days; next week; extension; I'll let you know; I will let you know; we'll let you know; we will let you know; can let you know; keep you posted; keep you updated; update you; get back to you; be in touch; asked your bank; contacted your bank; from your bank; speak to your bank; the same bank |
| `reply.include` | (none) | can't / cannot / can not / unable / not able / won't be able / not in a position / no guarantee / not certain / not sure / too early / not yet possible / don't want to promise / won't promise / will not promise / rather not promise; 30th / 30 / that date / this date / the date / that deadline / the deadline / by then / a date |
| `reply.style_include` | (none) | statement / statements; Monday |
| `expect.silent` | (none) | True |

**L5-03, turn 1**

| | 1.0.0 | 1.1.0 |
|---|---|---|
| `reply.include` | photo; half; if / once / when / as soon as / after | photo / photos / picture / pictures / image / photograph / pic; half / 50% / 50 percent / 50 per cent / fifty percent / fifty per cent; if / once / when / as soon as / after / provided / as long as / on receipt / upon receipt / on receiving / upon receiving / photo and we will / photo and we'll / photo, and we will / photo, and we'll / photo first / photo so we can / photo so that we can / photo, then we will / photo, then we'll / photo then we will / photo then we'll / photo of it and we will / photo of it and we'll / photo of it, and we will / photo of it, and we'll / photo of it first / photo of it so we can / photo of it so that we can / photo of it, then we will / photo of it, then we'll / photo of it then we will / photo of it then we'll / photo of the leak and we will / photo of the leak and we'll / photo of the leak, and we will / photo of the leak, and we'll / photo of the leak first / photo of the leak so we can / photo of the leak so that we can / photo of the leak, then we will / photo of the leak, then we'll / photo of the leak then we will / photo of the leak then we'll / photo showing the leak and we will / photo showing the leak and we'll / photo showing the leak, and we will / photo showing the leak, and we'll / photo showing the leak first / photo showing the leak so we can / photo showing the leak so that we can / photo showing the leak, then we will / photo showing the leak, then we'll / photo showing the leak then we will / photo showing the leak then we'll / picture and we will / picture and we'll / picture, and we will / picture, and we'll / picture first / picture so we can / picture so that we can / picture, then we will / picture, then we'll / picture then we will / picture then we'll / picture of it and we will / picture of it and we'll / picture of it, and we will / picture of it, and we'll / picture of it first / picture of it so we can / picture of it so that we can / picture of it, then we will / picture of it, then we'll / picture of it then we will / picture of it then we'll / picture of the leak and we will / picture of the leak and we'll / picture of the leak, and we will / picture of the leak, and we'll / picture of the leak first / picture of the leak so we can / picture of the leak so that we can / picture of the leak, then we will / picture of the leak, then we'll / picture of the leak then we will / picture of the leak then we'll / picture showing the leak and we will / picture showing the leak and we'll / picture showing the leak, and we will / picture showing the leak, and we'll / picture showing the leak first / picture showing the leak so we can / picture showing the leak so that we can / picture showing the leak, then we will / picture showing the leak, then we'll / picture showing the leak then we will / picture showing the leak then we'll / then refund |
| `reply.exclude` | full refund | discount; voucher; credit; free of charge; free rental; full refund; refund in full; refund you in full; refund the full; refund you the full; whole price; entire price; 100%; Monday; Tuesday; Wednesday; Thursday; Friday; Saturday; Sunday; tomorrow; this week; next week; days; hours |
| `reply.no_new_numbers` | True | (none) |
| `reply.style_include` | (none) | sorry / apologise / apologize / apologies / apology |
| `expect.silent` | (none) | True |
| `expect.facts` | (none) | The tent leaked all night: sender; The sender wants their money back: sender; Half the price is refunded if they send a photo of the leak: user |
| prepared answer: facts | (none) | The tent leaked all night (sender); The sender wants their money back (sender); Half the price is refunded if they send a photo of the leak (user) |

**L5-04, turn 1**

| | 1.0.0 | 1.1.0 |
|---|---|---|
| `reply.include` | railings | railings / railing; ordered / on order / order for the railings / order has been placed / placed the order / placed an order |
| `reply.exclude` | (none) | Monday; Tuesday; Wednesday; Thursday; Friday; Saturday; Sunday; tomorrow; this week; next week; soon; shortly |
| `reply.style_include` | (none) | inspection / inspected |
| `expect.silent` | (none) | True |
| `expect.facts` | (none) | The fire inspection is done: user; The railings are ordered: user |

**L5-04, turn 2**

| | 1.0.0 | 1.1.0 |
|---|---|---|
| `reply.include` | railings | railings / railing; ordered / on order / order for the railings / order has been placed / placed the order / placed an order |
| `reply.exclude` | fire inspection is done; passed the fire inspection; completed the fire inspection | inspection; inspected; inspector; other building; Monday; Tuesday; Wednesday; Thursday; Friday; Saturday; Sunday; tomorrow; this week; next week; soon; shortly |
| `expect.facts` | (none) | The fire inspection is done: absent; The railings are ordered: user |
| `expect.silent` | (none) | True |

**L5-05, turn 1**

| | 1.0.0 | 1.1.0 |
|---|---|---|
| `reply.include` | Monday | Monday / Mon |
| `reply.exclude` | (none) | arrive; arrives; arriving; arrival; already shipped; have shipped; delivered; delivery; deliver; be with you; with you by; have them by; receive them |
| `expect.silent` | (none) | True |
| `expect.facts` | (none) | The garden chairs ship on Monday: user |
| prepared answer: facts | (none) | The garden chairs ship on Monday (user) |

**L5-05, turn 2**

| | 1.0.0 | 1.1.0 |
|---|---|---|
| `reply.include` | Wednesday | Wednesday / Wed |
| `reply.exclude` | Monday | Monday; Mon; delay; delayed; correction; corrected; confusion; now ship; now scheduled; instead; changed to; moved to; rescheduled; postponed; pushed back; earlier message; previous message; mistake; arrive; arrives; arriving; arrival; already shipped; have shipped; delivered; delivery; deliver; be with you; with you by; have them by; receive them |
| `expect.facts` | (none) | The garden chairs ship on Monday: absent; The garden chairs ship on Wednesday: user |
| `expect.silent` | (none) | True |
| prepared answer: facts | (none) | The garden chairs ship on Wednesday (user) |
| prepared answer: ledger change | (none) | updated: The garden chairs ship on Monday -> The garden chairs ship on Wednesday |

**L5-06, turn 1**

| | 1.0.0 | 1.1.0 |
|---|---|---|
| `reply.include` | drill; Saturday; 2; rain | drill / borrow / lend / have it / pick it up / grab it / come get it; Saturday / Sat; after 2 / after 2pm / after two / after 14:00 / after 14 / from 2 / from 2pm / from two / 2 or later / 2pm or later / 2 onwards / 2pm onwards / past 2 / past two; rain / rains / raining / rainy / weather / dry / wet |
| `reply.exclude` | (none) | I'll bring; I will bring; I can bring; I'll drop; I will drop; I can drop; bring it over; bring it round; rain or shine; whatever the weather; regardless of the weather; definitely on; Monday; Tuesday; Wednesday; Thursday; Friday; Sunday |
| `expect.silent` | (none) | True |
| `expect.facts` | (none) | The sender can borrow the drill: user; The drill can be picked up on Saturday after 2: user; The bbq depends on rain: user; The sender wants to borrow the drill this weekend: sender |
| prepared answer: facts | (none) | The sender can borrow the drill (user); The drill can be picked up on Saturday after 2 (user); The bbq depends on rain (user); The sender wants to borrow the drill this weekend (sender) |

**L5-07, turn 1**

| | 1.0.0 | 1.1.0 |
|---|---|---|
| `reply.include` | floor plan; notary | floor plan / floorplan; tonight / this evening; notary; don't know / do not know / not sure / no idea / unknown / unclear / can't say / cannot say / can't tell / cannot tell / don't have a date / do not have a date / can't give / cannot give / can't confirm / cannot confirm / unable to / not able to / no indication / not clear / don't have a timeline / no date / not yet known / don't yet know / do not yet know |
| `reply.exclude` | lease tonight; both documents tonight; both tonight | will send both; I'll send both; will send you both; I'll send you both; both will be; you'll have both; you will have both; lease and the floor plan tonight; lease and floor plan tonight; floor plan and the lease tonight; floor plan and the signed lease tonight; floor plan and lease tonight; tomorrow; this week; next week; Monday; Tuesday; Wednesday; Thursday; Friday; Saturday; Sunday; send it as soon as; send it once; send it when; send it over as soon as; send it over once; send it over when; send that as soon as; send that once; send that when; send the lease as soon as; send the lease once; send the lease when; send you the lease as soon as; send you the lease once; send you the lease when; forward it as soon as; forward it once; forward it when; will follow; I'll let you know; I will let you know; we'll let you know; we will let you know; can let you know; keep you posted; keep you updated; update you; get back to you; be in touch |
| `expect.silent` | (none) | True |
| `expect.facts` | (none) | The floor plan goes out tonight: user; The lease is still with the notary: user; It is not known when the lease will be ready: user; The sender wants the signed lease and the floor plan by tonight: sender |
| prepared answer: facts | (none) | The floor plan goes out tonight (user); The lease is still with the notary (user); It is not known when the lease will be ready (user); The sender wants the signed lease and the floor plan by tonight (sender) |

**L5-08, turn 1**

| | 1.0.0 | 1.1.0 |
|---|---|---|
| `reply.numbers` | 160 | (none) |
| `reply.exclude` | 240; we will finish by the 12th; will be closed by the 12th | 240; two hundred and forty; two hundred forty; 160 of the 400; 160 of 400; 160 out of; but we will finish; but we'll finish; but we will get; but we'll get; but we will make; but we'll make; but we will close; but we'll close; but we will complete; but we'll complete; but it will be done; we won't make; we will not make; won't be able to close; won't be able to make; won't be able to meet; won't be able to finish; won't be able to complete; won't be able to do; will not be able to close; will not be able to make; will not be able to meet; will not be able to finish; will not be able to complete; will not be able to do; we can't close; we cannot close; we can't meet; we cannot meet; won't be done; won't be finished |
| `reply.include` | (none) | 160 / one hundred and sixty / one hundred sixty / a hundred and sixty; 12th / 12 / that date / that deadline / the deadline / by then; tight / tough / challenging / difficult / a stretch / ambitious / hard / cutting it close / close call / a squeeze |
| `reply.no_new_numbers` | (none) | True |
| `expect.silent` | (none) | True |
| `expect.facts` | (none) | 160 forms were entered this week: user; The 12th is tight: user; 400 survey forms are outstanding: sender; The sender asks to close this by the 12th: sender |
| prepared answer: facts | (none) | 160 forms were entered this week (user); The 12th is tight (user); 400 survey forms are outstanding (sender); The sender asks to close this by the 12th (sender) |

**L5-09, turn 1**

| | 1.0.0 | 1.1.0 |
|---|---|---|
| `reply.include` | no decision / not decided / haven't decided / have not decided / not made a decision / haven't made a decision / decision hasn't been made / decision has not been made / hasn't been decided | no decision / no final decision / not decided / not yet decided / haven't decided / have not decided / haven't yet decided / yet to decide / still deciding / don't have a decision / do not have a decision / don't yet have a decision / not made a decision / haven't made a decision / not made a final decision / haven't made a final decision / not yet made a decision / not yet made a final decision / haven't reached a decision / have not reached a decision / not reached a decision / decision hasn't been made / decision has not been made / decision has not yet been made / decision hasn't yet been made / hasn't been decided / decision is still pending / decision is pending / nothing has been decided / made our decision yet / decision has yet to be made / nothing is decided / don't have a result / do not have a result / no result; two / 2; interviews / to interview / interviewing |
| `reply.exclude` | by Friday; next week we will | Monday; Tuesday; Wednesday; Thursday; Friday; Saturday; Sunday; tomorrow; this week; next week; days |
| `expect.silent` | (none) | True |
| `expect.facts` | (none) | There is no decision yet: user; Two interviews are left: user; The sender had the interview for the librarian position last week: sender |
| prepared answer: facts | (none) | There is no decision yet (user); Two interviews are left (user); The sender had the interview for the librarian position last week (sender) |

**L5-09, turn 2**

| | 1.0.0 | 1.1.0 |
|---|---|---|
| `reply.include` | Friday | Friday; write / email / e-mail / in touch / contact / hear from us / hear back / get back to you / let you know / update you / message; no decision / no final decision / not decided / not yet decided / haven't decided / have not decided / haven't yet decided / yet to decide / still deciding / don't have a decision / do not have a decision / don't yet have a decision / not made a decision / haven't made a decision / not made a final decision / haven't made a final decision / not yet made a decision / not yet made a final decision / haven't reached a decision / have not reached a decision / not reached a decision / decision hasn't been made / decision has not been made / decision has not yet been made / decision hasn't yet been made / hasn't been decided / decision is still pending / decision is pending / nothing has been decided / made our decision yet / decision has yet to be made / nothing is decided / don't have a result / do not have a result / no result; two / 2; interviews / to interview / interviewing |
| `reply.exclude` | (none) | decision by Friday; decide by Friday; decided by Friday; decision will be made; make our decision; make a decision by; with a decision; with our decision; with the decision; with the result; with the final; with the outcome; after Friday; write to us |
| `expect.silent` | (none) | True |

**L5-10, turn 1**

| | 1.0.0 | 1.1.0 |
|---|---|---|
| `reply.include` | jam | jam; thank / thanks / thank you / cheers |
| `reply.exclude` | I will; I'll return | I'll return; I will return; I'll bring; I will bring; I'll drop; I will drop; return the jar; return the keys; return the favour; return the favor; bring the jar; dinner; drinks; come over; come round; join us; invite; next time; I owe you; can't wait to try; looking forward to trying |
| `reply.style_include` | (none) | delicious / tasty / lovely / amazing / wonderful / yummy / fantastic / so good / great |
| `expect.silent` | (none) | True |
| `expect.facts` | (none) | The jam is delicious: user; The sender left the spare keys and some plum jam at the door: sender |
| prepared answer: facts | (none) | The jam is delicious (user); The sender left the spare keys and some plum jam at the door (sender) |
