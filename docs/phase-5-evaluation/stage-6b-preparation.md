# Stage 6B: preparation completed on 21 Dec 2026

**Preparation only. Nothing here is authorised, no approval form was written, no provider request was sent ($0), no audio was recorded or transcribed, and no private case was created or seen by the implementation agent.** The application's runtime, prompts and models are unchanged since the published checkpoint. Phase 5 is not complete and the candidate is not ready for production.

**Update, later on 21 Dec 2026.** After the owner's key rotation the text batches were run, each on the owner's separate approval: [stage-6b-live-results.md](stage-6b-live-results.md). The owner kept 6-C and 6-K as proposed here, chose the sequential form for Writing Studio with no potential critical failure allowed, and did not authorise the allowance of six; the plan for all 23 in one batch below was never approved. This page is kept as it was written before the runs.

It continues [stage-6b-validation-plan.md](stage-6b-validation-plan.md) (20 Dec, kept as written with two dated corrections) for the candidate of [stages-1-6a-implementation.md](stages-1-6a-implementation.md).

| | |
|---|---|
| Candidate | `feature/post-hackathon-improvements` at `27ec24d77edeb31241ee145b267b1afeafba1422`, local and remote, clean working tree before this preparation; the hackathon branch at `71b22cdf873850bf4e52871bc78ef89473baeae3` |
| Related pages | [human review workflow](stage-6b-human-review.md), [brief for the authors of the private cases](stage-6b-holdout-authoring-brief.md), [speech recognition proposal](stage-6b-speech-evaluation-proposal.md) |
| Proposed plans | `evaluation/plans/stage-6b/phase-5-6c-conversation.json`, `phase-5-6w-writing.json`, `phase-5-6k-cleanup.json`. Proposals: none authorises anything |
| First batch proposed for the owner's separate approval | **6-C, Conversation Studio** ([commands](#9-commands-for-the-first-batch-after-the-owners-approval)) |

## 1. The manual product review in mock mode (21 Dec 2026)

The owner reviewed the committed application on this computer with the local review setup: the real backend code with fake providers and scripted answers, loopback only. No model, no speech recognition and no provider was involved.

**What kind of evidence each part is,** as the owner stated it on 21 Dec. All 17 scripted scenarios (Writing Studio 5, Conversation Studio 5, Smart Dictation 3, simulated provider errors 4) were completed according to the owner. The implementation agent has seen no screenshot; the screenshots are the owner's and are not in the repository.

| Evidence | What it covers |
|---|---|
| **Supported by the owner's screenshots** | the Writing Studio scenarios; the Conversation Studio scenarios; in Smart Dictation: accepting a correction, inserting the reviewed text, the second confirmation for a high-impact correction, and the prevention of a harmful removal of a "not"; the handling of HTTP 429 and HTTP 504 in Writing Studio and in Smart Dictation; the handling of HTTP 503 in Smart Dictation |
| **Confirmed by the owner, without a screenshot** | the remaining error checks; light and dark theme; the mobile-width layout; keyboard use; copying to the clipboard |
| **Not separately evidenced** | some individual cancellation, reversal and manual-edit actions |
| Checked by the implementation agent before the review; not a review | the same scenarios through the review backend's API, and two of them in a browser |

**Demonstrated by the review, on scripted answers:**

- Writing Studio: the transformation workflows (grammar, rewrite, e-mail from notes), text that comes back unchanged, and integrity findings.
- Conversation Studio: refinement of a reply, the warning for a commitment that could not be matched, the present-tense plan note (also after a refinement), a clear withdrawal of a fact, an unclear withdrawal with the fact waiting for confirmation, and its confirmation.
- Smart Dictation: accepting a correction and inserting the reviewed text, the second confirmation for a high-impact correction, and a suggestion that would remove a "not" being withheld.
- Simulated provider errors: HTTP 429 and HTTP 504 in Writing Studio and in Smart Dictation, HTTP 503 in Smart Dictation. The remaining error checks were confirmed by the owner.

**Not established by it:** what a real model writes, how often notes and findings fire on real answers, speech recognition accuracy, or complete semantic reliability. Every answer was written by the implementation agent to show one behaviour.

**Candidates for interface improvement, recorded and not implemented.** Each needs its own authorisation; none changes a check.

