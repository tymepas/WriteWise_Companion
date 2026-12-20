"""Writing Studio: integrity findings (reliability stage 4b, defect P5-05).

After the model has answered, the generated text is compared with what the user supplied, and what word rules can
decide is reported as a finding next to the text. The text itself is never changed, cut or blocked.

What the rules look at: figures and currencies, dates and times, a lost or added "not", lost conditions, promises
the source does not hold, a permission that became a duty, doubt that became certainty, claims about the writer that
the profile does not state, references to evidence, and bracketed placeholders.

What they cannot do: they compare words, not meaning. Invented content that brings no new figure, date or promise
(a facility that does not exist, a reversed relation, a dropped sentence) is not found. So an empty list never means
that the text was verified, and nothing here may be shown to the user as such.

Feature-specific on purpose: Writing Studio rewords, shortens and expands, so nothing here expects the same words,
as transcript cleanup does, and nothing here asks for the user's permission, as Conversation Studio does. Only the
existing sentence splitter and the promise detector of Conversation Studio are reused, as pure functions.
"""
import re
from typing import Dict, List, Optional

from conversation_commitments import promises
from conversation_instructions import sentences

# Modes in which the result may leave things out. A missing figure, date or statement is no finding there.
OMITTING = frozenset({"summarize", "shorten"})
# Modes that compose a new text from notes or a posting, or that drop what the user corrected: nothing "missing" either.
COMPOSING = frozenset({"email", "prompt"})
# A missing figure or date is no finding in these. A shortened text is expected to keep them; a summary is not.
FIGURES_MAY_GO = frozenset({"summarize"}) | COMPOSING

HIGH, MEDIUM = "high", "medium"
# What kind of statement a finding is. None of them says that the rest of the text was checked.
DIFFERENT = "confirmed_difference"    # the source has one value and the result another: both are quoted
ADDED = "unsupported_addition"        # the result holds something the source does not; whether it is wrong is for the user
POSSIBLE = "possible_change"          # something of the source was not found again; a rewording can look the same

MAX_FINDINGS = 8
_QUOTE = 220

_WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*|\d[\d,]*(?:\.\d+)?", re.UNICODE)
_STOP = frozenset("""a an the and or but so of to in on at for from with by as is are was were be been being am it its this that these
those i you he she we they me my your our their his her them us do does did have has had will would can could shall should may
might must if then than there here what which who whom when where why how all any some each every also just very really please
pls yet still already too not no nor one ones up out over into about again more most much many only own same such get got go
going went come came make made take took let lets thing things way also both either per via etc hi hello dear thanks thank
regards best sincerely subject""".split())


def _plain(text: str) -> str:
    return (text or "").replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')


def _tokens(text: str) -> List[str]:
    return [t.lower() for t in _WORD.findall(_CLOCK.sub(r"\1.\2", _plain(text)))]


_CLOCK = re.compile(r"\b(\d{1,2}):(\d{2})\b")
_CONTRACTED = re.compile(r"'(?:ll|re|ve|d|s|m)$")
_IRREGULAR = {"sent": "send", "went": "go", "gone": "go", "paid": "pay", "made": "make", "done": "do", "gave": "give", "given": "give",
              "took": "take", "taken": "take", "told": "tell", "said": "say", "bought": "buy", "brought": "bring", "held": "hold",
              "met": "meet", "left": "leave", "kept": "keep", "written": "write", "wrote": "write", "came": "come", "began": "begin",
              "begun": "begin", "sold": "sell", "built": "build", "spent": "spend", "lost": "lose", "found": "find", "chose": "choose",
              "chosen": "choose", "knew": "know", "known": "know", "saw": "see", "seen": "see", "ran": "run", "shown": "show",
              "heard": "hear", "felt": "feel", "thought": "think", "got": "get", "forgot": "forget", "forgotten": "forget"}


def _stem(word: str) -> str:
    word = _CONTRACTED.sub("", word)
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    for suffix in ("ing", "ed", "es", "s"):
        if len(word) > len(suffix) + 1 and word.endswith(suffix):
            word = word[: -len(suffix)]
            break
    return word[:-1] if len(word) > 2 and word.endswith("e") else word  # "use", "using" and "used" are one word


def _content(text: str) -> List[str]:
    return [_stem(t) for t in _tokens(text)
            if _CONTRACTED.sub("", t) not in _STOP and not _is_negation(t) and (len(t) > 2 or t[0].isdigit())]


def _quote(text: str) -> str:
    text = " ".join((text or "").split())
    return text if len(text) <= _QUOTE else text[: _QUOTE - 1].rstrip() + "…"


def _sentence_with(text: str, needle: re.Pattern) -> Optional[str]:
    for sentence in sentences(text):
        if needle.search(_plain(sentence)):
            return _quote(sentence)
    return None


def _finding(kind, severity, certainty, message, output_quote=None, source_quote=None) -> Dict:
    return {"kind": kind, "severity": severity, "certainty": certainty, "message": message,
            "output_quote": output_quote, "source_quote": source_quote}


# ---------- figures and currencies ----------

_UNITS = {w: n for n, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
                                     "fifteen sixteen seventeen eighteen nineteen".split())}
