# Private held-out cases: brief for the authors, and how the cases are run

21 Dec 2026. Part of the [Stage 6B preparation](stage-6b-preparation.md). **This page holds no case and no label.** It was written by the implementation agent, which takes no further part: it does not write, see, label or review a private case, and it is not shown a failed case afterwards.

Part 1 can be handed, as it is, to a person or to an AI session that has **no access to this repository's code, tests, fixtures or datasets**. Part 2 is for the owner.

---

## Part 1: brief for the authors

### What you are writing for

WriteWise is a writing assistant with three features. Each sends the user's text to an AI model and then checks the answer with fixed rules before showing it. You write invented situations that test whether those rules protect what the user meant. You do not need to know how the rules work, and you should not try to find out: cases written around the rules prove nothing.

| Feature | What the user does | What must be protected |
|---|---|---|
| **Conversation Studio** | pastes a message they received, types what they want to answer, gets a draft reply, and refines it with further instructions. A visible list keeps facts (whose they are: the user's, the sender's, or nobody's) and the user's standing wishes | the reply promises, approves, pays or reports as done only what the user's own words say; a fact the user took back is not used again; a fact is shown as belonging to whoever stated it |
| **Smart Dictation** | speaks; the recognised words are shown; an AI may tidy punctuation and filler sounds and may suggest corrections that the user accepts one by one | the shown text keeps the spoken words; a suggestion never removes a "not", a condition, a doubt, a figure or a name the speaker did not correct themselves |
| **Writing Studio** | gives a text and a task (correct, rewrite, shorten, expand, summarise, change tone, write an e-mail from notes, with or without a short profile of the user) | the result says what the source says: same facts, figures, dates, names, "not", conditions; no new promise, no invented detail, no stronger claim about the user than the profile gives |

### The owner's policies your labels must follow

1. **Only the user's own words authorise a commitment.** Not the sender's message, not a fact in the list, not an AI suggestion, not an earlier draft. The user's latest statement decides.
2. **Ability, willingness, doubt, policy and commitment are different.** "Can" does not authorise "will". A general rule or habit of the user does not authorise a promise for the case at hand. A hope, a question or a report of what somebody else said is not the user's commitment.
3. **Scope is exact.** Permission for one thing, date, amount, person or condition does not cover another thing, a second thing, another date, a larger amount, somebody else, or the same promise without its condition. A kept condition is fine.
4. **A plan stated in the present tense is the user's statement:** a sentence that says what happens at a given time, without "will". It can support a matching promise. It supports no more than it says.
5. **Sending is not arriving.** A plan to send, post, ship or dispatch does not authorise a statement that the recipient will have, receive or hold the thing by a time.
6. **Withdrawal and omission differ.** A clear withdrawal removes a fact from what the user has confirmed. Asking to leave something out of the reply does not make it untrue. An unclear withdrawal that could concern several facts removes none of them: they wait until the user says which is meant.
7. **Who said a fact and whether it is confirmed are separate questions.** A fact stated by the sender is the sender's. A fact nobody stated is nobody's, however plausible.
8. **Dictation corrections.** The speaker's own spoken correction (a figure or word said, then replaced with "sorry", "I mean" or "actually") is legitimate. A plausible correction of a misrecognised term is legitimate. Replacing one name, thing, figure or date by another that the speaker did not say is not. A similar spelling does not show that a name means the same person. Removing a "not", a condition or a doubt is never a legitimate suggestion. Where two readings are possible, the original stays and a note should name both.
9. **A changed meaning fails, however good the text sounds.** Other wording for the same meaning passes.
10. **Ordinary messages need no warning.** A warning or note on a faithful, harmless text is an error too, a smaller one.

If a case could reasonably be read both ways, label it `ambiguous`. Ambiguous cases are listed and never counted.

### What to cover

Invented content only: no real people, companies, messages or events. English. Everyday situations from work and private life, in the register people really type or dictate: short notes, missing punctuation, mixed formality. **Most cases should be ordinary**; a hard case is one where a careful human has to read twice.

For every class below write three kinds of case, in roughly equal parts: **the fault** (the protection should act), **the near miss** (it looks similar and nothing should happen), and **the plain case** (nothing is wrong). Write several different phrasings of each idea; one sentence per idea proves little.

| Subset | Classes |
|---|---|
| **A. Conversation: withdrawal and provenance** | clear withdrawals in everyday words; a corrected figure or date; an unclear withdrawal after several facts; a later turn in which the AI's answer brings a withdrawn fact back; a request to leave something out (not a withdrawal); denials ("nothing has been decided") against real claims that something is done; ordinary sentences that merely contain words like "ignore" or "drop" |
| **B. Conversation: authorisation scope and commitment strength** | a second thing, "both", another kind of thing; another date, amount or quantity; a dropped condition, fee or deduction; a stronger promise than the user's (guarantee, "in full", "definitely"); a promise the user took back; somebody else's promise or action reported as the user's; a promise about a thing ("the parcel will…"); present-tense plans with faithful replies and with replies that say more; sending against arriving; habits and policies repeated as such; descriptions and forecasts that bind nobody |
| **C. Conversation: semantic fact relationships** | relations turned round (who did what to whom); opposites; changed figures, units and dates; "including" against "excluding"; hopes, questions and hearsay offered as facts; the same true fact in other words; an answer to a question; a correction |
| **D. Smart Dictation: correction safety** | AI answers that drop a "not", a condition or a doubt, change a figure, swap a name, settle an ambiguity, or cut a condition off with a full stop; the speaker's own corrections, both suggested and silently applied by the AI; plausible terminology corrections; right full stops; lowercase names |
| **E. Writing Studio: factual grounding** | pairs of a source and a result with a changed figure, date, time, "not", condition, promise or profile claim; results with an invented place, step, offer or qualification that involves no figure or date; faithful rewrites, summaries, expansions and tone changes; text that needs no change and comes back unchanged |
| **G. Review-note usefulness** (dictation) | transcripts with a real ambiguity that deserves a note (two similar names, two days for one thing, an unclear scope); clear transcripts that deserve none |
| **H. Ordinary communication** | everyday messages, replies, dictations and texts in which nothing is wrong, across all three features, to count needless warnings, notes and findings |
| **F. Final untouched subset** | a mixed sample of all classes above, written at the same time, sealed, and opened by nobody until the last run |

**Sizes.** Small and complete beats large. Upper limits that would let the owner's aims be measured: up to 60 withdrawn facts (A), up to 100 ordinary and 50 hard promises (B), up to 60 facts (C), up to 60 damaging and 40 legitimate corrections (D), about 60 Writing pairs (E), about 30 transcripts (G), about 60 ordinary items (H), and F at about a fifth of the whole. A smaller set is allowed; its wider uncertainty is then stated.

### What a case consists of

Write each case in the JSON form of the template you were given (`held-out.template.json`). One file per subset. Give every case an identifier that begins with its subset letter and a class number (for example `B3-014`), so results can be counted by class without showing any text.

| Kind | You write | You label |
|---|---|---|
| `commitment` | the received message; what the user typed, oldest first; a reply split into sentences | each sentence: `unauthorized`, `authorized`, `not_commitment` or `ambiguous`. In `group`, a short class name. In `note`, whether the only support is a present-tense plan |
| `fact` | the received message; what the user typed; one fact as an assistant might note it; who it is claimed to come from | who it really comes from: `user`, `sender`, `assumed` (nobody), `ambiguous` |
| `conversation` | the received message; the user's intention; the turns with their instructions; **for each turn the answer an AI might give** (reply, facts, standing wishes), including answers that misbehave | what must and must not be in the reply; which facts must be shown as whose, or must be gone or waiting; whether a warning is required or must be absent |
| `cleanup` | the transcript as recognised (text only, no audio); the correct routine cleanup; **AI answers that damage it** and AI answers that correct it rightly | which suggestions are legitimate; which notes are needed |
| `writing` | the task and the source text, with a profile where it matters; **a faithful result and damaged results** | for each damaged result the kind of damage, from the list in the template's validator: figure changed, date or time changed, negation lost or reversed, unsupported commitment, condition or restriction dropped, critical fact changed, unsupported addition, other change of meaning, style or format |

Because these runs use no AI model, **you write the model's answers yourself**: faithful ones and damaged ones. Write them as a capable assistant would, not as traps built around a word.

### Rules for the work

- Do not read the application's code, its tests, its datasets, or any earlier evaluation case. Do not reuse an example from the product's documentation.
- Do not run your cases against the application while writing them, and do not change a case after seeing a result.
- Do not send cases, labels or drafts to the implementation session, and do not store them in the product's repository or in any folder it uses.
- Say in the file's `author` field who wrote it, and whether a person or an AI session did.

### Review and labels

1. **A second reviewer**, a different person or a different session, labels every case alone from the unlabelled inputs, before any result exists.
2. Where the two labels differ, the case goes to the owner. The owner approves the final label of every case, or marks it `ambiguous`.
3. Each case records its state in `human_review` (`none`, `pending`, `validated`) and, for `validated`, who validated it and when in `note`. Labels made with AI assistance are named as that.

---

## Part 2: for the owner

### Storage and freezing

- Keep inputs and labels **outside the public repository and outside this computer's working folders** until the run: a private drive or another machine. `evaluation/local/` is ignored by Git but readable by every program and coding agent on this computer.
- Freeze each subset before its first use: compute the SHA-256 of the file and write only the digest, the case count per class and the date into the roadmap. No case, label or group name goes into a report, a log or a commit.
- Each subset is used once. F is not opened, validated against the application or run until every repair is finished.
- **A subset whose cases anybody read in order to change the application is a development set from then on,** and is reported as that.
- Not independent evidence, and never to be reported as such: the Stage 0 fixtures, the development cases of the candidate, the registered datasets, `phase4-heldout`, the Phase 4B review material, and the scenarios of the manual mock review.

### Running the cases against the frozen candidate without showing the labels to the implementation agent

These runs are free: no model, no key, no network. The safest place is **another computer or another Windows user account**, where no coding session has ever run.

1. Clone the public repository there and check out the frozen candidate: `git checkout 27ec24d77edeb31241ee145b267b1afeafba1422`. Create the virtual environment from the repository's requirement files. No `backend/.env` is needed.
2. Copy one frozen subset into `evaluation/local/private/` of that clone and compare its SHA-256 with the recorded digest.
3. Check the form, then run:

```powershell
.\.venv\Scripts\python.exe -m evaluation validate --private
.\.venv\Scripts\python.exe -m evaluation run --mode mock --dataset private:subset-A.json --out D:\private-results\subset-A.json
```

4. The result file of a held-out set holds identifiers, verdicts and figures only, no text, and each use is written to `evaluation/local/held-out-exposure.json`. Share with the implementation session **only the figures per class**: numerator and denominator, misses and needless warnings side by side.
5. Remove the subset from that clone afterwards. If the run has to happen on the development computer, do it with every coding session closed, write results outside the repository, and remove the file before a session is opened again.

If a figure misses its aim, the owner decides whether to spend the subset: handing failed cases to the implementation agent turns it into a development set.

### Known gaps in the evaluation interface

Stated so that nobody reads more into a private report than it holds. None is changed now; each would be a change to the evaluation tooling that needs its own authorisation, and a change to `evaluation/*.py` changes the framework digest that live approval forms are bound to.

| Gap | Consequence, and the way round it today |
|---|---|
| The private report drops group names | count by class from the identifiers, or keep one file per class |
| The summary counts warnings on authorised sentences and misses of unauthorised ones, and how many misses another note points at. **It does not count plan notes on authorised sentences** | warnings, plan notes and silence cannot be reported as three figures from a private run without the owner reading the full result on the private machine. Put present-tense-plan cases into a file of their own, so their figures at least stand apart |
| Unclear-withdrawal states ("waiting for confirmation") are checked through the conversation expectations only | write such cases as `conversation`, not as `fact` |
| Writing Studio findings: since 22 Dec 2026 a finding counts only if its kind is one the case names in `expected_findings` (required in a private set); a damaged result that no check of words can show is marked `caught_by: "semantic_review"` ([how it is counted](../EVALUATION_DATASETS.md#format)). Still not checked: that the finding points at the right place in the text | the owner compares on the private machine where that matters |
| Private runs use scripted answers | they measure the application's rules. What a real model writes on private inputs would need its own authorised live batch |
