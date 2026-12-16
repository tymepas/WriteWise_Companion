# Smart Dictation: integration notes (Phase 1, superseded)

> **Superseded by [SMART_DICTATION.md](SMART_DICTATION.md).** These are the preparation notes written during the Phase 1 UI work, before anything was built. Smart Dictation was implemented in Phase 2 as a record-and-transcribe feature using `MediaRecorder` and OpenAI `gpt-transcribe` on the server, not browser speech recognition. Corrections to these notes:
>
> - **Input length (risk 1): do not clip.** Dictated text is never truncated. If it does not fit, the full transcript stays in review with the exact overage, and insertion is disabled until the user shortens it.
> - **Engine:** the `useDictation({ lang, onFinal })` hook with interim text was not built. Recording happens in `RecordingSession` (`src/lib/dictation/recorder.js`); there is no interim text, because transcription happens after the recording stops.
> - **Privacy (risk 3):** audio goes to OpenAI's transcription API when the user chooses Transcribe, not to a browser vendor's speech service.
> - **Session ownership:** implemented as described, in `DictationProvider`. The header status chip was not changed.
>
> The original notes follow unchanged.

Preparation notes from the post-hackathon UI work. Nothing here is implemented. There are no microphone controls in the interface, no speech dependencies, and no transcription or clean-up endpoints.

## Target fields

| Field | Component | Element | Limit | Notes |
|---|---|---|---|---|
| What you want to say (intent) | `ConversationStudio.jsx` | `textarea#cs-intent` (`data-testid="cs-intent-input"`) | 2,000 | Main use case. Control goes in the label row's `.editor-meta`, before the `CharCount` |
| Refinement instruction | `ConversationStudio.jsx` | `textarea` (`cs-instruction-input`) in `.cs-refine-row` | 1,000 | Has no visible label row; the control goes in `.cs-refine-row` beside the Apply button. **Enter submits** (`handleInstructionKey`), so dictation must never press Enter or submit |
| Writing Studio main input | `App.js` | shadcn `Textarea#main-input` | 12,000 | Control goes in `.editor-meta`, which already holds `CharCount` and Clear |
| Writing Studio additional context | `App.js` | shadcn `Input#context-input` | 2,000 | Single line. Control goes in `.editor-meta` around its `CharCount` |

The received message (8,000 characters) is usually pasted and is a low priority.

**Space reserved (post-hackathon UI work):**
- `.field-label-row` has `min-height: 28px`, so a 28px icon button in `.editor-meta` will not change the field's height or move the editor.
- The three label-row fields above already wrap their counter in `.editor-meta`.
- No control is rendered yet.

## Suggested component boundaries

- **`useDictation({ lang, onFinal })` hook** (in `src/lib/dictation/`) owns the speech engine, permission state, interim and final text, and stopping. Engines sit behind one interface: browser speech recognition first, with a server or on-device engine possible later.
- **`<DictationControl>`** is a labelled toggle button. It uses `aria-pressed`, shows a visible "Listening" state and announces it through a polite live region. It sits in each field's label row, next to `CharCount`.
- **Review step.** Recognised text goes into an editable review area. The user inserts it at the cursor; it is never applied or submitted automatically.
- **Session ownership.** `App.js` already owns `studio`. Dictation must stop when:
  - the studio changes (both studios stay mounted, so the microphone could otherwise keep running in the hidden one);
  - the tab is hidden, a request starts, or the field becomes disabled.
  The header status chip (`ai-status`) can show "Listening".

## Risks recorded in Phase 0

1. **Input length.** The fields rely on `maxLength`, which only limits typing and pasting. Text inserted from code is not limited by it. Dictated text must be clipped to the field limit with a visible warning, as `warnIfPasteTooLong` does for paste. Otherwise the backend rejects the request with a 400.
2. **Spoken self-correction.** Conversation Studio treats the user's own words as authorization: the commitment checks accept a promise the user's text supports, and the ledger records user facts. Take a raw transcript such as "we can finish by Friday, no wait, we can't". Left uncorrected, "Friday" would count as something the user said. Corrections must be resolved and confirmed by the user before the text becomes the intent or an instruction.
3. **Privacy.** Browser speech recognition in Chromium sends audio to the browser vendor's service. That third party must be disclosed before first use. The application should store or log no audio.
4. **Tone.** Transcription produces words only. Linguistic tone (judged from the words) is already handled by the text models. Acoustic tone (voice, emotion) is out of scope, and the Anthropic text API does not accept audio.