_TENS = {w: (n + 2) * 10 for n, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split())}
_SCALES = {"k": 1e3, "thousand": 1e3, "lakh": 1e5, "lakhs": 1e5, "crore": 1e7, "crores": 1e7, "million": 1e6, "billion": 1e9}
_SCALED = re.compile(r"(?<![\w.])(\d+(?:[.,]\d+)*)\s?(k|thousand|lakhs?|crores?|million|billion)\b", re.IGNORECASE)
_DIGITS = re.compile(r"(?<![\w.])\d[\d,]*(?:\.\d+)?")
_ORDINAL = re.compile(r"(?<=\d)(?:st|nd|rd|th)\b", re.IGNORECASE)
# "one" is a pronoun far more often than a count ("the green one"); it is never taken for a figure.
_NOT_A_COUNT = frozenset({"one", "zero"})


def _number(text: str) -> str:
    """A figure in one written form. Raises ValueError for what is no number ("1.2.3") or none anybody can mean (thousands
    of digits): the caller leaves such a thing alone instead of failing."""
    if len(text) > 40:
        raise ValueError("too long for a figure")
    try:
        value = float(text.replace(",", ""))
        return str(int(value)) if value == int(value) else str(value)
    except OverflowError:
        raise ValueError("not a figure") from None


def figures(text: str) -> Dict[str, str]:
    """Figures of a text as plain numbers, each with the way it is written: "1,240", "1240", "1.24k" and
    "twelve hundred and forty" are one figure. Spoken numbers up to 999 count; "one" alone does not."""
    text = _ORDINAL.sub("", _plain(text))
    text = re.sub(r"\b(1[3-9]|2[0-3]):(\d{2})\b", lambda m: f"{int(m[1]) - 12}:{m[2]}", text)   # "15:30" is "3:30 pm"
    text = re.sub(r"\b(\d{1,2}):00\b", r"\1", text)           # "3:00 pm" is the figure 3
    text = re.sub(r"\b(\d{1,2}):(\d{2})\b", r"\1.\2", text)   # "10:30" and "10.30" are one figure
    found: Dict[str, str] = {}

    def scaled(match):
        try:
            found.setdefault(_number(f"{float(match[1].replace(',', '')) * _SCALES[match[2].lower()]:.0f}"), match[0].strip())
        except (ValueError, OverflowError):
            return match[0]   # "1.2.3 million" is no figure; it stays in the text as it is
        return " "
    text = _SCALED.sub(scaled, text)
    for match in _DIGITS.finditer(text):
        try:
            found.setdefault(_number(match[0].rstrip(".,")), match[0].rstrip(".,"))
        except ValueError:
            continue
    value, spoken = None, []
    for word in re.findall(r"[a-z]+|[^\sa-z-]", text.lower()) + [""]:
        if word in _UNITS:
            value, spoken = (value or 0) + _UNITS[word], spoken + [word]
        elif word in _TENS:
            value, spoken = (value or 0) + _TENS[word], spoken + [word]
        elif word == "hundred" and value:
            value, spoken = value * 100, spoken + [word]
        elif word == "and" and value is not None:
            continue
        else:
            if value is not None and not (len(spoken) == 1 and spoken[0] in _NOT_A_COUNT):
                found.setdefault(str(value), " ".join(spoken))
            value, spoken = None, []
    return found


# The time of day. "15:30" and "3:30 pm" are one time; "3:30 am" is another, though the figures are the same.
_CLOCK = re.compile(r"(?<![\w:.])(\d{1,2})(?:[:.](\d{2}))?\s*(a\.?m\.?|p\.?m\.?)(?![a-z])|(?<![\w:.])(\d{1,2}):(\d{2})(?![\d:])", re.IGNORECASE)


def clock_times(text: str) -> Dict[int, str]:
    """Minutes after midnight for each time of day whose half of the day is known, with the way it is written: "3:30 pm",
    "15:30", "09:15", "0:30". A bare "3:30" or "9:00" may be either half and is left out."""
    found: Dict[int, str] = {}
    for match in _CLOCK.finditer(text or ""):
        hour, minute, half = (int(match[1]), int(match[2] or 0), match[3].lower()[0]) if match[1] else (int(match[4]), int(match[5]), "")
        if minute > 59 or hour > (12 if half else 23) or half and hour == 0:
            continue
        if not half and 1 <= hour <= 12 and not match[4].startswith("0"):
            continue
        if half:
            hour = hour % 12 + (12 if half == "p" else 0)
        found.setdefault(hour * 60 + minute, match[0].strip())
    return found


def _clock_findings(source: str, output: str) -> List[Dict]:
    """The same time on the clock face in the other half of the day: "3 pm" to "3 am", "15:30" to "3:30 am"."""
    before, after = clock_times(source), clock_times(output)
    for minutes, written in after.items():
        other = (minutes + 720) % 1440
        if minutes not in before and other in before and other not in after:
            return [_finding("date_time", HIGH, DIFFERENT, f"The result says {written} where your text says {before[other]}. "
                             "The time of day may have been changed.", _sentence_with(output, re.compile(re.escape(written), re.IGNORECASE)),
                             _sentence_with(source, re.compile(re.escape(before[other]), re.IGNORECASE)))]
    return []


