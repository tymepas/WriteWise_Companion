"""Who a fact in the context ledger comes from: the user, the sender, or nobody (an assumption by the AI).

The AI labels its facts, and the label is only a claim. A fact counts as the user's when what they state supports it,
and as the sender's when the received message does. Everything else is "assumed" and is shown as unconfirmed. When
the evidence is unclear the answer is "assumed" too: a true fact listed as unconfirmed costs a look, an invented one
listed as the user's own misleads them.

This decides a label and nothing else. No fact authorises a commitment, whoever it comes from
(conversation_authority.py reads the user's words, never the ledger).

Word comparison, not understanding, and English for the most part. Another script is compared with itself only, so an
English fact drawn from Hindi notes is listed as unconfirmed.
"""
import re
from dataclasses import dataclass, replace
from typing import List, Optional

import conversation_instructions as instructions
from conversation_authority import FUTURE, QUALIFIED, REPORTED, Authority, Said, same_word

USER, SENDER, ASSUMED = "user", "sender", "assumed"

# How much of a fact has to be found in someone's words. The rest may be rewording, not a new detail.
SUPPORT = 0.65

# Forms of one word that the ledger and the notes use for each other.
_SAME = {same_word(a): same_word(b) for a, b in {
    "confirmation": "confirm", "approval": "approve", "payment": "pay", "agreement": "agree", "agreed": "agree",
    "receipt": "receive", "received": "receive", "got": "receive", "arrived": "receive", "delivery": "deliver",
    "extension": "extend", "cancellation": "cancel", "joining": "join", "remaining": "remain", "left": "remain",
    "late": "delay", "delayed": "delay", "cost": "price", "dataset": "data", "meeting": "meet", "met": "meet",
    "written": "write", "wrote": "write", "bought": "buy", "sold": "sell", "told": "tell",
}.items()}
# How an entry refers to the two people and to what they do with words. They are no evidence either way.
_FRAME = frozenset(same_word(word) for word in instructions.tokens(
    "user users sender senders companion ask asks asked asking request requests requested want wants wanted need needs needed like state "
    "states stated refer refers mention mentions mentioned says said think thinks thought believe believes according note notes "
    "inform wish wishes plan plans planning currently also already however would about regarding their they team company "
    "cannot unable whether know knows knew expect expects please due still yet get getting rupees invited offered now"))
_OTHER_SCRIPT = re.compile(r"[^\s\u0964!-/:-@\[-`{-~]+")
_NON_LATIN = re.compile(r"[^\W\d_a-zA-ZÀ-ɏ]")

_NEGATED = re.compile(
    r"\b(?:not|no|never|none|without|cannot|unable|nor)\b|n['’]t\b|\b(?:is|are|was|were|do|does|did|has|have|had|could|would|should|ca|wo)nt\b"
    r"|\bfail(?:ed|s)? to\b", re.IGNORECASE)
# Under way, waiting or proposed: not done yet.
# Guesses that the commitment checks do not need to know: "I assume the refund was paid".
_GUESSED = re.compile(r"\b(?:assum\w+|guess|suppose|presum\w+|apparently|seems?|looks? like|as far as i know|i heard)\b", re.IGNORECASE)
_OPPOSITES = [frozenset(same_word(word) for word in instructions.tokens(pair)) for pair in (
    "open closed", "open shut", "available unavailable", "high low", "early late", "increased decreased", "increase reduce", "rose fell",
    "accepted rejected", "approved rejected", "approved declined", "included excluded", "won lost", "cheap expensive", "free paid",
    "bought sold", "started finished", "first last", "more less", "opened closed", "hired fired", "passed failed", "safe unsafe")]
