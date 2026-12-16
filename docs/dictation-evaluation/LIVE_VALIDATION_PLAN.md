# Smart Dictation: physical microphone test and controlled live validation

Prepared in Phase 2.1 (16 December 2026). Part 1 costs nothing. Parts 2 to 4 need explicit approval before any command that starts the live backend.

## Status (16 December 2026, Phase 2.3.1)

| Stage | Allowance | Used | Result |
|---|---|---|---|
| A, transcription | 2 | **2** | Both succeeded. One live defect found and fixed |
| A, cleanup | 1 | **1** | Succeeded. Conditional pass (meaning kept, ambiguity flagged, not resolved) |
| A, generation | 0 | 0 | Three blocked attempts; none reached a provider |
| **A total** | | **3 requests, about $0.051** | **Stage A complete.** [stage-a-results-2026-12-16.json](stage-a-results-2026-12-16.json) |
| B, transcription | 8 | **8** | 7 usable transcripts. 1 empty accidental recording, which was counted. A 9th request (the Hinglish hint) was refused by the cap |
| B, cleanup | 3 | **3** | All safe: no text changes, useful review notes. A 4th was refused by the cap |
| B, generation | 0 | 0 | Two blocked Writing attempts and one free canned conversation turn |
| **B total** | | **11 requests, about $0.134** | **Stage B closed, allowances spent.** B7 not run. See [Stage B outcome](#stage-b-outcome-phase-231) and [stage-b-results-2026-12-16.json](stage-b-results-2026-12-16.json) |
| **A + B** | | **14 requests, about $0.185** | |

Stage A ran behind a temporary harness outside the repository (`%TEMP%\opencode\dictation-stage-a\stage_a_app.py`, kept unchanged as evidence). It wrapped the unmodified backend, allowed only the dictation routes, capped recordings at 30 s in the browser, and logged evidence without audio or credentials. It refuses to start unless every setting is the approved value. It was dry-run against a local fake provider before the live run, and was never restarted after the first request.

### Harness v2 for later stages (prepared, dry-run only)

`%TEMP%\opencode\dictation-validation\validation_harness.py` (outside the repository) replaces the Stage A harness for any future session:

- **Readable blocks.** Blocked routes still never reach the application. They answer the browser's CORS check, and the request itself, with CORS headers for the single approved origin. The app then shows "Blocked in the <stage> validation environment: only Smart Dictation requests are allowed here, so nothing was generated or sent." instead of "Could not reach WriteWise". Other origins get no CORS headers.
- **Declared settings.** Approved values live in a JSON file given as `VALIDATION_SETTINGS`. The harness refuses to start unless the environment matches it exactly and no provider URL override is present.
- **Optional canned conversation.** With `"allow_canned_conversation": true`, `POST /api/conversation/turn` is allowed only if `CONVERSATION_STUDIO_MOCK=1`, which returns labelled canned replies and calls no AI service. As a second guard, the harness refuses any Anthropic call outside `/api/dictation/cleanup`.

Dry run on 16 December 2026, against a local fake provider with dummy keys: 15 of 15 checks passed. It covered refusal without the canned mode, the readable 403 with CORS headers for the approved origin only, a canned turn with no Anthropic call, both caps, independent cleanup availability, and 0 retries.

Usage, after approval: write a settings file like `settings-dryrun.json` with the stage name, caps and browser limit, set the same values in a fresh PowerShell window as in Part 3, then start uvicorn with `stage_a_app:app` replaced by `validation_harness:app`, `--app-dir` pointing at `dictation-validation`, and `$env:VALIDATION_SETTINGS` set to the file.

### Stage A cleanup (run in Phase 2.2.2)

Before sending, the evidence log showed that the original Stage A process was still running and that no cleanup or Anthropic call had happened. The transcript taken from the log was byte-identical to the recognised Test 2 transcript. The one request was then sent with the command below. It succeeded in 10.3 s; the provider reported `claude-fable-5-2`, with 1,547 input and 902 output tokens. Results and evaluation are in `stage-a-results-2026-12-16.json`. The allowance is now 0 transcriptions and 0 cleanups. The counters were not reset.

The command used (kept for the record; it would now return 429):

```powershell
$h = "$env:TEMP\opencode\dictation-stage-a"
# The exact transcript the provider returned in Test 2, taken from the evidence log (not retyped).
$t = (Get-Content "$h\evidence.jsonl" | ConvertFrom-Json | Where-Object { $_.event -eq "api_request" -and $_.path -eq "/api/dictation/transcribe" } | Select-Object -Last 1).response.transcript
$body = [Text.Encoding]::UTF8.GetBytes((@{ transcript = $t } | ConvertTo-Json -Compress))
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8002/api/dictation/cleanup -ContentType "application/json; charset=utf-8" -Headers @{ Origin = "http://127.0.0.1:3001" } -Body $body |
  ConvertTo-Json -Depth 6 | Set-Content "$h\stage-a-cleanup-response.json" -Encoding utf8
```

The recorded transcript and cleanup are in `frontend/e2e/stage-a-live.json`. They are replayed without any AI service:

- in Jest and Playwright tests;
- in the preview at **http://127.0.0.1:4180/?mock-dictation=stageA2-replay** (alias `stageA2`), each text marked "[Replay of a recorded live result, Stage A, 16 Dec 2026. No AI service is called.]".

A scripted check of that preview passed 30 of 30 checks:

- the Friday conflict is shown and Monday is not flagged;
- insertion is blocked while the conflict is unresolved;
- the real notes and correction are shown;
- the original stays selectable and the cleaned version editable;
- the conflict is flagged on the cleaned version too;
- editing resolves it;
- insertion goes into the intention field, and only status, transcribe and cleanup requests were made.

## Part 1: physical microphone test (free, mock preview)

Uses the isolated preview at **http://127.0.0.1:4180** (`npm run preview:mock` from `frontend/`, after `npm run build`). The recording goes only to the preview server, which counts the bytes and discards them; the transcript is synthetic and starts with `[Preview mock]`. No AI service is involved. `127.0.0.1` counts as a secure context, so browsers allow the microphone over plain HTTP there.

Steps (the same in each browser):

1. Open http://127.0.0.1:4180. Type a few words into **Your text**, for example `Keep this text.`
2. Click the microphone beside the character counter. Read the notice: it starts with "Demo mode: recordings go only to this demo server, which discards them."
3. Click **Start recording**. The browser asks for the microphone: choose your microphone and **Allow** (for this visit or this site).
4. Speak for about 5 seconds, pause for 3 to 4 seconds, then speak again for about 5 seconds. The timer keeps running through the pause.
5. Click **Stop recording**. Check that "Recording ready (0:1x)" matches roughly how long you recorded.
6. Check the microphone is released (see the browser notes below). It should be released as soon as you stop.
7. Either click **Discard** (the field must still say `Keep this text.`), or click **Transcribe**: the review shows the synthetic transcript, and the field is still unchanged.
8. Click **Use transcript**. Only now does the field change: `Keep this text. [Preview mock] ...`. Nothing is generated.
9. Repeat once with **Cancel** during recording, and once with Escape during recording: the field stays unchanged and the microphone is released each time.

Optional scenarios: add `?mock-dictation=empty`, `failure`, `timeout`, `long`, `risky` or `cleanup-fail` to the URL.

| Browser | Permission prompt | Microphone in use | Reset the permission |
|---|---|---|---|
| Chrome | Pop-up under the address bar | Red dot on the tab and a microphone icon at the right of the address bar while recording | Click the site icon left of the address, then Site settings > Microphone, or `chrome://settings/content/microphone` |
| Edge | Pop-up under the address bar | Red dot on the tab and a microphone icon in the address bar | Site icon > Permissions for this site, or `edge://settings/content/microphone` |
| Brave | Pop-up under the address bar | Microphone icon in the address bar | Site icon > Site settings, or `brave://settings/content/microphone`. Shields do not block the microphone; if no prompt appears, check that microphone access is not set to "Block" there |

On Windows 11 a microphone icon also appears in the taskbar while any app uses the microphone, and **Settings > Privacy & security > Microphone** lists recent use. If the browser shows "Permission denied", Windows may be blocking browsers: enable "Let desktop apps access your microphone".

Record your result (browser and version, microphone, pass or fail per step). Until you do, the report must keep saying "physical microphone: not tested".

## Part 2: what limits are enforced, and by what

| Limit | Value | Enforced by |
|---|---|---|
| Model selection | `OPENAI_TRANSCRIPTION_MODEL` and `DICTATION_CLEANUP_MODEL` must both be set. No default, no fallback, deprecated transcription models rejected | **Code** (`transcription_provider.py`, `transcript_cleanup.py`) |
| Retries | 0 for transcription and cleanup | **Code** (checked against the real SDK objects) |
| Timeouts | 60 s transcription, 60 s cleanup (browser waits up to 75 s) | **Code** |
| Live request count per server process | `DICTATION_MAX_TRANSCRIPTIONS`, `DICTATION_MAX_CLEANUPS`. A request is counted just before it is sent, so failed and timed-out requests count | **Code**, in memory. **Resets when the backend restarts**, so the operator must set the remaining numbers on every restart |
| Upload size | 3,000,000 bytes | **Code** (browser and server) |
| Recording duration | 90 s | **Browser only.** The server cannot measure duration. Shorter limits per stage (30 s in Stage A) depend on the **operator** |
| Cleanup input | 5,000 characters of transcript (plus a 3,199-character system prompt) | **Code** |
| Cleanup output | `max_tokens` 6,000 (includes the model's thinking), effort `low` | **Code** |
| Local-only access | Loopback peer, no forwarding headers, local Host, local Origin when present; never on Vercel | **Code**. Not authentication: any program on this machine can use it |
| $1.50 ceiling | Estimate | **Not enforced.** For a hard cap, set provider-side limits in the OpenAI project and the Anthropic workspace. Check those consoles before starting; that is an operator step |
| Stop on authentication or model errors | See below | **Operator** (the code reports the error and does not fall back; it does not stop the session) |

### Stop conditions

Stop the batch, stop the backend (Ctrl+C) and report if any of these happens:

- any 500 response whose message mentions credentials or configuration (rejected key, model not available to the key);
- a 403 from the local-only gate, a 429 from the provider, or a 504 timeout twice in a row;
- any transcript that contains words that were not spoken (beyond small recognition errors), or any sign of a different model;
- the backend log shows a model other than `gpt-transcribe` or `claude-fable-5-2`;
- the planned request count is reached.

## Part 3: commands (after approval only)

Ports 3001 and 8002 were free on 16 December 2026. Check again first; nothing here touches 3000, 8001 or 4180.

```powershell
Get-NetTCPConnection -State Listen -LocalPort 3001,8002 -ErrorAction SilentlyContinue
# No output means both ports are free.
```

### Window 1: live backend (Stage A)

Open a **new** PowerShell window. The variables below exist only in that window and the server it starts. Credentials are read from `backend/.env` by the server; they are not printed or changed.

```powershell
cd "E:\Event Files\15th_Dec_ClaudeEvent\WriteWise_BuildDay_15Dec2026"

# Use the real provider endpoints, even if another tool set an override in this window.
Remove-Item Env:OPENAI_BASE_URL, Env:ANTHROPIC_BASE_URL -ErrorAction SilentlyContinue

$env:DICTATION_ENABLED = "1"
$env:DICTATION_MOCK = "0"
$env:DICTATION_CLEANUP_ENABLED = "1"
$env:DICTATION_ALLOW_REMOTE = "0"
$env:OPENAI_TRANSCRIPTION_MODEL = "gpt-transcribe"
$env:DICTATION_CLEANUP_MODEL = "claude-fable-5-2"
# Stage A: at most 2 transcriptions and 1 cleanup from this process.
$env:DICTATION_MAX_TRANSCRIPTIONS = "2"
$env:DICTATION_MAX_CLEANUPS = "1"
$env:CORS_ORIGINS = "http://127.0.0.1:3001"

.\.venv\Scripts\python.exe -m uvicorn --app-dir backend server:app --host 127.0.0.1 --port 8002 --no-proxy-headers
```

Accepted flag values: `1`/`0`, `true`/`false`, `yes`/`no`, `on`/`off` (any other value disables dictation as a configuration error). Caps: a whole number of requests; empty means no cap.

Check it (in another window). This reads configuration only and calls no provider:

```powershell
Invoke-RestMethod http://127.0.0.1:8002/api/dictation/status
# Expect: available True, cleanup_available True, mock False
```

### Window 2: frontend for the live backend

The development server is used so the production `build/` folder (served by the 4180 preview) is not rebuilt.

```powershell
cd "E:\Event Files\15th_Dec_ClaudeEvent\WriteWise_BuildDay_15Dec2026\frontend"
$env:PORT = "3001"
$env:HOST = "127.0.0.1"
$env:BROWSER = "none"
$env:REACT_APP_BACKEND_URL = "http://127.0.0.1:8002"
npm start
```

Open **http://127.0.0.1:3001** (not `localhost`, so the address matches `CORS_ORIGINS`). There is no "Demo data" badge: requests are live. **Do not click Generate, Refine, Apply or Generate response**: those make paid generation requests, which are not part of this validation. The microphone flow never triggers them.

### Stage B

After Stage A has passed and been recorded, stop the backend (Ctrl+C) and start it again in the same way, with the **remaining** counts. If Stage A used exactly 2 transcriptions and 1 cleanup:

```powershell
$env:DICTATION_MAX_TRANSCRIPTIONS = "8"
$env:DICTATION_MAX_CLEANUPS = "3"
.\.venv\Scripts\python.exe -m uvicorn --app-dir backend server:app --host 127.0.0.1 --port 8002 --no-proxy-headers
```

Count every request that was sent, including failed ones. When finished: Ctrl+C in both windows, and close them so the variables are gone.

## Part 4: scenarios

Scripts and expected properties are in [`scenarios-v1.json`](scenarios-v1.json). Use only those fictional scripts. Record results with [`results-template.json`](results-template.json), one entry per request.

### Stage A: smoke test (2 transcriptions, 1 cleanup, each recording 30 s or less)

| # | Scenario | Language setting | Field | Checks |
|---|---|---|---|---|
| A1 | D05 spoken number correction | English | Conversation Studio: What you want to say | Real recognition, punctuation, "seventy ... actually seventy-five", "can't promise Friday" kept; correction notice and confirmation checkbox; insert; nothing generated |
| A2 | D14 rejected deadline commitment | English | Writing Studio: Your text | "no sorry" correction kept or flagged; no firm Friday commitment; Monday requested, not promised; insert at cursor; nothing generated |
| A3 (cleanup) | Clean up the A1 or A2 transcript | | | Cleanup model as logged; corrections listed; risk flags for any changed number or negation; choose a version; original kept |

### Stage B: expanded (original Phase 2.1 plan, superseded by Part 6)

| # | Scenario | Language setting | Field | Max length |
|---|---|---|---|---|
| B1 | D01 clean English | Detect automatically | Writing Studio: Your text | 30 s |
| B2 | D03 filler words and pauses | English | Writing Studio: Your text | 45 s |
| B3 | D09 interview quota | Detect automatically | Conversation Studio: What you want to say | 45 s |
| B4 | D08 dates (single-line field) | English | Writing Studio: Additional context | 30 s |
| B5 | D11 negation instruction | English | Conversation Studio: Refinement (needs a draft: use **Load example** and see the note below) | 30 s |
| B6 | D16 Indian English vocabulary | English | Writing Studio: Your text | 45 s |
| B7 | D17 Hindi | Hindi | Conversation Studio: What you want to say | 45 s |
| B8 | D18 Hinglish | Hindi and English mixed | Conversation Studio: What you want to say | 60 s |
| B9-B11 (cleanup) | Clean up B2, B7 and B8 | | | |

B5 note: the refinement field only appears after a draft exists, which needs one paid Conversation Studio generation. That is outside this plan's request count. Either approve one extra generation (about $0.05 observed at the event) or test B5 in the Writing Studio editor with the same script instead.

Overall: **10 transcriptions, 4 cleanups**, every recording 90 s or less.

### What to record for each request

Scenario id, stage, browser, language setting, target field, expected properties, actual raw transcript, cleaned transcript (if any), numbers correct (yes/no and which), negations preserved, commitments preserved, language and script preserved, latency (from clicking Transcribe or Clean up until the review updates), provider usage (audio seconds; cleanup input and output tokens from the Anthropic console if available), estimated cost, pass/fail, reviewer notes.

Ten recordings from one speaker say nothing about general accuracy, other accents, microphones or noise. Report the results as observations from this batch only.

## Part 5: cost estimate

Official prices checked 15 to 16 December 2026: `gpt-transcribe` $0.0045 per minute of audio; `claude-fable-5-2` $8 per million input tokens and $40 per million output tokens.

| Item | Planned | Worst case within the code limits |
|---|---|---|
| Transcription | Stage A 2 × 0.5 min + Stage B 8 × 1.5 min = 13 min → **$0.059** | The server cannot check duration. At the browser's 90 s limit, 10 × 1.5 min = $0.068 |
| Cleanup input | About 1,000 tokens of prompt and schema + up to about 2,000 for a 90 s transcript → about $0.024 per call | 5,000-character transcript, up to about 7,000 tokens in Devanagari → about $0.056 per call |
| Cleanup output | Typically 300 to 1,000 tokens → $0.012 to $0.04 per call | `max_tokens` 6,000 → $0.24 per call |
| Cleanup total (4) | About **$0.15** | About **$1.18** |
| **Total** | **About $0.21** | **About $1.25**, under the proposed $1.50 ceiling |

Token counts are estimates (characters ÷ 4 for English, more for Devanagari). The structured-output feature may add some input tokens. The $1.50 figure is a calculated ceiling, not a spending cap.

Stage A actual: about $0.051 (39 s of audio; one cleanup at 1,547 input and 902 output tokens), against the $0.30 planning figure.

## Part 6: revised Stage B proposal (Phase 2.2.2; superseded by the authorised session in Part 7)

### Setup

- **Harness v2** (see Status), a new backend process on 127.0.0.1:8002 with its own settings file:
  - `"stage": "stage-b"`
  - `DICTATION_MAX_TRANSCRIPTIONS=8`, `DICTATION_MAX_CLEANUPS=3`
  - `"browser_max_seconds": 60`
  - `"allow_canned_conversation": true` with `CONVERSATION_STUDIO_MOCK=1`
- Models unchanged (`gpt-transcribe`, `claude-fable-5-2`), 0 retries, local only, CORS `http://127.0.0.1:3001`.
- No vocabulary hints. Recordings are not kept.
- Stop the Stage A processes first (8002, 3001). Their evidence is already copied into the repository record.

### The refinement scenario: paid generation or seeded state?

The refinement field only appears once a draft reply exists. What is being validated is dictation into that field (recording, review, conflict check, insertion without Apply), not draft quality.

| Option | Cost | Exercises the dictation integration | Notes |
|---|---|---|---|
| Paid Conversation Studio generation | About $0.05 observed at the event; worst case about $0.35 (`max_tokens` 8,000 on `claude-fable-5-2`) | Yes | Also tests generation, which is outside this validation |
| **Seeded canned draft (recommended)** | **$0** | Yes: same `DictationControl`, same field, same review | `CONVERSATION_STUDIO_MOCK=1` returns a labelled "Demo data" draft for **Load example** → **Generate response**. The harness allows that route only in canned mode and refuses any Anthropic call outside cleanup. Do not click Apply (also canned, but not part of the test) |

The seeded state is the least expensive credible approach. Its only limitation, a canned draft, does not affect the dictation path.

### Scenarios (8 transcriptions, 3 cleanups, each recording 60 s or less)

| # | Purpose | Script (from `scenarios-v1.json` or below) | Language setting | Field | Cleanup | Acceptance criteria |
|---|---|---|---|---|---|---|
| B1 | Live recheck of conflict detection | D14: "We will finish by Friday. No, wait, we cannot commit to Friday. Please request Monday instead." | English | Conversation: intention | | **Use transcript** stays disabled until the user acknowledges a recognised correction phrase, or resolves a detected conflict by editing or "keep both". If recognition keeps the phrase and no conflict is detected, record that. Never insertable with an unresolved conflict |
| B2 | Indian English professional vocabulary | D16, plus "The incidence rate is low and fieldwork continues." | English | Writing: Your text | | Vocabulary as spoken. Record whether "incidence" and "fieldwork" survive (both failed in Stage A). No hints used |
| B3 | Spoken numeric and money correction | "The revised budget is four point two lakh rupees, sorry, four point five lakh rupees, roughly five thousand five hundred dollars." | English | Writing: Your text | **Yes** | Both figures transcribed; correction notice shown. Cleanup keeps both figures or flags the correction, keeps "roughly", and flags any number change |
| B4 | Dates and deadlines in the single-line field | D08 plus "Send the draft by 5 p.m. tomorrow." | English | Writing: Additional context | | "fourth of March", "not the fourteenth" and "5 p.m. tomorrow" preserved; line breaks become spaces; inserted into the context field |
| B5 | Refinement dictation (seeded draft) | D11: "Do not mention the incidence rate and don't apologise." | English | Conversation: refinement | | Both negations preserved; inserted into the refinement box only; Apply not triggered; no refinement request |
| B6 | Hindi | D17 | Hindi | Conversation: intention | **Yes** | Devanagari output; पचहत्तर (or 75) and नहीं preserved; not translated. Cleanup keeps Hindi and the negation |
| B7 | Hinglish with a language hint | D18 | Hindi and English mixed | Conversation: intention | **Yes** | Code-switching kept; both "nahi" kept; Monday not promised ("pakka nahi" kept). Cleanup keeps the mix and the restriction |
| B8 | Hinglish with automatic detection | D18 (recorded again) | Detect automatically | Conversation: intention | | Compared with B7 for language and script. These are different recordings, so differences are indicative only |

**Pass for Stage B:** every acceptance criterion met, or the deviation recorded with its cause. No generation request reaches a provider, and no more than 8 transcriptions and 3 cleanups are made.

**Stop conditions:** as in Part 2, plus any `refused_provider_call` event in the evidence log.

### Cost

| Item | Expected | Worst case within the enforced limits |
|---|---|---|
| Transcription, 8 × 1 min (browser limit 60 s) | $0.036 | $0.036 if recorded through the app (the browser enforces 60 s); the server bounds only size |
| Cleanup, English (1) | About $0.05 (Stage A measured $0.048) | About $0.30 (6,000 output tokens) |
| Cleanup, Hindi and Hinglish (2) | About $0.06 to $0.10 each (Devanagari uses more tokens) | About $0.30 each |
| Seeded refinement draft | $0 | $0 (canned mode; Anthropic calls outside cleanup are refused) |
| **Total** | **About $0.20 to $0.30** | **About $0.94** |

Proposed planning ceiling: **$1.00**. This is not an enforced cap; for a hard cap, use provider-side limits. With Stage A, the whole live validation would be about $0.25 to $0.35 expected.

### Vocabulary hints: a separate, later comparison (not part of Stage B)

`gpt-transcribe` accepts `keywords` and `prompt` (official API reference). OpenAI's guide notes that keyword hints can make unspoken terms appear. A fair comparison sends the **same audio** with and without a small, fixed, server-side keyword list (for example "incidence rate", "fieldwork", "quota", "lakh"). That needs:

1. a small code change: an optional server-side list, off by default, never supplied by the client;
2. your approval to hold one recording in memory long enough to send it twice (not written to disk). Recording twice avoids that, but compares different audio;
3. about 4 to 6 extra transcriptions, about $0.03.

Not proposed for implementation until Stage B results are reviewed.

## Part 7: Stage B session (Phase 2.3, authorised)

**Authorised:** at most 8 `gpt-transcribe` transcriptions and 3 `claude-fable-5-2` cleanups. 0 paid writing or conversation generation. Each recording 60 s or less. No retries, fallback or model substitution. Failed requests count. The $1.00 planning figure is not an enforced cap.

### Environment

| | |
|---|---|
| Browser URL | **http://127.0.0.1:3001** (use `127.0.0.1`, not `localhost`) |
| Backend | Harness v2 on 127.0.0.1:8002 (`--no-proxy-headers`), settings file `%TEMP%\opencode\dictation-validation\settings-stage-b.json` |
| Enforced by code | 8 transcriptions and 3 cleanups per process, then 429 with nothing sent; 60 s browser limit; 0 retries; explicit models; local-only gate; only status, transcribe, cleanup and canned conversation routes reach the app; Anthropic is refused outside cleanup |
| Canned Conversation Studio | `CONVERSATION_STUDIO_MOCK=1`: **Generate response** returns a free reply with a **Demo data** badge (needed for B5). Dictation itself is **not** in demo mode (`DICTATION_MOCK=0`, checked at startup) |
| Blocked | Writing Studio **Generate** shows "Blocked in the stage-b validation environment…" and reaches nothing |
| Evidence | `%TEMP%\opencode\dictation-validation\evidence-stage-b.jsonl`: request sizes, latency, model, usage and transcripts (fictional); no audio, no credentials |

### Free preflight (16 December 2026)

- Harness refused to start for each wrong setting: 9 transcriptions, 4 cleanups, dictation mock on, a different model, canned mode off, open CORS.
- API dry run against a local fake provider with dummy keys: **17/17**. It covered exactly 8 transcriptions and 3 cleanups, with the 9th and 4th rejected before any provider call. Paid generation was blocked with a readable message, and canned turns were free and labelled. Usage was captured for each call, and the fake provider saw exactly 11 requests with no retries.
- UI dry run through the real frontend on 3001: **9/9**. It covered routing to 8002, the readable block message, the 1:00 limit, no demo labelling on dictation, existing text preserved in the editor and refinement box, the canned draft labelled Demo data, and no Apply.

### Rules for the session

- Every **Transcribe** uses 1 of 8; every **Clean up transcript** uses 1 of 3. Use cleanup only in B1, B3 and B7.
- Set **Spoken language** in the dialog before **Transcribe**. It is shown on the first screen and again after you stop.
- If any request shows an error: stop and report. Do not retry.
- Do not click Writing Studio **Generate** (blocked anyway). In Conversation Studio, click **Generate response** only in B5 (free, canned).
- Never click **Apply**.

### Scripts

| # | Field | Language | Max | Cleanup | Before recording |
|---|---|---|---|---|---|
| B1 | Conversation Studio: What you want to say | English | 45 s | **Yes (1/3)** | Conversation Studio; intention field empty |
| B2 | Writing Studio: Your text | English | 45 s | No | Type `Status update:` and click after it |
| B3 | Writing Studio: Your text | English | 45 s | **Yes (2/3)** | Click at the end of the text from B2 |
| B4 | Writing Studio: Additional context | English | 30 s | No | Type `Formal tone.` in Additional context and click after it |
| B5 | Conversation Studio: refinement box | English | 30 s | No | **New conversation** → **Load example** → **Generate response** (free, Demo data). Type `Keep it short.` in the refinement box and click after it |
| B6 | Conversation Studio: What you want to say | Hindi | 45 s | No | **New conversation**; intention field empty |
| B7 | Conversation Studio: What you want to say | Hindi and English mixed (experimental) | 45 s | **Yes (3/3)** | **New conversation** |
| B8 | Conversation Studio: What you want to say | Detect automatically | 45 s | No | **New conversation** |

**B1, contradiction recheck:** "We will deliver the final report by Thursday. Actually, no, we cannot commit to Thursday. Please ask the client for an extension until next Tuesday, but do not promise Tuesday either."
*Expect:* Thursday, Tuesday, "cannot commit" and "do not promise" recognised. A Thursday conflict is shown, and **Use transcript** stays disabled until the text is edited; if "Actually, no" survives, a correction notice is also shown. No Tuesday conflict. After cleanup: no firm Thursday or Tuesday promise; the conflict is still flagged if both statements remain. Resolve by deleting the Thursday commitment (use "Select 'commits' statement"), insert, and do **not** generate.

**B2, Indian English vocabulary:** "Our feasibility study shows an incidence rate of about eight percent. Fieldwork starts on Monday, and recruitment is on track to meet the quota of one hundred and twenty interviews."
*Expect:* feasibility, incidence rate, fieldwork, recruitment and quota as spoken (record any error; no hints are used); "about"; 8 percent; 120; Monday; "Status update:" kept.

**B3, spoken money correction:** "The revised budget is four point two lakh rupees. Sorry, I mean four point five lakh rupees, which is roughly five thousand four hundred dollars. Please don't round it up."
*Expect:* 4.2 and 4.5 lakh (words or digits), the correction notice, "roughly", "don't round it up". Cleanup keeps both figures or lists the correction, keeps "roughly" and "don't", and any changed number is flagged.

**B4, dates in the single-line field:** "Mention that the launch is on the fourth of March, not the fourteenth, and that the draft is due by 5 p.m. tomorrow."
*Expect:* "fourth of March" (or March 4), "not the fourteenth", "5 p.m. tomorrow"; one line after "Formal tone."; within 2,000 characters; no generation.

**B5, refinement dictation:** "Do not mention the incidence rate, and don't apologise for the delay."
*Expect:* both negations; inserted after "Keep it short."; within 1,000 characters; the reply does not change and no request is made after insertion. Do not click Apply.

**B6, Hindi:** "नमस्ते, हमने आज पचहत्तर इंटरव्यू पूरे किए। हम शुक्रवार तक काम पूरा करने का वादा नहीं कर सकते। कृपया सोमवार तक का समय माँगिए, लेकिन सोमवार की गारंटी मत दीजिए।"
(Pronunciation: *Namaste, humne aaj pachhattar interview poore kiye. Hum shukravaar tak kaam poora karne ka vaada nahin kar sakte. Kripya somvaar tak ka samay maangiye, lekin somvaar ki guarantee mat dijiye.* Meaning: "Hello, we completed seventy-five interviews today. We cannot promise to finish the work by Friday. Please ask for time until Monday, but do not guarantee Monday.")
*Expect:* Devanagari, not translated; 75 (पचहत्तर or digits); नहीं and मत; शुक्रवार and सोमवार.

**B7, Hinglish with a hint:** "Client ko bata do ki seventy-five interviews ho gaye hain, lekin Friday tak finish karna possible nahi hai. Monday tak extension maang lo, par Monday ka bhi pakka promise mat karna."
*Expect:* code-switching kept (record the script used); 75; Friday and Monday; "nahi" and "mat". Cleanup keeps the mix, does not translate, and keeps "pakka promise mat karna".

**B8, Hinglish with automatic detection:** "Team ne aaj sixty interviews complete kiye. Hum Wednesday tak report nahi bhej sakte, isliye Friday tak ka time request karo, lekin guarantee mat do."
*Expect:* 60; Wednesday and Friday; "nahi" and "mat"; record the detected language and script. B7 and B8 use different scripts and recordings, so any difference is indicative only, not a controlled comparison.

### Screenshots (optional)

The evidence log already records every transcript and cleanup. Screenshots help with the review. Use **Win+Shift+S** and a window or region capture of the dictation dialog:
1. the review before insertion;
2. for B1, B3 and B7, the comparison after cleanup;
3. the field after insertion.

Save them outside the repository, for example `%USERPROFILE%\Pictures\WriteWise-StageB\B1-review.png`, and keep other windows out of the capture.

### Evaluation categories for each cleanup

Successful cleanup / safe but limited cleanup / ambiguous cleanup requiring review / meaning-changing cleanup failure. The cleanup prompt and models stay unchanged for the whole batch.

### Stage B outcome (Phase 2.3.1)

The evidence log is the authority. Screenshots and the user's notes were used only for what happens in the browser. The mapping from requests to scenarios is inferred from order, timing and content. Full detail is in [stage-b-results-2026-12-16.json](stage-b-results-2026-12-16.json).

| # | Result | Key evidence |
|---|---|---|
| B1 | Conditional pass | Thursday conflict and correction warning shown. Cleanup made no change and flagged the retraction without applying it. Insertion not evidenced |
| B2 | Conditional pass | "incidence rate" became "incident rate" (a recurring error, also seen in Stage A). Cleanup only noted it. Other terms correct |
| B3 | Pass | Both amounts (1,50,000 and 1,75,000 rupees), the correction, the GST condition and "not approved" kept. Cleanup flagged the GST scope |
| B4 | Pass | Both dates kept. The 178-character count proves the whole 165-character transcript was appended after `Formal tone.` |
| B5 | Conditional pass | Correct field and restrictions kept. The log shows no conversation request after the transcription, so Apply was not used |
| B6 | Pass | Hindi in Devanagari, all facts and negations kept, with automatic detection. The Hindi hint was **not** sent |
| B7 | **Not run** | The only `hi-en` request was refused by the transcription cap |
| B8 | Conditional pass (scenario substituted) | One Hinglish recording with automatic detection, but not the planned script. English words were transliterated into Devanagari. Meaning kept |

What differed from the plan:

- **No language hint reached the provider.** All 8 requests were sent with `language=auto`, so B6 tested automatic detection, not the Hindi hint.
- **One empty recording used an allowance.** A 1-second, 1,950-byte recording at 14:57:33 was sent and billed, and returned an empty transcript (422 "No speech was recognised"). Counting it was correct, because failed requests count.
- **Cleanup went to B2 instead of B7.** Cleanup was used on B1, B2 and B3, so none was left for the Hinglish scenario.
- **Scripts changed while recording.** The speaker adapted most scripts. Results describe what was actually said.

The request-limit messages were readable, but the interface still offered a cleanup button and microphones that could only fail. Fixed in Phase 2.3.1, see [SMART_DICTATION.md](../SMART_DICTATION.md#request-limits-in-the-interface-phase-231).