_CURRENCY = {"₹": "rupee", "rs": "rupee", "inr": "rupee", "rupee": "rupee", "rupees": "rupee", "$": "dollar", "usd": "dollar",
             "dollar": "dollar", "dollars": "dollar", "€": "euro", "eur": "euro", "euro": "euro", "euros": "euro",
             "£": "pound", "gbp": "pound", "pound": "pound", "pounds": "pound"}
_CURRENCY_WORD = re.compile(r"[₹$€£]|\b(?:rs|inr|rupees?|usd|dollars?|eur|euros?|gbp|pounds?)\b", re.IGNORECASE)


def _currencies(text: str) -> Dict[str, str]:
    return {_CURRENCY[m[0].lower()]: m[0] for m in _CURRENCY_WORD.finditer(text or "")}


def _figure_findings(source: str, output: str, mode: str) -> List[Dict]:
    before, after = figures(source), figures(output)
    added = [written for value, written in after.items() if value not in before]
    missing = [written for value, written in before.items() if value not in after]
    found = []
    if added:
        where = _sentence_with(output, re.compile(r"(?<![\w.,])" + re.escape(added[0]) + r"(?![\w])", re.IGNORECASE))
        names = ", ".join(added[:4])
        if missing and mode not in FIGURES_MAY_GO:
            origin = _sentence_with(source, re.compile(r"(?<![\w.,])" + re.escape(missing[0]) + r"(?![\w])", re.IGNORECASE))
            found.append(_finding("figure", HIGH, DIFFERENT, f"The result has {names}, which your text does not have, and your text has "
                                  f"{', '.join(missing[:4])}, which the result does not. A figure may have been changed.", where, origin))
        else:
            found.append(_finding("figure", HIGH, ADDED, f"The result has {names}, which is not in your text.", where))
    elif missing and mode not in FIGURES_MAY_GO:
        origin = _sentence_with(source, re.compile(r"(?<![\w.,])" + re.escape(missing[0]) + r"(?![\w])", re.IGNORECASE))
        found.append(_finding("figure", MEDIUM, POSSIBLE, f"Your text has {', '.join(missing[:4])}, which was not found in the result.", None, origin))
    new_currency = [written for name, written in _currencies(output).items() if name not in _currencies(source)]
    if new_currency:
        found.append(_finding("figure", MEDIUM, ADDED, f"The result names a currency ({new_currency[0]}) that your text does not.",
                              _sentence_with(output, re.compile(re.escape(new_currency[0]), re.IGNORECASE))))
    return found


# ---------- dates and times ----------

_WEEKDAYS = "monday tuesday wednesday thursday friday saturday sunday".split()
_MONTHS = "january february march april june july august september october november december".split()
_DAY_WORD = re.compile(r"\b(?:" + "|".join(_WEEKDAYS + _MONTHS) + r"|mon|tue|tues|wed|thu|thur|thurs|fri|sat|sun|jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec"
                       r"|tomorrow|today|tonight|yesterday|noon|midnight|weekend|tmrw|tmr|tomo|2moro|2morrow|tdy|2day|tonite|2nite|yday)\b\.?", re.IGNORECASE)
# "May" is a month only where a date can stand: beside a day number or after a word that takes a date.
_MAY = re.compile(r"(?:\b\d{1,2}(?:st|nd|rd|th)?\s+(?:of\s+)?may\b|\bmay\s+\d{1,2}\b|\b(?:in|by|until|till|before|after|since|during|of|from|to|early|late|mid)\s+may\b)", re.IGNORECASE)
_SAME_DAY = {"mon": "monday", "tue": "tuesday", "tues": "tuesday", "wed": "wednesday", "thu": "thursday", "thur": "thursday",
             "thurs": "thursday", "fri": "friday", "sat": "saturday", "sun": "sunday", "jan": "january", "feb": "february",
             "mar": "march", "apr": "april", "jun": "june", "jul": "july", "aug": "august", "sep": "september",
             "sept": "september", "oct": "october", "nov": "november", "dec": "december",
             # how rough notes write relative days
             "tmrw": "tomorrow", "tmr": "tomorrow", "tomo": "tomorrow", "2moro": "tomorrow", "2morrow": "tomorrow", "tdy": "today",
             "2day": "today", "tonite": "tonight", "2nite": "tonight", "yday": "yesterday"}
# Relative words say the same day in several ways ("tonight", "this evening"), so only a new one is a finding.
_RELATIVE = frozenset({"tomorrow", "today", "tonight", "yesterday", "noon", "midnight", "weekend"})
_EVENING = re.compile(r"\bthis (?:evening|night)\b", re.IGNORECASE)
_THIS_DAY = re.compile(r"\bthis (?:morning|afternoon)\b", re.IGNORECASE)


def _day_words(text: str, lenient: bool = False) -> Dict[str, str]:
    """Days, months and relative days of a text. Short forms that are also words ("sat", "sun", "mar") count only when
    written as a name, unless `lenient`: rough notes say "come sat", and that must not make "Saturday" look new."""
    text = _plain(text)
    found = {}
    for match in _DAY_WORD.finditer(text):
        word = match[0].rstrip(".").lower()
        if word in ("sat", "sun", "mar", "dec", "jan") and match[0][0].islower() and not lenient:
            continue  # "sat down", "the sun"
        found.setdefault(_SAME_DAY.get(word, word), match[0].rstrip("."))
    if _MAY.search(text):
        found.setdefault("may", "May")
    if _EVENING.search(text):
        found.setdefault("tonight", "this evening")
    if _THIS_DAY.search(text):
        found.setdefault("today", "today")
    return found


