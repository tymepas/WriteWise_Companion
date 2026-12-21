# Speech recognition: proposal for a real evaluation

21 Dec 2026. **A proposal. Nothing was recorded, no audio exists, no transcription request was made, and the evaluation framework still refuses a live mode for speech.** A separate workstream from the three text batches of [Stage 6B](stage-6b-preparation.md); it needs its own decisions and its own authorisation. It refines the outline in [EVALUATION_PROTOCOL.md](../EVALUATION_PROTOCOL.md#plan-for-real-speech-separate-not-approved).

## Why it is separate

Every cleanup result so far starts from typed transcripts. They say what the application does with recognised words, and nothing about whether the words were recognised. The only speech evidence is ten transcriptions by one speaker on one microphone, with the audio not kept. An error in recognition ("fifteen" for "fifty", a lost "not") reaches the user before any safeguard of the application can see it: the application protects the recognised words, not the spoken ones.

## Question

How often does the transcription model (`gpt-transcribe`, unchanged) lose or change a word that carries meaning, per language, in conditions the product's users would be in?

## Design

| | Proposal |
|---|---|
| Languages, reported apart, never averaged | **1. English first** (Indian English and one other accent where a speaker is available). **2. Hindi** (Devanagari reference). **3. Hinglish** (mixed within a sentence). Subsets 2 and 3 are run and reported after the English result has been read |
| Speakers | more than one consenting adult where feasible: aim for 4 to 5, at least 2. One speaker is reported as one voice, not as a rate |
| Material | scripted, invented texts written for the purpose; nobody's real messages. Each clip 15 to 30 seconds, inside the application's limits (90 seconds, 3 MB) |
| Content every subset must hold | names of people and places; numbers, including pairs that sound alike (15 and 50, 13 and 30); dates and weekdays; times with and without "am" and "pm"; amounts with currencies (rupees, dollars, lakh, crore); **negation**; **conditions** ("only if", "unless", "as long as"); **spoken self-corrections** ("sorry", "I mean", "actually"); work vocabulary |
| Speaking speed | each speaker reads a part of the clips slowly, at their normal speed and fast |
| Background | quiet room; typical office or home noise; one harder condition (street or a running fan). Laptop microphone and a real phone microphone |
| Size | English: about 60 clips (for example 4 speakers, 15 clips each, spread over speed and noise). Hindi and Hinglish: about 30 clips each. A plan with exact clips is written before recording |

## Reference transcripts

- The script is the starting point. What was actually said is typed from the recording by one person and checked by a second; where the speaker departed from the script, the recording decides.
- Written rules before the first clip: how figures are written (digits or words), currencies, the script for Hindi (Devanagari) and one fixed spelling rule for Hindi in Latin letters, filler sounds, and that a self-correction is transcribed as spoken, both versions.
- References are stored with the recordings, outside the repository.

## Measures

| Measure | Definition |
|---|---|
| Word error rate (English) | substitutions, deletions and insertions over the words of the reference, after a normalisation fixed beforehand (case, punctuation, figure format) |
| Character error rate (Devanagari) | the same over characters |
| Hinglish | both, after the fixed spelling rule; and whether the language of each word was kept |
| **Critical-word error rate** | of all reference words marked critical before the run (figures, dates, times, amounts, names, negations, condition words, correction words): the share lost or changed. Reported per class with numerator and denominator |
| Meaning-changing clips | clips in which at least one critical word is wrong, of all clips |
| Self-corrections | both versions present in the transcript, of all spoken corrections |

Reported per language, speaker, speed, microphone and noise condition, with counts. A critical-word error is reported even when the word error rate is low: one wrong figure matters more than ten filler words.

What follows in the application (whether cleanup then offers the right correction, how often the stronger confirmation appears) can be measured on the resulting transcripts as typed text, in a cleanup batch of its own.

## Duration and cost (estimates, not a quotation)

| | Clips | Audio at about 25 seconds each | At $0.0045 per minute |
|---|---|---|---|
| English | 60 | about 25 minutes | about $0.11 |
| Hindi | 30 | about 13 minutes | about $0.06 |
| Hinglish | 30 | about 13 minutes | about $0.06 |
| Together | 120 | about 50 minutes | about $0.23 |

The price per minute was read again on OpenAI's pricing page on 21 Dec 2026: `gpt-transcribe`, transcription, an estimated $0.0045 per minute, not marked as deprecated, and named on the deprecations page as a replacement for older transcription models. It is the same figure as on 16 Dec; **confirm it again on the day.** A proposed ceiling of $0.50 for all three subsets leaves room for clips that have to be read again. People's time is the larger cost: about two hours of recording and four of typing and checking references.

## Decisions needed from the owner before anything is recorded

1. Who the speakers are; written consent that names the purpose, that the audio is sent to OpenAI for transcription, where it is kept and when it is deleted.
2. Where recordings and references are kept (outside the repository) and for how long.
3. Who types and who checks the references.
4. Whether the evaluation framework gets a live mode for transcription. It refuses one today; that is a change to the evaluation tooling with its own review, not to the application.
5. The exact clip plan, the normalisation rules and the list of critical words, fixed before the first request.
6. Whether Hindi and Hinglish are run at all before the English-first release, since no multilingual reliability is claimed.

## Not part of this proposal

A comparison of transcription models; streaming dictation; any change to the application. The transcription model stays as it is until a measurement says otherwise.