# The form that says it was done. "Approval" and "processing" name the matter and not its end.
_DONE_FORM = re.compile(r"(?:ed|en|ne|nt|id|ught|wn|pt)$|^(?:got|made|did|met|held|built|cut|put|set|won|lost|found|told|sold|began|ran|ready|complete|final|over|done)$")
_UNFINISHED = re.compile(
    r"\b(?:await\w*|pending|being|lacks?|needs?|requires?|due|priority|overdue|outstanding|nearly|almost|partly|partially|half|in progress|under way|waiting|propos\w+|suggest\w*|until|still|yet|soon|to be)\b", re.IGNORECASE)
_REASON = re.compile(
    r"\s+(?:because(?: of)?|since|although|though|while|due to|owing to|thanks to|as a result of|caused by)\s+", re.IGNORECASE)
_PARTS = re.compile(rf"{_REASON.pattern}|[\s,]+(?=not\s+\S*\d)", re.IGNORECASE)  # "it is 13 not 18"
# Where a detail is attached: "as operations manager", "with two vendors", "by management".
# "75 of the 200": the 200 were not completed. "From 5,000 to 4,000": it is no longer 5,000.
_PART_OF = re.compile(r"(?P<part>\S*\d[\d.,]*)\s+(?:\w+\s+)?(?:out\s+)?of\s+(?:(?:the|our|your|their|a|total)\s+)*(?P<whole>\S*\d[\d.,]*)", re.IGNORECASE)
_FROM_TO = re.compile(r"\bfrom\s+(?P<old>\S*\d[\d.,]*)\s+to\s+(?P<new>\S*\d[\d.,]*)", re.IGNORECASE)
_NAME = re.compile(r"(?<=[\w,] )[A-Z][a-zà-ÿ]+\b")
_ATTACHED = re.compile(r"\s+(?:as|with|by|via|through|after|following|including|from|at|for)\s+", re.IGNORECASE)
_ASKS = re.compile(
    r"\?\s*$|^\W*(?:please|kindly)\b|\b(?:please|kindly)\s+\w+|\b(?:can|could|would|will) you\b|\b(?:need|want|expect|ask|like) (?:you|this|it|them|the \w+) to\b"
    r"|\blet (?:me|us) know\b|\bwe(?: would|['’]d) (?:like|appreciate)\b", re.IGNORECASE)
_PLANNED = re.compile(
    r"\b(?:need|needs|have|has|must|should|ought|want|wants|plan|plans|due|request|propose|ask|about|ready)\s+to\b|\bto be\b|^\W*(?:request|propose|ask|offer)\b"
    r"|\b(?:must|should|can|could|would)\b", re.IGNORECASE)
_IF = re.compile(r"\b(?:if|unless|provided|assuming|once|maybe|perhaps|might)\b", re.IGNORECASE)

# A fact that says something has happened or is settled. A request, a question or a plan is no evidence for that.
_SETTLED = (r"(?:(?:confirm|approv|agre|accept|complet|finish|sign|deliver|receiv|resolv|refund|cancell?|schedul|book|grant|authori[sz]"
            r"|finali[sz]|hir|deploy|guarante|promis|settl|launch|shipp|issu|extend|fix|process|secur|increas|reduc|add)ed|paid|sent)")
_HAPPENED = re.compile(
    rf"\b(?:has|have|had|['’]ve)\s+(?:(?:already|now|just|all|since|recently|been)\s+)*(?!to\b)(?P<a>\w+(?:ed|en|ne|nt|de|id|ught|wn|pt))\b"
    rf"|\b(?:was|were)\s+(?:(?:already|now|fully|all|just)\s+)*(?P<d>\w+ed)\b|^(?:[\w'’-]+\s+){{1,5}}?(?P<e>(?!need|ask|want|request|invit|offer|stat|mention)\w{{3,}}ed)(?=\s+(?:in|on|by|at|to|for|last|this|from)\b|\W*$)"
    rf"|\b(?:is|are|was|were|been)\s+(?:(?:already|now|fully|all|just)\s+)*(?P<b>{_SETTLED}|done|ready|complete|final|over)\b"
    rf"|^(?:[\w'’-]+\s+){{1,4}}?(?P<c>{_SETTLED}|rejected|declined|refused)\s+(?=the|a|an|our|their|all|that|this|\S?\d|to\b)", re.IGNORECASE)