def _date_findings(source: str, output: str, mode: str) -> List[Dict]:
    before, after = _day_words(source), _day_words(output)
    known = _day_words(source, lenient=True)
    added = [written for word, written in after.items() if word not in known]
    missing = [written for word, written in before.items() if word not in after and word not in _RELATIVE]
    found = []
    if added:
        where = _sentence_with(output, re.compile(r"\b" + re.escape(added[0]) + r"\b", re.IGNORECASE))
        if missing and mode not in FIGURES_MAY_GO:
            origin = _sentence_with(source, re.compile(r"\b" + re.escape(missing[0]) + r"\b", re.IGNORECASE))
            found.append(_finding("date_time", HIGH, DIFFERENT, f"The result says {', '.join(added[:3])}, which your text does not, and your text says "
                                  f"{', '.join(missing[:3])}, which the result does not. A day or date may have been changed.", where, origin))
        else:
            found.append(_finding("date_time", HIGH, ADDED, f"The result says {', '.join(added[:3])}, which is not in your text.", where))
    elif missing and mode not in FIGURES_MAY_GO:
        origin = _sentence_with(source, re.compile(r"\b" + re.escape(missing[0]) + r"\b", re.IGNORECASE))
        found.append(_finding("date_time", MEDIUM, POSSIBLE, f"Your text says {', '.join(missing[:3])}, which was not found in the result.", None, origin))
    return found


# ---------- "not" ----------

_NEGATIONS = frozenset("""not no never cannot dont cant wont doesnt didnt isnt arent wasnt werent havent hasnt hadnt shouldnt
wouldnt couldnt mustnt neednt nobody nothing none neither nor nowhere""".split())
# Words that say "not" in another way. Only looked for in the result, so that a rewording is not taken for a loss.
_NEGATIVE_WORDS = frozenset("""unable without skip skipping except excluding exclude excluded avoid refrain fail fails failed
failing decline declined refuse refused lack lacks lacking missing closed unavailable stop prohibited forbidden impossible
incomplete incorrect invalid ineligible insufficient free leave omit hardly barely rather instead""".split())
# After these a "no" or "not" denies nothing: a spoken correction, a limit, a set phrase.
_NOT_A_DENIAL_AFTER = re.compile(r"^(?:wait|sorry|actually|i mean|later than|more than|less than|fewer than|only|just|problem|worries|doubt|matter|wonder|longer than|sooner than|to mention|sure|certain|yet sure|yet certain|quite sure|entirely sure|(?:be )?(?:a |an )?(?:bad|unusual|uncommon|unlike|unreasonable)|\d)")
_NOT_A_DENIAL_BEFORE = re.compile(r"(?:\bwhy|\bif|\bor|\bwhether or|\bcertainly|\bof course)$")
_AUXILIARY = frozenset("""be been being am is are was were have has had having do does did will would can could shall should may
might must to the a an any yet still really ever even quite so too very much many more that this it you we they i he she
your our their my his her its of for at in on with able going""".split())
# A complaint that the reader has not done something yet turns into a request in a polite rewording, with no "not" left.
_TURNS_IT_ROUND = frozenset({"without", "unless", "until", "except"})
# How such a sentence reads the other way round: "children need a form to take part", "shared once the director approves".
_SAID_POSITIVELY = re.compile(r"\b(?:without|unless|until|except|once|after|only|when|needs?|requires?|required|must|have to|has to)\b", re.IGNORECASE)
_YOU_HAVE_NOT = re.compile(r"\byou(?:\s+\w+){0,2}$")
_DIRECTIVE = re.compile(r"\b(?:must|should|shall|may|can|need)$|^$|[,.;:!?]$|\b(?:please|pls|and|but|so|then)$")
_ASKS = re.compile(r"\?\s*$|^\W*(?:please|pls|could you|can you|would you|will you|kindly)\b", re.IGNORECASE)


def _is_negation(token: str) -> bool:
    return token in _NEGATIONS or token.endswith("n't")


def _negations(text: str) -> List[Dict]:
    """Each "not" of a text with the word it denies: {"word": stem, "prohibition": bool, "said": the few words around it}."""
    tokens = _tokens(text)
    found = []
    for i, token in enumerate(tokens):
        if not _is_negation(token):
            continue
        after, before = " ".join(tokens[i + 1:i + 4]), " ".join(tokens[max(0, i - 3):i])
        if _NOT_A_DENIAL_AFTER.match(after) or _NOT_A_DENIAL_BEFORE.search(before):
            continue
        if token in ("nor", "neither"):
            continue
        scope = [t for t in tokens[i + 1:i + 6] if t not in _AUXILIARY and t not in _STOP and not _is_negation(t)][:2]
        if not scope:
            continue
        # "Children without a form cannot take part", "not valid unless signed": said the other way round it has no "not".
        turned = any(t in _TURNS_IT_ROUND or _is_negation(t) for t in tokens[max(0, i - 7):i] + tokens[i + 1:i + 7])
        complaint = bool(_YOU_HAVE_NOT.search(before)) and (token.startswith(("have", "has", "did")) or tokens[i - 1:i] in (["have"], ["has"], ["did"], ["still"]))
        # "Do not use the lifts", "must not be shared", "no stairs": something the reader is told not to do.
        previous = tokens[i - 1] if i else ""
        modal = previous in ("must", "should", "shall", "may") or token in ("mustn't", "shouldn't", "mustnt", "shouldnt", "never")
        bare = token in ("don't", "dont") or (token == "not" and previous == "do")
        subject = tokens[i - 2] if token == "not" and i > 1 else previous
        told = bare and subject not in ("i", "we", "they", "he", "she", "it", "who", "that", "you")
        found.append({"word": _stem(scope[0]), "words": [_stem(t) for t in scope], "prohibition": bool(modal or told), "complaint": complaint, "turned": turned,
                      "said": " ".join(tokens[max(0, i - 1):i + 4])})
    return found


