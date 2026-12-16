import { Check, X } from "lucide-react";
import { undecided } from "@/lib/dictation/corrections";

const CATEGORY_LABELS = {
  number: "Number", date: "Date or time", negation: "Yes or no", commitment: "Promise", condition: "Condition",
  name: "Name", term: "Term", filler: "Filler words", wording: "Wording",
};

const STATUS_LABELS = {
  pending: "Not decided. Your words stay as they are.",
  accepted: "Accepted",
  rejected: "Rejected. Your words stay as they are.",
  stale: "You edited this part, so this can no longer be applied. Change the text directly.",
};

/**
 * Changes that could alter the meaning, decided one at a time. There is no "accept all" on purpose.
 * Either decision can be reversed; both happen in the browser, with no AI request.
 */
export default function SuggestedCorrections({ items, disabled, onDecide }) {
  if (!items.length) return null;
  const open = undecided(items);
  return (
    <section className="dictation-suggestions" aria-labelledby="dictation-suggestions-title" data-testid="dictation-suggestions">
      <h4 className="dictation-label" id="dictation-suggestions-title">
        Suggested corrections ({open ? `${open} of ${items.length} to decide` : "all decided"})
      </h4>
      <p className="dictation-hint">The AI suggests these. Nothing changes until you accept it.</p>
      <ul className="dictation-suggestion-list">
        {items.map((item) => {
          const stale = item.status === "stale";
          return (
            <li key={item.id} className={`dictation-suggestion is-${item.status}`} data-testid="dictation-suggestion" data-status={item.status}>
              <p className="dictation-suggestion-change">
                <span className="dictation-sr-only">Change</span> <span className="dictation-suggestion-from">{item.before}</span>{" "}
                <span aria-hidden="true">→</span><span className="dictation-sr-only">to</span>{" "}
                <strong className="dictation-suggestion-to">{item.proposed}</strong>
              </p>
              <p className="dictation-hint">
                <span className="dictation-suggestion-tag">{CATEGORY_LABELS[item.category] || CATEGORY_LABELS.wording}</span>{" "}
                {item.reason}
              </p>
              {item.alsoRemoves.length > 0 && !stale && (
                <p className="dictation-suggestion-loss" data-testid="dictation-also-removes">
                  Also removes: {item.alsoRemoves.map((word) => `"${word}"`).join(", ")}. Accept only if that is meant.
                </p>
              )}
              <div className="dictation-suggestion-foot">
                {!stale && (
                  <div className="dictation-suggestion-actions" role="group" aria-label={`Change "${item.before}" to "${item.proposed}"?`}>
                    {[["accepted", "Accept", Check], ["rejected", "Reject", X]].map(([status, text, Icon]) => (
                      <button
                        key={status}
                        type="button"
                        className="dictation-suggestion-btn"
                        aria-pressed={item.status === status}
                        // Pressing the chosen one again makes the suggestion undecided.
                        onClick={() => onDecide(item.id, item.status === status ? "pending" : status)}
                        disabled={disabled}
                        data-testid={status === "accepted" ? "dictation-accept" : "dictation-reject"}
                      >
                        <Icon size={14} strokeWidth={2} aria-hidden="true" />
                        {text}
                      </button>
                    ))}
                  </div>
                )}
                <span className="dictation-suggestion-status" data-testid="dictation-suggestion-status">{STATUS_LABELS[item.status]}</span>
              </div>
            </li>
          );
        })}
      </ul>
    </section>
  );
}
