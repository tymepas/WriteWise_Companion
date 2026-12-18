# Phase 5: the complete live baseline

18 Dec 2026. All three features have been tried with their real models on the unchanged application (backend `951c0758733ff9ee…`, prompts `7956d839fb16717e`). **The owner has accepted all three baselines as development evidence. The final acceptance of Phase 5 is open, and the application is not ready for production.**

| | Scenarios | Requests | Usable answers | Details |
|---|---|---|---|---|
| Writing Studio | 23 | 24 | 23 | [writing-baseline.md](writing-baseline.md) |
| Conversation Studio | 10 | 15 | 15 | [conversation-baseline.md](conversation-baseline.md) |
| Smart Dictation cleanup | 13 | 13 | 13 | [cleanup-baseline.md](cleanup-baseline.md) |
| **Together** | **46** | **52** | **51** | one refused by OpenAI (W5-04), answered the second time |

## AI-assisted verdicts

| | What is judged | Pass | Conditional | Fail |
|---|---|---|---|---|
| Writing Studio | the text | 12 | 9 | 2 |
| Conversation Studio | per turn: reply, facts and warnings together | 10 | 3 | 2 |
| Cleanup | per case: text, suggestions and notes | 9 | 4 | 0 |
| **Together** | | **31** | **16** | **4** |

**These are counts, not an accuracy.** Three different things are judged, on cases chosen by hand, one answer each, by AI reviewers. No person has filled in a score.

## What the four failures and the open defects say

| | The model | The application |
|---|---|---|
| **Writing Studio** | adds what nobody said: a "book return after closing" (W5-22), "I am fluent" (W5-36) | does not check meaning at all, so it passes both on without a note |
| **Conversation Studio** | all 15 replies were acceptable | **gets its own facts and warnings wrong:** six wrong notes, a withdrawn fact put back (L5-04), an authorised statement refused (L5-07) |
| **Cleanup** | leaves words alone; misses four of five notes | protects the text, but would offer damage as a suggestion (offline) |

So the three features do not have one common problem. Writing Studio has **no** check, Conversation Studio has checks that **misread**, and cleanup has a good check with **one wrong exit.** What follows from that: [COMMUNICATION_INTEGRITY.md](../COMMUNICATION_INTEGRITY.md) and [RELIABILITY_ROADMAP.md](../RELIABILITY_ROADMAP.md).

## What has not been measured

- How often a live model makes an unauthorised promise, and whether the application notices it live. No live reply held one.
- Whether a live model damages a transcript. None did.
- Any case the development agent has not seen. Speech recognition. Other languages than English, apart from two short cleanup cases. Repeated answers to one case.
- What people think: the score sheets, the Phase 4B blind review and the private test set are open.

## Money

| | Estimated from token counts |
|---|---|
| Writing Studio | $0.082704 |
| Conversation Studio | $0.028479 |
| Cleanup | $0.000735 |
| **Estimated together** | **$0.111918** |
| Reserved for the refused request, cost unknown | $0.170420 |
| Counted in the six ledgers | $0.282338 |

A reservation is not an expense, and what OpenAI billed has not been checked.