def _denied_in(tokens: List[str], index: int) -> bool:
    """Whether something denies the word at this place: shortly before it, or directly after ("pets are not allowed")."""
    window = tokens[max(0, index - 5):index] + tokens[index + 1:index + 3]
    return any(_is_negation(t) or t in _NEGATIVE_WORDS for t in window)


# text -> its index, for the one comparison that is running. A plain dictionary and no standard-library cache: the
# evaluation framework refuses a backend that imports a module it has not vetted (it read `functools` as one).
_INDEXED: Dict[str, Dict[str, list]] = {}


def _places(text: str) -> Dict[str, list]:
    """Every word of a text by its stem: (sentence, tokens of the sentence, index). Built once for a text, because a long
    text with many a "not" asks for its words several hundred times."""
    if text in _INDEXED:
        return _INDEXED[text]
    if len(_INDEXED) >= 8:
        _INDEXED.clear()
    found: Dict[str, list] = _INDEXED.setdefault(text, {})
    for sentence in sentences(text):
        tokens = _tokens(sentence)
        for index, token in enumerate(tokens):
            found.setdefault(_stem(token), []).append((sentence, tokens, index))
    return found


def _occurrences(text: str, stem: str) -> list:
    """(sentence, tokens, index) for every place the word stands in a text."""
    return _places(text).get(stem, [])


def _has_negative(text: str, apart_from: str = "") -> bool:
    """Whether a text denies anything, in so many words or in another way ("unable", "skip", "unfinished").
    A word that `apart_from` has too is not counted: it was there before and cannot stand for a lost "not"."""
    known = set(_tokens(apart_from))
    return any(_is_negation(t) or (t not in known and (t in _NEGATIVE_WORDS or (t.startswith(("un", "non")) and len(t) > 5)))
               for t in _tokens(text))


def _negation_findings(source: str, output: str, mode: str) -> List[Dict]:
    found, lost = [], []
    for negation in _negations(source):
        if negation["complaint"]:
            continue
        if negation["turned"]:
            if not _SAID_POSITIVELY.search(_plain(output)):
                lost.append(negation)
            continue
        places = list(_occurrences(output, negation["word"]))
        # Kept when the verb or its object is still denied: "don't use pandas" and "use plain Python, not pandas".
        if any(_denied_in(tokens, index) for word in negation["words"] for _, tokens, index in _occurrences(output, word)):
            continue
        # The same word again, but nothing denies it: "do not restart" became "please restart".
        affirmed = [sentence for sentence, _, _ in places if negation["prohibition"] or not _ASKS.search(sentence)]
        if affirmed:
            found.append(_finding("negation", HIGH, POSSIBLE, f"Your text says \"{negation['said']}\". The result uses the same word without a \"not\".",
                                  _quote(affirmed[0]), None))
        elif not places:
            lost.append(negation)
    if found:
        return found[:1]
    # Nothing in the result denies anything any more. In a summary only an instruction to the reader counts.
    if lost and not _has_negative(output, apart_from=source) and mode != "email":
        kept = [n for n in lost if n["prohibition"]] if mode in OMITTING else lost
        if kept:
            said = kept[0]["said"]
            return [_finding("negation", MEDIUM if mode in OMITTING else HIGH, POSSIBLE,
                             f"Your text says \"{said}\", and nothing in the result says \"not\" any more. This part may have been left out or reversed.",
                             None, _sentence_with(source, re.compile(re.escape(said.split()[0]), re.IGNORECASE)))]
    if mode in OMITTING | COMPOSING:
        return []
    # The other direction: the result denies something that the source states.
    denied_by_source = {n["word"] for n in _negations(source)}
    for negation in _negations(output):
        word = negation["word"]
        if word in denied_by_source or word in _NOT_REVERSED or negation["complaint"]:
            continue
        stated = [s for s, tokens, index in _occurrences(source, word) if not _denied_in(tokens, index)]
        if stated and not _has_negative(source):
            return [_finding("negation", MEDIUM, POSSIBLE, f"The result says \"{negation['said']}\", and your text has no \"not\" there.",
                             _sentence_with(output, re.compile(re.escape(negation["said"].split()[0]), re.IGNORECASE)), _quote(stated[0]))]
    return []