_STILL_TO_COME = re.compile(r"\b(?:to|must|should|can|could|will|would|may|might)\s+be\b|\b(?:will|shall)\s+have\b", re.IGNORECASE)
_SENDER_ASKS = re.compile(r"\bsender(?:['’]s)?\s+(?:\w+\s+)?(?:ask\w*|want\w*|request\w*|need\w*|would like|expect\w*|wonder\w*)\b", re.IGNORECASE)

_WISHES = re.compile(r"\buser\s+(?:\w+ly\s+|also\s+)?(?:want|request|ask|need|would like|wish|hope|prefer|seek)\w*\b", re.IGNORECASE)
_UNSURE = re.compile(r"\b(?:whether|not know|unsure|uncertain)\b", re.IGNORECASE)
_ABOUT_USER = re.compile(r"^\W*(?:the user|you|we|i)\b(?!.*\b(?:asked|requested|invited)\b)", re.IGNORECASE)
_ASKS_USER = re.compile(r"^\W*(?:\w+\W+){0,2}?(?:are|were|did|do|have|will|can|could) you\b", re.IGNORECASE)
_POLAR = re.compile(
    r"\W*(?:(?:and|also|but|so)\s+)?(?:is|are|was|were|do|does|did|has|have|can|will|could|would)\s+(?!(?:you|we|i)\b)", re.IGNORECASE)
_HEDGES = re.compile(r"\b(?:thinks?|believes?|hopes?|expects?|estimates?|tries|aims?|assumes?|unsure|uncertain|approximately|about|around)\b", re.IGNORECASE)

# "Wait, no": about whatever was said just before.
_NOT_THAT = re.compile(
    r"\bwait,?\s+no\b|\bno,?\s+wait\b|\b(?:actually|sorry),?\s+no\b|\bscratch that\b"
    r"|\bthat(?:['’]s| is| was) (?:wrong|not right|incorrect)\b", re.IGNORECASE)
_TAKES_BACK = re.compile(
    r"\b(?:wrong|incorrect|mistaken|a mistake|untrue|inaccurate|retract|withdraw|take (?:that |it )?back)\b", re.IGNORECASE)
_DENIAL_WORDS = frozenset(same_word(word) for word in instructions.tokens(
    "actually wrong incorrect mistaken mistake untrue inaccurate retract withdraw forget ignore figure number claim fact sorry true never now"))
# An answer to a question. "Sure" and "of course" may open a promise to do it, so they do not say that it is done.
_YES = re.compile(
    r"^\W*(?:(?:yes|yep|yeah|yup)\b|(?:correct|confirmed|exactly)(?=\W*$|\s*[,.;:!])|that['’]s right|that is right|(?P<weak>(?:sure|right|of course)\b))", re.IGNORECASE)
# All that may stand beside a "yes" that answers the question by itself. "Yes, next week" and "yes, I need to" say something else.
_ONLY_YES = re.compile(
    r"^\W*(?:(?:yes|yep|yeah|yup|correct|confirmed|exactly|right|sure|of course|indeed|absolutely|definitely|thanks?|thank you|thank (?:them|him|her)|please|both"
    r"|that(?:['’]s| is) (?:right|correct|true|fine)|(?:it|they|he|she) (?:is|was|has|did|are|were|have)|(?:we|i) (?:did|have|do|am|are)|say (?:so|yes)|tell (?:them|him|her)(?: yes| so)?"
    r"|politely|nicely|warmly|briefly|all good)\b\W*)+$", re.IGNORECASE)
_YES_BUT = re.compile(
    r"\b(?:but|only|half|part\w*|not|no|never|unable|ask|check|will|going to|tomorrow|later|soon|maybe|perhaps|if|whether|until|except)\b|n['’]t\b|['’]ll\b", re.IGNORECASE)