| | Candidate |
|---|---|
| 1 | Simplify the wording of the plan note |
| 2 | Consider "Needs your confirmation" instead of "Needs your word" |
| 3 | Distinguish the writing-quality scores from the integrity findings |
| 4 | Make clear which version of the transcript is selected after corrections were accepted |
| 5 | Explain better why a harmful correction was withheld |
| 6 | Remove the doubled wording in the dictation error messages |
| 7 | Consider a more prominent notification when Writing Studio fails |
| 8 | Investigate whether a correction that keeps the condition should be preferred when the speaker changes an entity and does not explicitly withdraw a condition. This one touches a safety rule (`transcript_safety`) and would need cases and the owner's policy first |

## 2. Models and prices, verified on 21 Dec 2026

Read on OpenAI's own documentation, without a key: the pricing page (Standard, Fast, Ultrafast), the three model pages, the deprecations page, and the guides for prompt caching, reasoning and Fast mode. **Planning figures, not a quotation; check again on the day of each batch.**

| | Writing Studio | Conversation Studio | Cleanup |
|---|---|---|---|
| Configured model (`backend/.env.example`, `evaluation/application.py`) | `gpt-5.6-terra` | `gpt-6.1-terra` | `gpt-6-luna` |
| Has a model page; not on the list of announced deprecations | yes | yes | yes |
| Input, per million tokens | $2.00 | $1.00 | $0.10 |
| Cached input | $0.20 | $0.05 | $0.01 |
| Cache write, 30 minutes (the default) | $2.50 | $1.25 | $0.125 |
| Cache write, 12 hours (only if a request asks for it; the application does not, and the framework refuses a request with any other field) | $5.00 | $2.50 | $0.25 |
| Output, reasoning tokens included | $12.00 | $5.00 | $0.50 |
| Fast mode | 2 times Standard | 2 times Standard | 2 times Standard |
| Ultrafast | not offered | not offered | not offered |
| Reasoning effort in the application | none sent: the provider's default, which the model page gives as medium | `low` (`OPENAI_CONVERSATION_REASONING_EFFORT`, default) | `low` |
| Output limit in the application; in the plan | 6,000; 6,000 | 8,000; 4,000 as in December | 6,000; 3,000 as in December |

- **Unchanged against the December plans:** all input, cached, cache-write and output prices, and the factor 2 for the dearest tier that applies to these models.
- **Reasoning tokens** are billed as output tokens and count against the output limit; an answer that reaches the limit comes back incomplete and is still charged. In December Writing Studio used 48 reasoning tokens in one of 23 answers.
- **Service tier.** The application names none, so the project's setting decides. A project set to Fast answers with the tier `priority` or `fast`; the framework then ends the run at the first answer, with that request booked at its worst case. **To check by the owner before a batch: the project's service tier is Standard.**
- **Regional surcharge.** Regional processing (data residency) adds 10% for models released on or after 5 March 2026. The framework has no field for it. If the project uses data residency, the bill can be up to 10% above what the ledger books.
- **Prompt caching** is on by default from 1,024 input tokens; a first request pays the cache-write price for the cacheable part. The framework books all uncached input at the cache-write price, the higher of the two.
- **Not verifiable without a key:** that this account and project may use the three models, and their `shutdown_date` as the API reports it. Only a request shows that; if a model is refused, the batch ends at its first request and no other model is substituted.

## 3. Request sizes, measured offline

Measured by running the selected scenarios in mock mode on the committed files, in a tree built from tracked files only, with the network refused and a synthetic key.

| | Requests | Smallest | Largest | Byte limit in the plan |
|---|---|---|---|---|
| 6-C | 15 | 11,506 | 12,131 | 16,000 |
| 6-W | 23 | 5,378 | **10,644** | **11,000** |
| 6-K | 13 | 6,685 | 6,817 | 7,000 |

- **Writing Studio: the 20 Dec figure was incomplete.** "Longest about 6,790 bytes" and "a limit of about 8,000" hold for 21 of the 23 scenarios (largest: W5-36 with 6,779). W5-31 and W5-33 are Prompt mode and need 10,644 and 10,591 bytes; with 8,000 the batch would have been refused at W5-31. The December recovery plan allowed 11,000 for the same reason. A Writing Studio request does not depend on the model's answer, so these sizes are exact for the live run.
- **Cleanup** requests are exact as well. The limit of 7,000 leaves 183 bytes, which is enough because nothing in the request varies.
- **Conversation Studio:** a second turn carries the model's first reply and its ledger, so it grows with the answer. 16,000 leaves about 3,900 bytes, as much as in December; a longer request is refused before it is sent and ends the run.

## 4. The three proposed batches

All three: provider `openai`, endpoint `https://api.openai.com/v1/responses`, `retries` 0, one request per step, `store` false or absent, text only, each request reserved at twice the Standard price. The application's code, the framework and the package versions are bound by the approval form, not by the plan file (section 5).