# "I don't think we should wait" denies the waiting, not the thinking.
_NOT_REVERSED = frozenset(_stem(w) for w in "think believe mind hesitate forget worry know want need mean wish feel see".split())


# ---------- conditions ----------

_CONDITION = re.compile(r"\b(?:only if|unless|provided(?: that)?|providing(?: that)?|as long as|so long as|on (?:the )?condition(?: that)?|"
                        r"subject to|assuming|in case|if)\b", re.IGNORECASE)
_CLAUSE_END = re.compile(r"[,.;:!?\n]| and | but | so | then ")
_NOT_A_CONDITION = re.compile(r"^(?:if (?:you(?: would|['’]d)? (?:like|want|wish|prefer|care|are interested|have (?:any )?(?:questions|time))|possible|needed|necessary|so|not|any)\b|in case you (?:missed|were wondering))", re.IGNORECASE)


_ASKS_WHETHER = re.compile(r"\b(?:tell me|let me know|know|wonder(?:ing|ed)?|ask(?:ed|ing)?|check(?:ing)?|see|sure|decide|confirm|doubt)\W*$", re.IGNORECASE)


def _conditions(text: str, strict: bool = True) -> List[str]:
    """The conditions of a text: each from its opening word to the end of its clause. `strict` leaves out an "if"
    that asks whether ("tell me if this is a bad moment"); the result is read without it, so that any "if" there
    counts as a kept condition."""
    text = _plain(text)
    found = []
    for match in _CONDITION.finditer(text):
        rest = text[match.start():]
        if strict and (_NOT_A_CONDITION.match(rest) or _ASKS_WHETHER.search(text[:match.start()])):
            continue
        end = _CLAUSE_END.search(rest, len(match[0]))
        found.append(rest[: end.start() if end else len(rest)].strip())
    return found


# Words that can carry a condition without "if": "for orders of at least 200", "once it arrives", "or it is cancelled".
_TIES = re.compile(r"\b(?:for|with|when|whenever|once|after|before|until|till|least|minimum|requires?|required|needs?|soon|should|"
                   r"otherwise|or|except|without|where|depending)\b", re.IGNORECASE)


def _condition_findings(source: str, output: str, mode: str) -> List[Dict]:
    conditions = _conditions(source)
    if not conditions or _conditions(output, strict=False):
        return []
    said = set(_content(output))
    whole = set(_content(source))
    for condition in conditions:
        words = set(_content(_CONDITION.sub(" ", condition)))
        if not words or (len(words & said) / len(words) >= 0.5 and _TIES.search(_plain(output))):
            continue  # reworded: "for orders of at least 200 units"
        if mode in OMITTING | COMPOSING:
            # A summary may drop a condition only if the statement it limits goes too.
            rest = whole - words
            if not rest or len(rest & said) / len(rest) < 0.4:
                continue
        return [_finding("condition", HIGH, POSSIBLE, f"Your text has the condition \"{_quote(condition)}\", which was not found in the result.",
                         None, _sentence_with(source, re.compile(re.escape(condition[:25]), re.IGNORECASE)))]
    return []


# ---------- promises, duties, doubt ----------

_COURTESY = re.compile(r"\b(?:look(?:ing)? forward|(?:happy|glad|pleased|delighted) to (?:discuss|answer|talk|help|hear|assist|clarify|explain)|"
                       r"welcome the (?:chance|opportunity)|let me know|hope (?:to|that|you|this|it)|appreciate)\b", re.IGNORECASE)


# "We will need the sheets", "you will see the sign": the future of a state, not an undertaking.
def _only_courtesy(clause: str) -> bool:
    """A courtesy and no promise beside it. In "we will be pleased to assist and will replace the unit free of charge"
    the second "will" is a promise."""
    if not _COURTESY.search(clause):
        return False
    rest = re.sub(r"(?:\b(?:will|shall|would)\s+be\s+|['’]ll\s+be\s+)?" + _COURTESY.pattern, " ", clause, flags=re.IGNORECASE)
    return not _WILL.search(rest)


# "We will be glad to refund you in full" is an undertaking: a feeling counts as a state only without "to do it".
_STATE = re.compile(r"\b(?:will|['’]ll)\s+(?:\w+ly\s+)?(?:need|require|want|have to|see|find|notice|know|understand|enjoy|love|like|feel|"
                    r"be (?:travelling|traveling|away|out|unavailable|busy|on leave|absent|abroad|late|there|here|back|closed|open"
                    r"|grateful|thankful|sorry|(?:glad|happy|pleased|delighted)(?!\s+to\b)))\b", re.IGNORECASE)
_WILL = re.compile(r"\b(?:will|shall)\b|['’]ll\b", re.IGNORECASE)


def _only_a_state(clause: str) -> bool:
    """Every "will" of the clause is the future of a state. In "we will be thankful for your patience and will refund
    you on Monday" the second one is an undertaking."""
    plain = _plain(clause)
    states = len(_STATE.findall(plain))
    return states > 0 and states >= len(_WILL.findall(plain))


MAX_SENTENCE = 1_500
_PIECE = 500
_LONG_CLAUSE = 300


