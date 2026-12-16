// Synthetic API responses with the same shape as the backend's. No real conversation data.

const INITIAL_REPLY =
  "Thank you for checking in.\n\nWe completed 70 interviews today. I am not able to confirm the remaining " +
  "interviews by Friday.\n\nWould it be possible to extend the deadline to Monday?\n\nBest regards,";

const SHORT_REPLY =
  "Thanks for checking in. We completed 70 interviews today, so I cannot confirm Friday. " +
  "Could we extend to Monday?";

const conversationInitial = {
  turn_type: "initial",
  understanding: {
    summary: "The sender wants confirmation that the remaining interviews will be done by Friday.",
    sender_concerns: ["Fieldwork is slower than planned"],
    requested_actions: ["Confirm completion by Friday"],
    deadlines: ["Friday, set by the sender"],
    uncertainties: ["Whether Monday is acceptable"],
  },
  reply: INITIAL_REPLY,
  commentary: "Reports progress, declines Friday and asks for Monday.",
  clarifying_question: null,
  facts: [
    { text: "We completed 70 interviews today", source: "user" },
    { text: "The sender asked for completion by Friday", source: "sender" },
  ],
  constraints: ["Do not commit to Friday", "Request an extension until Monday"],
  constraint_kinds: ["content", "content"],
  ledger_changes: [],
  warnings: [{ message: "The sender may ask for a firm Monday commitment.", source: "model" }],
  suggestions: ["Make it shorter"],
  secrets_redacted: null,
  mock: false,
};

const conversationRefined = {
  ...conversationInitial,
  turn_type: "refinement",
  understanding: null,
  reply: SHORT_REPLY,
  commentary: "Shortened the reply.",
  constraints: [...conversationInitial.constraints, "Keep the reply short"],
  constraint_kinds: ["content", "content", "length"],
  ledger_changes: [{ action: "added", kind: "constraint", before: "", after: "Keep the reply short" }],
  warnings: [],
  suggestions: ["Make it more diplomatic"],
};

// "Actually, provide a detailed explanation" after "Make it shorter": the server replaced the preference.
const conversationOverridden = {
  ...conversationRefined,
  reply: INITIAL_REPLY,
  commentary: "Expanded the reply, as you asked.",
  constraints: [...conversationInitial.constraints, "Give a detailed reply"],
  ledger_changes: [{
    action: "updated", kind: "constraint", before: "Keep the reply short", after: "Give a detailed reply",
  }],
};

// A style change that made a short reply longer: the server adds a note and leaves the reply alone.
const conversationGrew = {
  ...conversationRefined,
  reply: `${SHORT_REPLY} We would be very grateful for your patience and understanding.`,
  constraints: [...conversationRefined.constraints, "Use a diplomatic tone"],
  constraint_kinds: [...conversationRefined.constraint_kinds, "tone"],
  ledger_changes: [{ action: "added", kind: "constraint", before: "", after: "Use a diplomatic tone" }],
  warnings: [{
    message: "You asked to keep the reply short, and it has grown from 20 to 30 words. Nothing was cut. " +
      "Ask for a shorter version if this is too long.",
    source: "check",
  }],
};

const generateResult = {
  output: "Thank you for the update. I have corrected the grammar in your draft.",
  variations: null,
  detected_mode: null,
  why_good_fit: null,
  evaluation: { clarity: 9, professionalism: 8, personalization: null, suggestion: "Add a clear next step." },
  secrets_redacted: null,
};

// ---------- Smart Dictation (synthetic text, except the recorded Stage A live results) ----------

// Recorded live results from Stage A (16 Dec 2026), unchanged. Replaying them calls no AI service.
const stageALive = require("./stage-a-live.json");

const dictationStatus = {
  available: true,
  cleanup_available: true,
  mock: false,
  max_audio_bytes: 3000000,
  max_seconds: 90,
  max_transcript_chars: 5000,
  languages: ["auto", "en", "hi", "hi-en"],
};

const TRANSCRIPTS = {
  correction: "Um we completed seventy interviews actually seventy-five today and we can't promise Friday.",
  ambiguous: "We will finish by Friday, no sorry, we cannot promise Friday. Please request Monday instead.",
  refinement: "Make it shorter and do not mention the incidence rate.",
  hindi: "हमने आज पचहत्तर इंटरव्यू पूरे किए, लेकिन हम शुक्रवार का वादा नहीं कर सकते।",
  hinglish: "Humne aaj seventy-five interviews complete kiye, lekin Friday ka promise nahi kar sakte.",
  // Returned by gpt-transcribe in the Stage A live test (16 Dec 2026); "No, wait" came back as "I know it".
  stageA2: stageALive.transcription.response.transcript,
  // 1,150 characters: over the 1,000-character refinement limit and fine for the 12,000-character editor.
  long: "We need to keep the reply short. ".repeat(35).trim(),
};

const cleanupResult = {
  cleaned_transcript: "We completed seventy, actually seventy-five, interviews today and we can't promise Friday.",
  review_notes: ["Check the number of interviews before using this."],
  possible_corrections: [{
    original: "seventy interviews actually seventy-five",
    proposed: "seventy-five interviews",
    reason: "The speaker appears to correct the number.",
  }],
  risk_flags: [],
  secrets_redacted: null,
  mock: false,
};

const cleanupRisky = {
  ...cleanupResult,
  cleaned_transcript: "We completed 75 interviews today and we promise Friday.",
  risk_flags: [
    { kind: "numbers", message: "Numbers differ between the versions. Only in the original: \"five\", \"seventy\", \"seventy\". Only in the cleaned version: \"75\"." },
    { kind: "negation", message: "Negative words (not, no, never...) differ. Only in the original: \"can't\", \"not\". Only in the cleaned version: none." },
  ],
};

const cleanupAmbiguous = {
  cleaned_transcript: "We will finish by Friday, no sorry, we cannot promise Friday. Please request Monday instead.",
  review_notes: ["The speaker withdrew a Friday commitment. Check which version you mean."],
  possible_corrections: [{
    original: "We will finish by Friday, no sorry, we cannot promise Friday",
    proposed: "We cannot promise Friday",
    reason: "Ambiguous: kept as spoken so you can decide.",
  }],
  risk_flags: [],
  secrets_redacted: null,
  mock: false,
};

module.exports = {
  INITIAL_REPLY, SHORT_REPLY, conversationInitial, conversationRefined, conversationOverridden, conversationGrew,
  generateResult,
  dictationStatus, TRANSCRIPTS, cleanupResult, cleanupRisky, cleanupAmbiguous, stageALive,
};