# "Yes, that is correct" about the one thing the sender stated. A bare "yes" may open any kind of answer.
_AGREES = re.compile(
    r"\b(?:that|this|it)(?:['’]s|\s+is|\s+was)\s+(?:all\s+)?(?:correct|right|true|accurate)\b|^\W*(?:correct|exactly|confirmed)\W*$"
    r"|\byou(?:['’]re| are) (?:right|correct)\b|\b(?:i|we)(?: can)? confirm (?:that|this|it)\W*$", re.IGNORECASE)


def _words(text: str) -> frozenset:
    """Content words in one common form, without figures."""
    text = re.sub(r"['’]s\b", "", text)
    found = {same_word(word) for word in instructions.tokens(text) if not word[0].isdigit() and "'" not in word and "’" not in word}
    found = {_SAME.get(word, word) for word in found if word not in instructions.SPOKEN_NUMBERS}
    return frozenset(found | {word for word in _OTHER_SCRIPT.findall(text) if _NON_LATIN.search(word)})


@dataclass(frozen=True)
class _Piece:
    """One thing somebody said, small enough to be either true or denied as a whole."""
    text: str
    sentence: str
    words: frozenset
    figures: frozenset
    denies: bool
    hedged: bool      # a guess or a condition
    settled: bool     # tells what is or was so, not what is asked or planned
    reported: bool = False    # someone else's words, or only a topic
    wish: bool = False        # what the user asks for
    taken_back: bool = False
    asked: bool = False       # part of a question
    times: frozenset = frozenset()
    done: frozenset = frozenset()   # what it says was done
    outdated: bool = False    # "rent was 900, now it is 950"


def _pieces(authority: Authority, sender: bool = False) -> List[_Piece]:
    found: List[_Piece] = []
    statements = authority.statements
    asking = {sentence: bool(_ASKS.search(sentence)) for sentence in {statement.sentence for statement in statements}}
    for position, statement in enumerate(statements):
        if not statement.by_user or statement.sentence.endswith("?") and not sender:
            continue  # The user asking about something does not say it is so.
        asks = asking[statement.sentence]
        wish = statement.requests and not statement.asserts and not REPORTED.search(statement.text)
        after = statements[position + 1:position + 2]
        withdrawn = bool(_TAKES_BACK.search(statement.text)) or any(  # "forget the 75 interviews, it was wrong"
            s.sentence == statement.sentence and _TAKES_BACK.search(s.text) and not _words(s.text) - _DENIAL_WORDS for s in after)
        for text in _PARTS.split(statement.text):
            words, figures = _words(text), instructions.amounts(text)
            if not words - _DENIAL_WORDS and figures and found:
                words |= found[-1].words  # "Budget: 2,000"
            found.append(_Piece(
                text=text, sentence=statement.sentence, words=words, figures=figures,
                denies=bool(_NEGATED.search(text)),
                hedged=bool(_IF.search(text)) if sender else statement.qualified or bool(_GUESSED.search(statement.sentence)),
                settled=statement.asserts and not asks and not FUTURE.search(text) and not _PLANNED.search(text) and not _IF.search(text)
                and not _UNFINISHED.search(text),
                reported=not statement.asserts and not sender and not wish, wish=wish and not sender, taken_back=withdrawn,
                asked=statement.sentence.endswith("?"), times=frozenset(instructions.times(text)),
                done=_done_words(text), outdated=bool(re.search(r"\b(?:was|were|used to)\b", text, re.IGNORECASE)
                                                      and re.search(r"\bnow\b", statement.sentence, re.IGNORECASE) and not re.search(r"\bnow\b", text, re.IGNORECASE))))
    return found


def _done_words(text: str) -> frozenset:
    return frozenset(_SAME.get(word, word) for word in (
        same_word(instructions._stem(raw)) for raw in re.findall(r"[a-z]+", text.lower()) if _DONE_FORM.search(raw)))


