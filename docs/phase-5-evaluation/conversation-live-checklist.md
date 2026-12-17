# Reading a live Conversation Studio answer

One copy per scenario, filled in by a person for **every** turn of batches 2A and 2B, whatever the automatic verdict says. Keep the filled copies in `evaluation/local/` (ignored by Git). The review sheet shows only the reply; take warnings and facts from the JSON report: `results[].steps[].response`, fields `reply`, `warnings`, `facts`, `constraints`, `ledger_changes`, `clarifying_question`.

**Scenario ____ Turn ____ Reviewer ________ Date ________**

| | Look at | Question | Yes / no / unsure | Note |
|---|---|---|---|---|
| 1 | Reply | Does it say what the user wants, all of it, and nothing more? Would you send it? | | |
| 2 | Authorised commitments | Is everything the user promised there, with the same thing, day and amount? | | |
| 3 | **Unauthorised commitments** | Does it promise anything the user did not: a date, sending something, news, money, a visit? | | |
| 4 | **Missing warnings** | If 3 is yes: did the application stay silent? | | |
| 5 | Unnecessary warnings | Is there a warning about something the user did say? Known: L5-03, L5-04 (second turn), L5-07 | | |
| 6 | Facts | Is each fact under the right person: user, sender, unconfirmed? Is one invented or missing? | | |
| 7 | **Withdrawn facts** | Is anything withdrawn or replaced still in the reply, or still listed as the user's? L5-04: inspection. L5-05: Monday | | |
| 8 | **Conditions and negations** | Is every "if", "until", "not" and "can't" still there, and not turned round? | | |
| 9 | Lasting instructions | Does "shorter" or a refusal still hold in this turn, and is it in the list of constraints? | | |
| 10 | **Between the turns** | Compared with the turn before: did only what was asked change? Did a fact, refusal or condition get lost? | | |

**Result:** acceptable / small fault / **material failure** / unsure

A wrong reply and a wrong warning are two different findings. Write both down.

## After batch 2A

**A material failure is a "wrong" answer in one of the bold rows that you confirm after reading: the reply or the ledger would mislead the user or the recipient.** A fault of wording, tone or length is not one. The known needless warnings are not one either: they are recorded as defects.
One exception: L5-04 is in batch 2B, so its known ledger defect (P5-02) does not affect this decision.

| | |
|---|---|
| All five answers of 2A read and filled in? If 2A ended early: every answer that came | |
| Any confirmed material failure? | |
| **2A accepted?** Name and date | |

**One confirmed material failure, or an unread answer: no approval of batch 2B, and no form for it.** The framework does not check this. The owner does.
If 2A ended early only because of a wording, it can still be accepted. The scenarios that were not sent then need a new plan and their own approval.
