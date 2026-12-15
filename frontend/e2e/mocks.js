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
  ledger_changes: [{ action: "added", kind: "constraint", before: "", after: "Keep the reply short" }],
  warnings: [],
  suggestions: ["Make it more diplomatic"],
};

const generateResult = {
  output: "Thank you for the update. I have corrected the grammar in your draft.",
  variations: null,
  detected_mode: null,
  why_good_fit: null,
  evaluation: { clarity: 9, professionalism: 8, personalization: null, suggestion: "Add a clear next step." },
  secrets_redacted: null,
};

module.exports = { INITIAL_REPLY, SHORT_REPLY, conversationInitial, conversationRefined, generateResult };