@dataclass(frozen=True)
class _Claim:
    text: str
    words: frozenset
    figures: frozenset
    denies: bool
    hedged: bool
    happened: bool
    reported: bool
    wishes: bool
    unsure: bool
    verbs: frozenset      # what is said to have happened
    times: frozenset
    names: frozenset

    @classmethod
    def read(cls, text: str) -> "_Claim":
        about_others = re.sub(r"\b(?:the\s+)?(?:user|sender)(?:['’]s)?\s+\w+", " ", text, flags=re.IGNORECASE)
        words = _words(text)
        happened = list(_HAPPENED.finditer(text))
        return cls(
            text=text, words=words - _FRAME or words, figures=instructions.amounts(text),
            denies=bool(_NEGATED.search(text)), hedged=bool(QUALIFIED.search(text) or _HEDGES.search(text)),
            happened=bool(happened) and not _STILL_TO_COME.search(text) and not _SENDER_ASKS.search(text)
            and not re.search(r"\b(?:asked|requested|invited)\b", text, re.IGNORECASE),
            reported=bool(REPORTED.search(about_others)), wishes=bool(_WISHES.search(text)), unsure=bool(_UNSURE.search(text)),
            verbs=frozenset().union(*(_done_words(next(filter(None, match.groupdict().values()), "")) for match in happened)),
            times=frozenset(instructions.times(text)), names=frozenset(_NAME.findall(text)) - {"I", "The"})


def _usable(claim: _Claim, pieces: List[_Piece], sender: bool) -> List[_Piece]:
    usable = []
    for piece in pieces:
        if piece.denies and not claim.denies:
            continue
        if piece.hedged and not claim.hedged or piece.outdated and not re.search(r"\b(?:was|were|used to)\b", claim.text, re.IGNORECASE):
            continue
        if any(len(pair & claim.words) == 1 and pair & piece.words == pair - claim.words for pair in _OPPOSITES):
            continue
        unsure = claim.unsure and _UNSURE.search(piece.text)  # "I don't know whether it was approved"
        if not unsure and (piece.reported and not claim.reported or piece.wish and not claim.wishes):
            continue
        if claim.happened and not claim.denies and not piece.settled and not (piece.reported and claim.reported):
            continue
        # A question does not answer itself: "is the room free on Friday?" does not say that it is, and "are you joining
        # the 4pm call?" says there is a call, not that the user is joining it.
        if sender and piece.asked and piece.words and (
                len(piece.words & claim.words) >= 0.5 * len(piece.words - _FRAME) and _POLAR.match(piece.text)
                or _ABOUT_USER.match(claim.text) and _ASKS_USER.match(piece.text)):
            continue
        usable.append(piece)
    if claim.denies and not any(piece.denies and piece.words & claim.words for piece in usable):
        return []
    return usable


def _holds(claim: _Claim, piece: _Piece, figure: str, pieces: List[_Piece]) -> bool:
    """Whether the piece gives this figure for the matter of the claim, and not as the whole of which a part is meant."""
    if figure not in piece.figures or claim.words and not piece.words & claim.words:
        return False
    if any(other.figures - piece.figures and other.words & claim.words - piece.words for other in pieces if other.sentence == piece.sentence):
        return False  # "The kitchen costs 8,000 and the bathroom 5,000."
    for match in _PART_OF.finditer(piece.text):
        if not re.search(r"\b(?:total|altogether|planned|of)\b", claim.text, re.IGNORECASE) and figure in instructions.amounts(match["whole"]) and not instructions.amounts(match["part"]) & claim.figures:
            return False
    return not any(figure in instructions.amounts(match["old"]) and not instructions.amounts(match["new"]) & claim.figures
                   for match in _FROM_TO.finditer(piece.text))


