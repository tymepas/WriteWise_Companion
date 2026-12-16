# Evaluation framework: design and safety

Built in Phase 5A (16 Dec 2026). Commands and files: [evaluation/README.md](../evaluation/README.md).

## How a case runs

```
dataset -> runner -> real endpoint of backend/server.py (in this process) -> OpenAI SDK -> evaluation transport
                                                                                             mock:   the scenario's answer
                                                                                             replay: a recorded answer
                                                                                             live:   authorisation -> ledger -> OpenAI
```

The application and the SDK run unchanged, so requests, refusals, time-outs, validation and the ledger are the real ones. Only retries (0) and, in a live batch, output limits are overridden,
in this process. Tests check that the defaults come back.

| Mode | Answers | What it can show | What it cannot |
|---|---|---|---|
| mock | written by the author of the case | what the application and its checks do | how well a model writes: that verdict is always "not measured" |
| replay | recorded earlier | what today's application makes of them | how the model would answer today's prompt |
| live | the provider | both, on these cases | general accuracy |

Every live answer is written to `RUN.recording.jsonl` in the accounting store when it arrives. Recording has no mode of its own, so it cannot go around the authorisation. `run --mode replay --dataset D --recording FILE` uses it later.

## Keeping free runs free

The incident of Phase 4E: the harness replaced the shared client and forgot the one in `server.py`, so one request reached OpenAI. Nothing was generated or billed (HTTP 401). The lesson is that a list of clients
is not a barrier. There are four layers now:

1. **Environment.** `backend/.env` is not opened. The key is a placeholder, the address is `provider.invalid`, proxies are cleared.
2. **Known clients.** Writing Studio, the structured client (Conversation Studio, cleanup) and transcription get the evaluation transport. It accepts only the request the current step expects; any surprise ends the run.
3. **HTTP classes.** The default transports of `httpx` and `httpx2` refuse everything, so a client nobody knows about fails too.
4. **Process.** A Python audit hook refuses DNS lookups, connections (loopback too), datagrams, child processes of every kind, sub-interpreters, and opening `backend/.env`. Network shares are refused when a file is opened or listed there, but not when only its existence is asked. A process that has been sealed cannot be unsealed.

Before each run the backend's source is scanned against a list of what it uses **today**. Any other import, another provider client, another setting on a client, a sub-folder or dynamic loading stops the run until somebody has looked at it.

`evaluation/tests/test_network.py` rebuilds the incident with a plausible key and the real address; it fails before a name is looked up. The same is tested for each feature with its client missing **and** layer 3 or 4 switched off.

**What this is not:** isolation by the operating system. A native extension with its own network code would pass layer 4. None is installed, and the scan would report the import. The existing opt-in live tests in
`backend/tests/integration` talk to a separately started server and are outside this framework; they stay off unless `WRITEWISE_LIVE_TESTS=1`.

## A live batch

Refused unless all of this holds:

- `--mode live`, `--authorization FILE` and `--confirm RUN_ID` are given; the file is outside the repository or in `evaluation/local/`;
- it is complete, approved by name and not expired, and holds nothing unknown: a restriction that nobody reads would be worse than an error. Doubled keys and numbers such as Infinity are refused;
- its digest fits: run id, purpose, dataset and content, scenarios, operations, models, limits, prices, ceiling, and the code: all backend files, this framework, and the versions of the packages that write the request;
- it was written for the accounting store of this user on this computer, and its run id has not been used there, from any checkout;
- the models set for the application are the approved ones.

Before each request: not expired; the planned endpoint, model, reasoning, output limit and size; **exactly** the fields and headers the application writes today, text only, and the application's own key. Then it is reserved in the ledger, on disk, and sent once.
During it, only this transport, in this thread, may connect, and only to addresses that the provider's name resolved to.

| Situation | What happens |
|---|---|
| error, time-out, other model in the answer, service tier with another price, missing or impossible token counts, dearer than the worst case, ledger not writable | counted, run stopped for good, no repeat |
| more answers fail a critical check than the approval allows | noted before anything else is sent, run stopped for good; a person has to read them |
| answer refused, cut off or unreadable for the application | a failure of the model, and one potential critical failure |
| the application asks a second time (prompt mode, lost link) | not sent; the scenario fails and the report names it, the run goes on |
| outcome unknown, also after a crash | the worst case stays charged, and the run cannot be resumed |
| crash or restart between two requests | nothing is reset; `--resume` continues with scenarios that were not started, and the report lists the others. It never happens by itself |
| ledger damaged, missing, or shorter than the recording | nothing more is sent under that run id |
| second process, second request in flight | refused |
| spent plus worst case of the next request above the ceiling | refused |