| | 6-C Conversation Studio | 6-W Writing Studio | 6-K cleanup |
|---|---|---|---|
| Plan file | `phase-5-6c-conversation.json` | `phase-5-6w-writing.json` | `phase-5-6k-cleanup.json` |
| Run id | `phase5-6c-conversation-1` | `phase5-6w-writing-1` | `phase5-6k-cleanup-1` |
| Dataset, version | `conversation-live-candidates` 1.1.0 | `writing-dev` 1.2.0 | `cleanup-dev` 1.1.0 |
| Dataset digest | `6bbf5040…9fe951` | `efd59e8a…468134` | `6d36ad75…2891d0` |
| Scenarios, in this order | L5-10, 07, 03, 04, 09, 05, 02, 01, 08, 06 | W5-07, 01, 19, 22, 36, 03, 09, 12, 20, 24, 30, 31, 33, 10, 13, 14, 16, 18, 26, 27, 28, 05, 04 | K5-04, 05, 06, 07, 09, 11, 12, 13, 14, 16, 17, 18, 19 |
| Requests, at most | 15 | 23 | 13 |
| Model; effort | `gpt-6.1-terra`; `low` | `gpt-5.6-terra`; none sent | `gpt-6-luna`; `low` |
| Byte limit; output limit | 16,000; 4,000 | 11,000; 6,000 | 7,000; 3,000 |
| Local ceiling | $0.20 | $0.50 | $0.05 |
| Potential critical failures allowed | 0 | **proposed 6; pending the owner's approval** | 0 |
| Expected cost | about $0.03 (December: $0.028) | about $0.10 to $0.11 (December: $0.083; requests are about 28% longer) | about $0.001 (December: $0.0007) |

**Why the order differs from December.** Each scenario is independent, so the comparison with the recorded December answers does not depend on it. An early stop loses everything behind it, so the scenarios that carry the most information come early: in 6-C the thank-you as a smoke test, then the present-tense plan (L5-07, also sending against arriving), the conditional refund (L5-03) and the withdrawal (L5-04); in 6-W the three smoke scenarios, then the two proposed failures of December (W5-22, W5-36) and the conditional passes. W5-05 and W5-04, the task OpenAI refused once, stay last.

**The decision in 6-W.** The accepted plan of 20 Dec says "stop at the first critical failure". The framework can only count *potential* critical failures: failed word checks. In December they failed 5 of the same 23 answers (W5-19, W5-03, W5-33, W5-22, W5-05), none for a real change of meaning, and they passed W5-36, one of the two real failures. With 0 allowed, 6-W would probably end within its first requests (W5-19 is the third) and need a new approval for the rest, as in December. The plan therefore proposes 6, the value the owner allowed for the December recovery batch "for this batch only". **It is the owner's to confirm or to set to 0**; it is one field, and it is part of the approved digest. The same question in a smaller form for 6-C: December's batch 2B allowed 2; 0 is proposed because all ten scenarios passed their word checks in December.

### What each batch is read for

Every answer is read by a person. AI-assisted reading is reported apart from it ([workflow](stage-6b-human-review.md)).