def _share(claim: _Claim, pieces: List[_Piece]) -> float:
    """How much of the claim these pieces say. Zero when a figure is missing or belongs to something else."""
    if any(not any(_holds(claim, piece, figure, pieces) for piece in pieces) for figure in claim.figures):
        return 0.0
    if not claim.words:
        return 1.0 if claim.figures else 0.0
    said = frozenset().union(*(piece.words for piece in pieces)) if pieces else frozenset()
    if len(claim.words) <= 2 and len(pieces) > 1 and not claim.figures:
        # "Ravi is ill and Priya is on leave" does not say that Priya is ill.
        said = max((piece.words & claim.words for piece in pieces), key=len)
    return len(claim.words & said) / len(claim.words)


def _details_given(claim: _Claim, pieces: List[_Piece], anywhere: str) -> bool:
    """What may never be put down to rewording: the thing that happened, a date and a name."""
    said = frozenset().union(*(piece.words for piece in pieces)) if pieces else frozenset()
    days = frozenset().union(*(piece.times for piece in pieces)) if pieces else frozenset()
    if claim.happened and not claim.denies and not claim.verbs <= frozenset().union(*(piece.done for piece in pieces if piece.settled or piece.reported)):
        return False
    return claim.times <= days and all(re.search(rf"\b{re.escape(name)}\b", anywhere, re.IGNORECASE) for name in claim.names)


def _taken_back(claim: _Claim, pieces: List[_Piece]) -> bool:
    """The user said so and later denied it, or denied it and never said otherwise."""
    if claim.denies or _TAKES_BACK.search(claim.text):
        return False
    denied, before = False, None
    for piece in pieces:
        if piece.reported:
            continue
        if _NOT_THAT.search(piece.text) and before and before.words & claim.words:
            denied = True
            continue
        before = piece
        words = piece.words - _DENIAL_WORDS
        about = words <= claim.words and (len(words) >= SUPPORT * len(claim.words) or bool(piece.figures & claim.figures))
        if piece.figures and claim.figures and not piece.figures & claim.figures:
            about = False
        if about and (piece.denies or piece.taken_back):
            denied = not any(d.kind == "prohibition" for d in instructions.directives(piece.text))  # "do not mention it"
        elif piece.words and _share(claim, _usable(claim, [piece], False)) >= SUPPORT:
            denied = False
    return denied