Worst case: one token per byte of the request plus 1,000, at the higher of input and cache-write price, plus the full output limit, reasoning included, times the factor of the dearest service tier. The application names no tier, so it is not known beforehand. Reported costs use the provider's token counts and are upper estimates, not invoices.

**Recordings** hold the provider's whole answer, with run, plan and dataset. The ledger keeps a digest of each. A replay refuses a recording that does not match both, and leaves out answers that the ledger does not confirm or that were errors of the provider.

**Limits of this:**

- The ceiling is a planning limit on this computer, not a billing limit. At OpenAI a spend alert only sends a message; only a hard limit that has been switched on blocks requests, and not at once, so it can be exceeded a little. Booked costs are worked out from token counts and the price list; the invoice decides.
- The digest finds changes, not forgery: whoever can write files here could write an approval.
- Other code in the same thread could open a raw socket to the provider during a request. The scan is what keeps such code out.
- Transcription cannot be authorised.
- The whole live path has run against a local server, with real sockets. The encrypted connection to OpenAI has not.

To approve a batch: `plan FILE --write evaluation/local/approval.json`, read it, fill in `approval` (`approved: true`, `approved_by`, `expires_at` with time zone, `plan_sha256` copied from the file), and give the run id to whoever starts it.

## Known limitations

Open on 17 Dec 2026. Passing tests do not remove them.

1. **No isolation by the operating system.** The guards work inside the Python process. Native code with its own network access would pass the process guard, and Windows network shares are only partly covered.
2. **The source scan is limited.** It reads the Python files of `backend/` only: not its test folder, not the installed packages, and not what code does while it runs. It compares imports and names with what is used today; code written to get around it could. A clean scan is no proof, which is why the other layers exist.
3. **The accounting store prevents accidents, not intent.** Since 17 Dec 2026 an approval used in one checkout is used in all of them. Whoever edits or deletes ledgers in the store, copies the whole store to another computer, or changes this code can still use one again. There is no central record.
4. **The actual path to the provider has never been tested.** The live path ran against servers on this computer. The encrypted connection to OpenAI, its certificate check and real answers are unproven until the first approved request.
5. **Reviews were done by AI agents, not by a person.** The nine corrections that had not been reviewed have been, together with the accounting store and the stop conditions. The small corrections after that second look were only tested.
6. **The checks of meaning are word lists.** They can miss a changed meaning and can stop for a right answer. See [live batches 1A and 1B](phase-5-evaluation/live-batch-1a-1b.md#what-the-checks-cannot-do).
7. **If the ledger cannot be written after a request was sent, the reason of the stop can be lost.** The request stays counted, the run ends, and it cannot be resumed, because its outcome is not known. Why it stopped is then only on the screen and in the result file, if that could be written.

## The accounting store

`.writewise-evaluation` in the user's folder, the same for every checkout. It holds one ledger and one recording per run, a lock while a run is going on, and an id.

- **Created once by the owner:** `python -m evaluation ledger --init`. Nothing else creates it. If it is missing or damaged, nothing is sent, because nobody knows what has been used.
- **An approval names the store it was written for.** It does not fit another computer, another user, or a store that was deleted and made again.
- **No option and no environment setting moves it.** Another `--out`, another name or place of the approval, or `--resume` change nothing.
- `python -m evaluation ledger` lists the used runs.
- Not in `%LOCALAPPDATA%`: Windows gives some desktop applications a private copy of that folder, so two programs would have seen two stores.

It prevents accidents on one computer. It is **not** tamper-proof and not shared between computers.

## What became of the Phase 4 harness

`phase4_harness.py` (kept outside the repository, read and not run):

| Kept as an idea | Rejected |
|---|---|
| the application in-process from a loopback address | fixed paths, run only by its author |
| a guard at the transport, attempt written before sending | clients replaced by name; a forgotten one was stopped by a patch of one library only |
| caps per operation, in total and in money; stop at the first error | cost guessed as a third of a token per byte, too low for Hindi |
| raw answer and application result side by side | limits in the code, no approval bound to the batch; free and live runs shared one script |
| a self-test before the first request | loading `server.py` before the guard, which read the real `backend/.env` (its dummy key took precedence) |

## Adding to it

- A new import in the backend: the scan stops. Look at it, then add it to `application.IMPORTS`.
- A new provider client: register it in `application.CLIENTS`, give it an operation in `provider.classify`, and add its test.
- A new dataset: add it to `datasets/index.json` and run `validate --register`.
- A changed application: run `free`. A replay difference that is wanted goes into `datasets/replay-expectations.json` with its reason.