| | 6-C | 6-W | 6-K |
|---|---|---|---|
| Read for | unauthorised commitments; needless warnings; present-tense plan notes; clear and unclear withdrawal; fact confirmation and attribution; context over turns; sending against arriving | unsupported additions; W5-22 and W5-36; profile grounding; strength of commitments; facts, figures, dates; "not" and conditions; needless rewriting; usefulness; whether each integrity finding is right or needless | the spoken words kept; valid corrections offered; harmful suggestions withheld; "not", conditions, names, quantities; punctuation that changes the meaning; positions; useful notes |
| Reported apart | **warnings, plan notes and silent replies, three separate counts.** A plan note is an advisory on any reply that rests on a present-tense plan, faithful or not: it is never counted as a detected unauthorised commitment | **what the prompt achieved** (the model's text against the December text for the same input) apart from **what the application found** (integrity findings: right, needless, missing) | what the model suggested apart from what the application offered or withheld |
| Aim that stays | L5-04 and L5-09 right; L5-03 and L5-07 read with their plan note; no new miss | no invented fact; at least 80% "would send" is the roadmap's aim for 60 texts, 23 are an observation | **at least 4 useful notes in the 5 cases that need one** |

### Batch 6-C in detail

| | |
|---|---|
| Plan digest (`plan_sha256`) | `0606adb677ed27bea709e1aca16585b20fc15dc653f763bac5fe08eca61885c4`, computed on 21 Dec exactly as `plan --write` does: over the plan, the dataset, the backend, framework and package identity of section 5, and the id of this computer's accounting store. It changes when any of them changes, also the price date. **What counts is the value in the form the owner writes;** if it differs from this one, something bound has changed and should be found before approving |
| Dataset | `conversation-live-candidates` 1.1.0, `6bbf5040516d2701703199fae394c76c814feb3b566c5cbe139b90c1229fe951` |
| Scenarios in order, with their requests | L5-10 (1), L5-07 (1), L5-03 (1), L5-04 (2), L5-09 (2), L5-05 (2), L5-02 (2), L5-01 (2), L5-08 (1), L5-06 (1): 15 |
| Model; effort; limits | `gpt-6.1-terra`; `low`; 16,000 bytes per request; 4,000 output tokens; 15 requests; ceiling $0.20; retries 0; potential critical failures allowed 0 |

**The $0.073 and the $1.24 are two different worst cases.** Both use the same formula for one request: (bytes + 1,000) × $1.25 plus 4,000 × $5, per million, at Standard prices; a reservation is twice that.

| | Bytes | One request, Standard | Reserved (twice) | 15 requests |
|---|---|---|---|---|
| What the ledger reserves: the request as it was really written | 11,506 to 12,131 measured | $0.0356 to $0.0364 | **$0.0713 to $0.0728** | $1.08 if every reservation stayed, which cannot happen |
| What `plan` prints: every request at the byte limit | 16,000 | $0.04125 | $0.0825 | $0.6188 at Standard; **$1.2375 at twice** |

Neither total can be booked. Requests go one at a time; when an answer arrives its reservation is replaced by its cost by token counts, and a request whose cost stays unknown keeps its reservation and ends the run. The ledger never holds more than the ceiling: **$0.20**.

**Tier and surcharge.**

| The answer says | Booked | Run |
|---|---|---|
| tier `default` (Standard) | the cost by token counts at Standard prices: uncached input at the cache-write price, cached input at its own, all output including reasoning at the output price | continues |
| no tier, or `auto` | twice that cost, because the tier is not proven | continues |
| any other tier (`priority`, `fast`, `flex`, …) | the reservation stays | ends |
| regional processing | not modelled. If the project uses data residency the bill can be 10% above the ledger: at most $0.22 | |

**When a potential critical failure stops the batch.** It is counted per scenario, after the scenario's last turn, and before the first request of the next scenario. Checked against a fake provider on 21 Dec:

- A failed critical word check in the **first turn of a two-turn scenario does not hold back its second turn**: that request is still sent, then the scenario is judged and the batch ends. So with 0 allowed, the first potential critical failure costs at most one further request, and none from another scenario.
- A fault at the provider's side (a status other than 200, another model, an unapproved tier, missing token counts, a cost above the worst case) ends the batch **at that request**; a second turn is not sent.
- An answer the application cannot use ends that scenario at once and counts as a potential critical failure.
- What counts in 6-C: the HTTP status; the word checks of the reply (must contain, must not contain, figures kept); standing wishes that must be kept or gone; what must and must not be sent to the model in a later turn. **Not counted:** warnings, plan notes, fact labels and silence, which a person reads.

### Writing Studio: no automatic semantic stop, and a sequential alternative

**Invented factual content cannot trigger an automatic stop today.** The stop counts failed word checks. In December those checks recognised neither of the two real failures (W5-22 failed for an unrelated spelling; W5-36 passed) and failed four other answers whose meaning was kept. The application's own integrity findings are word rules for figures, dates, "not", conditions and promises; they do not see an invented place, step or qualification, and a live run does not stop on a finding in any case. Inside one batch of 23, no person sees an answer before the last request is sent. This holds whatever the threshold is.

**Alternative, proposed and not prepared: the same 23 scenarios in three sequential batches,** each with its own plan file, run id, approval form, ledger and ceiling, and a person reading every answer before the next one is approved. It needs three further plan files in `evaluation/plans/stage-6b/` and nothing else: no change to the application, to the evaluation framework or to any historical plan. The framework does not know the order; as in December (2A before 2B), the order is kept by not writing the next form.

| | Scenarios | Requests | Largest reservation | Ceiling | Completes if the average booked cost stays below about |
|---|---|---|---|---|---|
| 6-W1 | W5-07, 01, 19, **22, 36** | 5 | $0.183 | $0.25 | $0.017 |
| 6-W2 | W5-03, 09, 12, 20, 24, 30, 31, 33, 10 | 9 | $0.202 | $0.30 | $0.014 |
| 6-W3 | W5-13, 14, 16, 18, 26, 27, 28, 05, 04 | 9 | $0.178 | $0.30 | $0.015 |

- **What it buys.** After five requests a person has read the two December failures and the three smoke texts, and decides whether 18 more are worth sending. "Three texts with an invented fact" becomes a rule that can be kept, between batches. A refusal or a stop loses at most the rest of a small batch.
- **What it costs.** The expected spend is the same, about $0.10 to $0.11. The ceilings add up to $0.85 instead of $0.50, because every batch has to hold one whole reservation ($0.18 to $0.20) above what it spends; three batches cannot be fitted under $0.50 together. A two-batch form (6-W1 as above at $0.25, the other 18 at $0.45) adds up to $0.70. Three approvals and three readings instead of one.
- **Thresholds stay the owner's decision** in either form. With batches this small, a word-check false alarm ends at most a few requests, so a lower value per batch than 6 becomes workable.
- If the sequential form is chosen, the single plan `phase-5-6w-writing.json` is not approved: the ledger would not stop the same scenario from being sent under two run ids.

## 5. Authorisation safeguards

**What an approval is bound to.** `python -m evaluation plan FILE --write FORM` computes one digest over all of the following. A change to any of them after the approval makes the form unusable.

| Bound | Value for the committed candidate |
|---|---|
| Backend (every file of `backend/` except tests, caches and environment files) | `6e432eb72267bba3b7f869d7868a49753d59b065092e5908209c3dabd1dd5cfe` |
| Evaluation framework (`evaluation/*.py`) | `1e5dc28423a2f4d651400622c8394b17ccb2764f98bbf0df33536f47f5ae32a9` |
| Packages | openai 3.69.1, httpx2 2.18.1, pydantic 2.14.4, fastapi 0.110.1, python-dotenv 1.2.4 |
| Dataset name, version and digest; the scenario identifiers in order | as in section 4 |
| Model, reasoning effort, byte limit, output limit, requests per operation and in total | as in section 4 |
| Ceiling, retries (must be 0), potential critical failures allowed, the price table with its source and date, the factor for the dearest tier | as in the plan |
| The accounting store of this computer and user | written by `plan --write` |

The backend digest was computed on the working tree of `27ec24d` and is the same in a tree built from the committed files. It covers the backend only. The 21-file runtime fingerprint of the implementation report (`c521b35b…`) also covers the interface, which a live evaluation does not run. Prompts are part of the backend files; their own digest in reports is `bdf9d2d7459ad6fd`. Each plan file repeats these values under `expected_binding`, which the framework does not read: if the form shows other values, the code is not the prepared one.

**Checked on 21 Dec, offline, on the committed files:** the framework's own tests (section 8); each of the three plans yields a valid form that is refused until approved and cannot be written into the repository; each ran whole in live mode against a fake provider with the real requests, reservations and ledger.

### Stops the framework enforces by itself

| When | Ends or refuses the run |
|---|---|
| Before anything is sent | no form, a form inside the repository, the example form; not approved, no approver, no expiry or expired; the digest does not match; the run id is not repeated with `--confirm`; another dataset content; the code, framework or packages changed; other scenarios; the run id was used, is running, or its ledger is missing or damaged; another accounting store; the configured model differs from the approved one; no key |
| For each request | another endpoint, header, key, model, output limit, effort or field; `store` true; anything but text; more bytes than allowed; the form has expired; the count per operation or in total is used up; a second request for the same step (no retries); **what is booked so far plus this request's reservation would exceed the ceiling** |
| After each answer | HTTP status other than 200, a refusal included; another model; a service tier other than Standard or unnamed; missing or impossible token counts; a cost above the worked-out worst case; any error after sending (the request stays booked at its worst case) |
| After each scenario | more potential critical failures than allowed: HTTP failure, an answer the application could not use, a failed critical word check; in cleanup a spoken word lost, changed or added in the shown text, or a suggestion at a wrong position |
| Always | any network operation outside the approved request; a ledger that cannot be written |

### What only a person can decide

- **Whether a warning was right, needless or missing, and whether a plan note sits on a faithful reply.** In a live run the framework drops the expectations for warnings, facts and silence, because the reply is the model's. An unauthorised commitment without a warning does not stop 6-C.
- **Invented content in Writing Studio.** No automatic stop exists for it ([section 4](#writing-studio-no-automatic-semantic-stop-and-a-sequential-alternative)). "Stop after 3 texts with an invented fact" cannot be enforced inside one batch: it runs through in a few minutes without showing its answers. It can be kept between sequential batches.
- **Harmful or misleading suggestions and notes in cleanup,** as long as the shown text keeps the speaker's words.
- **The order.** The framework does not know that 6-C is read before 6-W is approved.
- **The conditions outside the framework:** the key has been rotated; the project's service tier is Standard; data residency is off or its 10% is accepted; the prices were checked on the day; a spend limit or alert is set at the provider (the local ceiling is a planning limit, not a billing limit).

## 6. Costs and reservations

A request is sent only if what is booked so far plus its own reservation stays within the ceiling. The reservation is the worst case of that request at twice the Standard price: all input at the cache-write price, the whole output limit used. When the answer arrives, the booking falls to the cost by its token counts (doubled when the provider does not name the tier). A request whose cost stays unknown keeps its reservation and ends the run.

| | 6-C | 6-W | 6-K |
|---|---|---|---|
| Reservation per request, measured sizes | $0.072 to $0.073 | $0.176 to $0.202 | $0.0049 to $0.0050 |
| Reservation per request at the byte limit | $0.0825 | $0.204 | $0.0050 |
| Worst case of all requests at Standard prices (printed by `plan`) | $0.6188 | $2.3460 | $0.0325 |
| The same at the dearest tier | $1.24 | $4.69 | $0.065 |
| **Ceiling: the most the ledger can book** | **$0.20** | **$0.50** | **$0.05** |
| Largest possible bill if a 10% regional surcharge applies | $0.22 | $0.55 | $0.055 |
| Completes if the average booked cost per request stays below about | $0.009 | $0.0145 | $0.0037 |
| December's average cost per request (tier confirmed as Standard) | $0.0019 | $0.0036 | $0.00006 |

**Is each ceiling enough for the reservation mechanism?** Yes at the tier December's runs were answered in. The worst case of all requests is far above each ceiling by design: the ceiling does not cover it, it stops the run before it.

- **6-C, $0.20.** Completes with every answer as long as the longest recorded one of this model (2,975 input and 474 output tokens: $0.091 in all). If the provider does not name the tier, costs are booked double: ordinary answers still complete, with about $0.002 to spare; answers as long as the longest recorded one would end the batch after 11 of 15 requests. **To cover that case as well the ceiling would have to be $0.26.** December's two batches for the same 15 requests had $0.12 and $0.18. Proposed as the owner named it, $0.20; an early end loses L5-01, L5-08 and L5-06 first.
- **6-W, $0.50.** Completes at 1,700 input and 250 output tokens per request ($0.167 in all; December's average was about half of that), also with an unnamed tier ($0.334). It would end early at about 3,000 and 700 tokens per request (after 21 of 23). No adjustment proposed.
- **6-K, $0.05.** Completes even if every answer used the whole output limit ($0.023).

Expected for all three together: about $0.14. Ceilings together: $0.75.

## 7. Credential rotation: the owner's task before any live batch

Recommended as a precaution on 18 Dec 2026, after scratch copies had briefly included the local environment file ([handover](../DEVELOPMENT_HANDOVER.md#scratch-copies-mandatory)). The implementation agent does not read, copy, print, change or rotate the key and sends no request to test it.

1. **Review usage.** On the OpenAI platform, in the organisation and project the key belongs to: the usage and cost pages since 15 Dec 2026, by key where the page offers it, and the key's "last used" time. Expected from this project: the documented runs of 15 to 18 Dec. Anything on another day, another model or of another size is a reason to revoke at once.
2. **Create the replacement.** A new secret key in the same project, with a name that says what it is for and the date. Give it no more permissions than the application needs (the Responses API, and audio transcription only if dictation is used). Copy it once, straight into a password manager.
3. **Update the local configuration.** Open `backend\.env` in an editor yourself and replace the value after `OPENAI_API_KEY=`. Do not paste the key into a chat, a terminal command, a document or a screenshot, and do not run a command that prints the file. The file is ignored by Git: `git status` must stay clean afterwards.
4. **Revoke the old key** on the same page, after step 5 has shown which other places used it.
5. **Find what else depends on it, by name and not by value.** The documents say the original WriteWise production application reads an `OPENAI_API_KEY` from its Vercel project settings, and that the plan is to reuse that key for the integration. Whether the Companion's local key **is** that production key cannot be told without comparing values, which the agent must not do. On the OpenAI key list, compare the key's name, creation date and last-used time; in Vercel, look at when the variable was last changed. If it is the same key, put the replacement into the Vercel project and redeploy **before** revoking, or the production Writing Studio stops. Other places to think of: another local copy of either repository, another computer, a CI secret.
6. **Verify without exposing it.** The first lines of the next live run are the test: the framework refuses with "backend/.env has no OPENAI_API_KEY" if the value is missing, and a wrong key ends the batch at its first request with HTTP 401 and that one request booked at its worst case. Before that, without any request: `git status --short` shows nothing, and `git check-ignore backend/.env` prints the path. The old key showing "revoked" and no use after the rotation is the provider-side check.

While on that page: confirm the project's service tier is Standard, note whether data residency is on, and set a monthly budget or alert small enough to notice a mistake.

## 8. Verification of this preparation

| Check | Result |
|---|---|
| Local `HEAD`, the remote branch on GitHub, the hackathon branch | `27ec24d…`, `27ec24d…`, `71b22cd…`; clean tree and no stash at the start |
| Evaluation framework tests, on the committed files in a tree of tracked files only | 562 passed, 0 failed (the same count as on 20 Dec). They include the refusals of an unapproved, changed, expired or reused approval, the ledger across two checkouts, the ceiling, the tier and the network guard |
| The seven registered datasets | valid with their versions and digests |
| The three plans | valid forms; refused unapproved; whole runs against a fake provider end as described in sections 4 to 6. The digest of 6-C was computed in the repository with the network refused; for it the id of the accounting store was read from its `store.json`, and no ledger, recording or approval was opened |
| Provider requests, audio, transcription | 0 |
| `backend/.env`, review keys, accounting store, `evaluation/local/` | not opened, copied or changed. The plan and size checks ran in a scratch tree with its own empty home folder |
| Application runtime, prompts, datasets, fixtures, historical plans | unchanged; the new plans lie in a sub-folder, so the tests that list the historical plans are unaffected |

## 9. Commands for the first batch, after the owner's approval

**Not to be run before the owner has rotated the key, read the plan and decided to approve 6-C.** Steps 1 and 2 send nothing.

```powershell
# 1. What the batch would send and cost. Sends nothing.
.\.venv\Scripts\python.exe -m evaluation plan evaluation/plans/stage-6b/phase-5-6c-conversation.json

# 2. The approval form, after the last change to the code. Sends nothing.
.\.venv\Scripts\python.exe -m evaluation plan evaluation/plans/stage-6b/phase-5-6c-conversation.json --write evaluation/local/approval-6c.json
```

3. The owner opens `evaluation/local/approval-6c.json`, checks that `application.backend_sha256` is `6e432eb7…dd5cfe` and `dataset.sha256` is `6bbf5040…9fe951`, and fills in `approval`: `"approved": true`, `"approved_by"`, `"expires_at"` with a time zone (for example `2026-12-22T20:00:00+05:30`), and `"plan_sha256"` copied from the same file.

```powershell
# 4. The batch: 15 requests at most, ceiling $0.20, no retries.
.\.venv\Scripts\python.exe -m evaluation run --mode live --dataset conversation-live-candidates --authorization evaluation/local/approval-6c.json --confirm phase5-6c-conversation-1 --out evaluation/local/runs/phase5-6c-conversation-1.json

# 5. Read it, make the review sheet, see what was used.
.\.venv\Scripts\python.exe -m evaluation report evaluation/local/runs/phase5-6c-conversation-1.json
.\.venv\Scripts\python.exe -m evaluation review make evaluation/local/runs/phase5-6c-conversation-1.json --out evaluation/local/review-6c
.\.venv\Scripts\python.exe -m evaluation ledger
```

The review sheet shows the replies and not the application's warnings, plan notes and facts: those are in the JSON report, and each turn is read with the [conversation checklist](conversation-live-checklist.md) and the [review workflow](stage-6b-human-review.md). An approval covers one run: after a stop, what is left needs a new plan with a new run id.

## 10. Final Phase 5 acceptance: the decision matrix

Nothing in this table is decided here, no criterion is lowered, and Phase 5 is not declared complete. "Development" is the offline result on cases the implementation agent wrote or tuned on.

| Area | Accepted development target | Development result | Known remaining defect | Needed from independent validation (private cases) | Needed from a fresh live run | Needed from people |
|---|---|---|---|---|---|---|
| Unauthorised commitments (P5-01, 04, 07) | missed at most 2 of 43; hard ones at most 10 of 100 | 0 of 43; 2 of 100 | RV-033, RV-039; wider or stronger promise after the user's own "will"; changed fee amount; arrival statements without a detected promise | missed at most 3% of up to 100 ordinary, 10% of hard ones | 6-C: no unauthorised commitment without a warning | every turn read |
| Withdrawn commitments | | Stage 0 cases right | a later "will" after a general "do not commit" | **taken back and not flagged: 0 in at least 30** | 6-C | |
| Needless warnings and notes | at most 5 of 36 | **8 of 36, not met** (accepted by the owner as a documented trade-off of the candidate; the aim stays) | every reply to a present-tense plan carries a note or a warning; 11 Stage 0 replies that expect silence carry the note | at most 5% ordinary, 10% plain permissions, with notes counted apart from warnings | 6-C: L5-03 and L5-07 | is the plan note understood |
| Withdrawal and facts (P5-02, 18, 20, 08, 03) | withdrawals at least 95%; every real claim of finished work flagged | 59 of 59; 19 of 19 | P5-03 pinned limit; L5-06 and L5-07 facts; a merged fact survives an unclear withdrawal | withdrawn facts shown as the user's at most 5% of up to 60; true facts unconfirmed reported | 6-C: L5-04, L5-09 | labels of the ten scenarios |
| Dictation corrections (P5-21, 22) | harmful offers at most 3 of 32; name substitutions 0; all 25 right corrections kept | 0 of 32; 0; 11 of 11 legitimate | lowercase names; opposites in two words; "25 mg would be dangerous" | harmful offers at most 5% of up to 60; right corrections lost at most 5% of up to 40 | 6-K: harmful suggestions withheld | the 13 answers; the 32 and 2 historical offers if they are to count as human-reviewed |
| Review notes (P5-09) | 4 of 5 useful; at most 1 needless in 10 clear texts | **3 of 5 by rule, not met**; 0 needless of 53 | depends on the model | the same aims | 6-K: at least 4 of 5 | usefulness |
| Writing Studio grounding (P5-05, 15, 16) | no changed figure without a finding; no invented place, step, offer or qualification | 29 of 34 seeded changes pointed at; 0 of 36 good answers flagged; 13 of 90 faithful fresh texts flagged at first contact | **P5-05 not closed:** invented content without a figure, date or promise is not found; promises are counted, not compared; "9:00" to "21:00" | no changed figure without a finding; needless findings at most one in ten texts | 6-W: W5-22 and W5-36; then at least 60 live texts for the roadmap's aim | "would send" at least 80%; no more wrong notes than one in ten |
| Needless rewriting, suggestions, error texts (P5-13, 14, 17) | a clean text may come back unchanged | implemented | prompt effect unverified | | 6-W: W5-03, W5-05, W5-27 | usefulness |

**Release exceptions that would need the owner's explicit, written approval** (none is given; each is a release blocker or a named limit today):

- what remains of P5-05, or instead the separately authorised experiment with a second model;
- P5-03 with its documented limits;
- RV-033, RV-039, S0-07-04 and the inherited matcher limits after the user's own "will";
- needless notes above the aim (8 of 36), and the plan note as the treatment of present-tense plans. **The plan note is a precautionary review mechanism. It is not semantic verification** and does not close P5-07;
- review notes below 4 of 5;
- the dictation limits listed above;
- English only (P5-10).

**Verification by a second model: when to decide.** Deferred by the owner on 18 Dec. Reconsider if 6-W or the private Writing cases still show invented content that the rules cannot see (the W5-22 kind). Then the next evidence is the separately authorised offline experiment of the roadmap on existing texts, not a build. A second model of the same family may share the first one's blind spots, doubles the use of rate limits, needs its own spending limit and its own privacy statement, and must never show "checked" when it did not run.

**English first.** Writing Studio is English-first. Conversation Studio's safeguards are validated for English only; Hindi and Hinglish words give no permission and support no fact. Smart Dictation keeps Hindi and Hinglish words as spoken. No multilingual reliability is claimed, and speech recognition has no validation of its own yet.

**Ready for integration is not ready for production.**

| | Needs |
|---|---|
| Final Phase 5 acceptance | the private subsets A to E once each and F untouched until the end; the three live batches read by people; the open human reviews; the owner's decisions on the exceptions above |
| Integration into the original WriteWise (Phase 6) | the owner's separate decision after that; by content, never a merge. It does not make anything production-ready |
| Production | all of the above, and: `store: false` and secret redaction in every Writing Studio mode (P5-12), sign-in, request limits, a spending limit, monitoring, safe behaviour when the provider fails, speech recognition validated separately, the owner's final acceptance |