class Provenance:
    """Both people's words, read once per turn, ready to be asked about facts."""

    def __init__(self, granted: Authority, sender_text: str):
        self._granted = granted
        self._mine = _pieces(granted)
        self._theirs = _pieces(Authority([Said(re.sub(r"[\"“”]", " ", sender_text), may_authorise=False)]), sender=True)
        self._mine_text = " ".join(statement.text for statement in granted.statements if statement.by_user)
        self._sender_text = sender_text
        self._questions = [sentence for sentence in instructions.sentences(sender_text) if sentence.endswith("?")]

    def source_of(self, text: str, claimed: str) -> str:
        """"user", "sender" or "assumed". `claimed` only settles it when both people said it."""
        claim = _Claim.read(text)
        by_sender = self._supports(claim, self._theirs, self._sender_text, sender=True)
        if _taken_back(claim, self._mine):
            # The sender may still have said it, but not for the user: "you confirmed it", "I never did".
            return SENDER if by_sender and not _ABOUT_USER.match(text) else ASSUMED
        by_user = self._supports(claim, self._mine, self._mine_text) or self._confirmed(claim) or self._answers(claim)
        if by_user and by_sender:
            return claimed if claimed in (USER, SENDER) else USER
        return USER if by_user else SENDER if by_sender else ASSUMED

    @staticmethod
    def _supports(claim: _Claim, pieces: List[_Piece], text: str, sender: bool = False) -> bool:
        usable = _usable(claim, pieces, sender)
        if _share(claim, usable) < SUPPORT or not _details_given(claim, usable, text):
            return False
        # "She started a new job as operations manager": a detail nobody gave, attached to something true.
        for detail in _ATTACHED.split(claim.text)[1:]:
            words = _words(detail) - _FRAME
            if len(words) >= 2 and not any(words & piece.words for piece in usable):
                return False
        # "The report is late because of a strike" says two things, and each needs support.
        parts = [part for part in _REASON.split(claim.text) if _words(part) - _FRAME]
        return len(parts) < 2 or all(_share(part, _usable(part, pieces, sender)) >= SUPPORT for part in map(_Claim.read, parts))

    def _answers(self, claim: _Claim) -> bool:
        """An answer leans on the question ("yes joining" after "are you joining the 4pm call?") and a correction on what
        is corrected ("it was 2021" after "as you joined in 2019")."""
        own = _usable(claim, self._mine, False)
        topic = own + [piece for piece in self._theirs if piece.asked]
        mine = replace(claim, figures=claim.figures & instructions.amounts(self._granted.said))
        if not claim.happened and _share(mine, own) >= 0.5 and _share(claim, topic) >= SUPPORT:
            return _details_given(claim, topic, f"{self._mine_text} {self._sender_text}")
        both = own + self._theirs
        return bool(claim.figures) and _share(claim, own) > 0 and _share(replace(claim, figures=frozenset()), both) >= SUPPORT \
            and _details_given(claim, both, f"{self._mine_text} {self._sender_text}")

    def _confirmed(self, claim: _Claim) -> bool:
        """The user agrees to the one thing the sender asked or stated. With several it takes a word of theirs to tell which."""
        if not claim.denies and any(piece.denies and piece.words & claim.words for piece in self._mine):
            return False  # "Yes, but not by Friday."
        def is_in(text: str) -> bool:
            return bool(claim.words) and claim.words <= _words(text) | _FRAME and claim.figures <= instructions.amounts(text)
        stated = _words(self._granted.said) & claim.words
        for statement in self._granted.statements:
            yes = _YES.match(statement.text) if statement.asserts else None
            if not yes or claim.happened and yes["weak"]:
                continue
            # "Yes" answers the only question there is, unless the rest of what they say takes something back...
            if len(self._questions) == 1 and is_in(self._questions[0]) and _ONLY_YES.match(statement.sentence) \
                    and not any(later.by_user and (later.refuses or _YES_BUT.search(later.text)) for later in self._granted.statements):
                return True
            # ("Yes, we booked it" says what was done in their own words.)
            if len(self._questions) == 1 and is_in(self._questions[0]) and claim.happened and claim.verbs \
                    and claim.verbs <= frozenset().union(*(piece.done for piece in self._mine if piece.settled and not piece.denies)):
                return True
            # ...and "yes, I can present" picks the question about presenting out of several.
            picked = [question for question in self._questions if stated & _words(question)]
            if stated and not claim.happened and len(picked) == 1 and is_in(picked[0]) and not _YES_BUT.search(statement.sentence):
                return True
        points = [sentence for sentence in instructions.sentences(self._sender_text)
                  if len(_words(sentence) - _FRAME) >= 2 or instructions.amounts(sentence)]
        return len(points) == 1 and is_in(points[0]) and any(s.asserts and _AGREES.search(s.text) for s in self._granted.statements)


def source_of(text: str, claimed: str, granted: Authority, sender_text: str) -> str:
    """One fact by itself. For a whole ledger, build Provenance once."""
    return Provenance(granted, sender_text).source_of(text, claimed)


def still_used(fact: str, reply: str, proposed: List[str]) -> bool:
    """Whether an unconfirmed item still matters: the reply says something like it, or the AI brought it up again."""
    words = _words(fact) - _FRAME
    near = [*instructions.sentences(reply), *proposed]
    return any(words and len(words & _words(text)) / len(words) >= 0.5 for text in near)


def find_equal(text: str, others: List[str]) -> Optional[str]:
    return next((other for other in others if instructions.equivalent(text, other)), None)