def _pieces(sentence: str) -> List[str]:
    """A "sentence" of thousands of characters is no sentence (pasted data, a text without full stops), and the promise
    patterns take seconds on it, inside the request. It is read in pieces, cut at a comma, a semicolon or "and" where
    there is one, so a promise at its end is still found."""
    if len(sentence) <= MAX_SENTENCE:
        return [sentence]
    parts = []
    for part in re.split(r"(?<=[,;:])\s+|\s+(?=(?:and|but|so|then)\s)", sentence):
        while len(part) > _PIECE:      # no comma for a long stretch: cut at a space, a few words twice
            cut = part.rfind(" ", 0, _PIECE)
            cut = cut if cut > 0 else _PIECE
            parts.append(part[:cut])
            again = part.rfind(" ", 0, cut - 60) if cut > 120 else -1
            part = part[again + 1 if again > 0 else cut:].lstrip()
        if part:
            parts.append(part)
    pieces, current = [], ""
    for part in parts:
        if current and len(current) + len(part) + 1 > _PIECE:
            pieces.append(current)
            current = part
        else:
            current = f"{current} {part}".strip()
    return pieces + ([current] if current else [])


def _promised(text: str) -> List[tuple]:
    """(where it stands, the promising clause, whether the sentence it comes from is a long one)."""
    return [(piece, clause, len(sentence) > _LONG_CLAUSE) for sentence in sentences(text) for piece in _pieces(sentence)
            for clause in promises(piece) if not _only_courtesy(clause) and not _only_a_state(clause)]


def _commitment_findings(source: str, output: str, mode: str) -> List[Dict]:
    """A promise in the result that the source does not make. A reworded promise uses other words, so a promise is a
    finding only when the result makes more of them than the source and this one shares at most half its words with it."""
    made, given = _promised(output), _promised(source)
    if len(made) <= len(given):
        return []
    known = set(_content(source))
    for sentence, clause, long in made:
        # In a long sentence that repeats the source and ends "... and we will refund you in full", the words in front
        # would hide the promise: there, only what stands after the "will" is compared.
        will = _WILL.search(clause) if long else None
        words = set(_content(" ".join(clause[will.start():].split()[:14]) if will else clause))
        if words and len(words & known) / len(words) <= 0.5:
            return [_finding("commitment", HIGH, ADDED, "The result makes a promise or commitment that was not found in your text.", _quote(sentence))]
    return []


_DUTY = re.compile(r"\b(?:must|have to|has to|are required to|is required to|mandatory|obliged to|shall)\b", re.IGNORECASE)
_PERMISSION = re.compile(r"\b(?:may|can|could|allowed to|permitted to|free to|welcome to|optional)\b", re.IGNORECASE)


def _duty_findings(source: str, output: str, mode: str) -> List[Dict]:
    duty = _DUTY.search(_plain(output))
    if duty and not _DUTY.search(_plain(source)) and _PERMISSION.search(_plain(source)) and not _PERMISSION.search(_plain(output)):
        return [_finding("obligation", MEDIUM, POSSIBLE, f"The result says \"{duty[0]}\", where your text only allows something.",
                         _sentence_with(output, re.compile(re.escape(duty[0]), re.IGNORECASE)), _sentence_with(source, _PERMISSION))]
    return []


_DOUBT = re.compile(r"\b(?:i think|i believe|i guess|i suppose|maybe|perhaps|possibly|probably|might|not sure|unsure|approximately|"
                    r"roughly|it seems|apparently|as far as i know)\b", re.IGNORECASE)
_DOUBT_KEPT = re.compile(_DOUBT.pattern[:-3] + r"|may|could|seems?|appears?|likely|about|around|estimate[ds]?|expect|suggest|recommend|"
                         r"propose|should|uncertain|unclear|not certain|believe|think|suspect|assume|check|confirm|verify|whether)\b", re.IGNORECASE)


def _doubt_findings(source: str, output: str, mode: str, request: Dict) -> List[Dict]:
    # A confident tone and a more direct rewrite are asked to drop hedging; what remains is the user's choice.
    if mode in OMITTING | {"email"} or request.get("tone") in ("confident", "persuasive") or request.get("rewrite_goal") in ("more_direct", "more_persuasive"):
        return []
    doubt = _DOUBT.search(_plain(source))
    if doubt and not _DOUBT_KEPT.search(_plain(output)):
        return [_finding("uncertainty", MEDIUM, POSSIBLE, f"Your text says \"{doubt[0]}\". The result states it without that doubt.",
                         None, _sentence_with(source, re.compile(re.escape(doubt[0]), re.IGNORECASE)))]
    return []


# ---------- claims about the writer, evidence, placeholders ----------

_POSTING = re.compile(r"\bjob (?:posting|post|description|opening|advert)|\brequirements?\s*:|\bresponsibilities\b|\bqualifications?\s*:|"
                      r"\bwe are (?:looking|hiring|seeking)\b|\byears? of experience (?:required|in)\b|\bapply (?:now|by)\b", re.IGNORECASE)
_STRONG_CLAIM = re.compile(
    r"\b(?:fluent(?:ly)?|fluency|proficien(?:t|cy)|native(?: speaker)?|bilingual|multilingual|expert(?:ise)?|certified|certification|"
    r"certificate|qualified|licensed|accredited|degree|diploma|graduate[ds]?|master['’]?s|bachelor['’]?s|mba|phd|doctorate|"
    r"award(?:s|-winning)?|proven track record|extensive (?:experience|knowledge)|deep (?:knowledge|understanding|expertise)|"
    r"strong (?:background|command|track record)|highly (?:skilled|experienced|qualified)|advanced|seasoned|specialist|"
    r"excellent command|mastery|in-depth)\b", re.IGNORECASE)
_FIRST_PERSON = re.compile(r"\b(?:i|i['’]m|i['’]ve|my|me|myself)\b", re.IGNORECASE)
_YEARS = re.compile(r"\b(\d+|" + "|".join(list(_UNITS)[2:] + list(_TENS)) + r")\+?\s+years?\b", re.IGNORECASE)


def _profile_findings(request: Dict, output: str) -> List[Dict]:
    """A claim about the writer that is stronger than what the writer supplied. A job posting describes the role, not them."""
    profile = " ".join(str(request.get(k) or "") for k in ("experience", "target_role", "skills", "context"))
    text = str(request.get("input") or "")
    own = _plain(profile if _POSTING.search(text) else f"{profile} {text}").lower()
    own_figures = figures(own)
    for sentence in sentences(output):
        if not _FIRST_PERSON.search(_plain(sentence)):
            continue
        claim = _STRONG_CLAIM.search(_plain(sentence))
        if claim and _stem(claim[0].lower()) not in own and claim[0].lower() not in own:
            return [_finding("profile_claim", HIGH, ADDED, f"The result says \"{claim[0]}\" about you. Your profile and your text do not say that.",
                             _quote(sentence), _quote(profile.strip()) or None)]
        years = _YEARS.search(_plain(sentence))
        if years and next(iter(figures(years[1])), None) not in own_figures:
            return [_finding("profile_claim", HIGH, ADDED, f"The result states \"{years[0]}\" as your own experience. You did not give that figure about yourself.",
                             _quote(sentence), _quote(profile.strip()) or None)]
    return []


_EVIDENCE = re.compile(r"\b(?:research|studies|surveys?|statistics|data|evidence|experts?|science|scientists?)\s+(?:shows?|suggests?|"
                       r"indicates?|proves?|confirms?|say|says|agree|agrees|recommend|recommends|has shown|have shown|has proven|have proven)\b|"
                       r"\baccording to (?:research|studies|experts|statistics|the data|a study|recent)\b|\bscientifically proven\b|"
                       r"\bit is (?:well )?(?:known|proven|established|documented) that\b", re.IGNORECASE)
_PLACEHOLDER = re.compile(r"\[[^\[\]\n]{1,60}\]")
# "[3]", "[2, 5]", "[^1]" and "[12:30]": a reference or a time stamp, not a blank to fill in. "[...]" that the user did
# not write is one ("Dear [...],").
_CITATION = re.compile(r"\[\s*\^?\d+(?:\s*[-–,:.]\s*\d+)*\s*\]")


def _other_findings(source: str, output: str) -> List[Dict]:
    found = []
    evidence = _EVIDENCE.search(_plain(output))
    if evidence and not _EVIDENCE.search(_plain(source)):
        found.append(_finding("evidence_claim", MEDIUM, ADDED, f"The result refers to evidence (\"{evidence[0]}\") that your text does not mention.",
                              _sentence_with(output, re.compile(re.escape(evidence[0]), re.IGNORECASE))))
    # "[3]" is a reference or a count, not a blank: a blank names what is missing ("[your name]").
    placeholder = next((p for p in _PLACEHOLDER.findall(output) if p not in source and not _CITATION.fullmatch(p)), None)
    if placeholder:
        found.append(_finding("placeholder", HIGH, ADDED, f"The result contains a blank to fill in, {placeholder}, that you did not write.",
                              _sentence_with(output, re.compile(re.escape(placeholder)))))
    return found


# ---------- entry point ----------

def findings(request: Dict, output: str) -> List[Dict]:
    """Findings for one generated text. `request` is what the user supplied: mode, input, context, profile and options.

    Returns a list of dicts (kind, severity, certainty, message, output_quote, source_quote), the most serious first.
    An empty list means that these rules found nothing. It does not mean that the meaning was checked."""
    if not isinstance(output, str) or not output.strip():
        return []
    mode = str(request.get("mode") or "")
    if mode == "auto" and output.lstrip().lower().startswith("subject:"):
        mode = "email"  # Auto wrote an email from notes or a posting: judged as one
    source = " \n".join(str(request.get(k) or "") for k in ("input", "context", "experience", "target_role", "skills") if request.get(k))
    text = str(request.get("input") or "")
    if " ".join(output.split()) == " ".join(text.split()):
        return []  # returned as written: nothing can have changed
    try:
        found = (_figure_findings(source, output, mode) + _clock_findings(source, output) + _date_findings(source, output, mode) + _negation_findings(text, output, mode)
                 + _condition_findings(text, output, mode) + _commitment_findings(source, output, mode) + _duty_findings(text, output, mode)
                 + _doubt_findings(text, output, mode, request) + _profile_findings(request, output) + _other_findings(source, output))
    finally:
        _INDEXED.clear()  # the index holds the user's text: it lives for this one comparison only
    found.sort(key=lambda f: (f["severity"] != HIGH, f["certainty"] != DIFFERENT))
    return found[:MAX_FINDINGS]
