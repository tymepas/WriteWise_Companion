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
# The same change in other words (Stage 3). The key is the form a word has once it is read (stemmed, then brought to
# its common form). Each direction keeps a form of its own, so that _OPPOSITES can still tell them apart.
_SAME.update({same_word(instructions._stem(a)): same_word(instructions._stem(b)) for a, b in {
    "raised": "increase", "raise": "increase", "rose": "increase", "risen": "increase", "grew": "increase", "grown": "increase",
    "grow": "increase", "growth": "increase",
    "lowered": "decrease", "reduced": "decrease", "fell": "decrease", "fallen": "decrease", "dropped": "decrease", "shrank": "decrease",
}.items()})


def _form(word: str) -> str:
    word = same_word(word)
    return _SAME.get(word, word)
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
_OPPOSITES = [frozenset(_form(word) for word in instructions.tokens(pair)) for pair in (
    "open closed", "open shut", "available unavailable", "high low", "early late", "increased decreased", "increase reduce", "rose fell",
    "accepted rejected", "approved rejected", "approved declined", "included excluded", "won lost", "cheap expensive", "free paid",
    "bought sold", "started finished", "first last", "more less", "opened closed", "hired fired", "passed failed", "safe unsafe",
    # Stage 3: a change against no change, a post that is filled against one that is open, and the like.
    "increased flat", "increased unchanged", "increased stable", "decreased flat", "decreased unchanged", "decreased stable",
    "filled open", "filled vacant", "holiday ill", "holiday sick", "above below", "before after", "profit loss", "gain loss",
    "inclusive exclusive", "included extra", "present absent", "inside outside", "on off")]
# The same relation the other way round, which shares every word (Stage 3). Each is read on the text, because the words
# that carry it ("only", "until", "plus") are too common to count as content.
_ONLY = re.compile(r"\b(?:only|just|solely|alone|nobody but|no one but|except)\b", re.IGNORECASE)
_EVERYONE = re.compile(r"\b(?:everyone|everybody|anyone|anybody|all|every|whole)\b", re.IGNORECASE)
_BEGINS = re.compile(r"\b(?:starts?|begins?|started|began|opens? on|opened on)\b", re.IGNORECASE)
_ENDS = re.compile(r"\b(?:until|till|ends?|ended|runs? (?:until|to))\b", re.IGNORECASE)
# "28 are left", "left to do": not "she left the keys at the door".
_REMAINS = re.compile(
    r"\b(?:remaining|remain|remains|to do|to go|outstanding|still (?:has|have|needs?|to)|yet to)\b|\bleft(?=\W*$|\s+(?:to (?:do|go)|over)\b)",
    re.IGNORECASE)
_NOT_DONE = re.compile(r"\b(?:still|owe\w*|due|overdue|pending|missing|unpaid|open|not yet|yet|needs? to|ha(?:ve|s) to|waiting)\b", re.IGNORECASE)
_TAX = r"(?:tax|taxes|gst|vat|delivery|shipping|postage)"
_TAX_IN = re.compile(rf"\b(?:includ\w+|inclusive of|with)\s+(?:the\s+|all\s+)?{_TAX}\b|\b{_TAX}\s+(?:is |are )?includ\w+", re.IGNORECASE)
_TAX_OUT = re.compile(
    rf"\b(?:plus|excluding|exclusive of|before|without|not including)\s+(?:the\s+)?{_TAX}\b|\b{_TAX}\s+(?:is |are )?(?:extra|excluded|not included|on top)\b",
    re.IGNORECASE)
# "1,400 plus 200 for delivery": the 200 is the delivery, so the 1,400 is not.
_FOR_WHAT = re.compile(r"(?P<amount>\S*\d[\d.,]*)\s+(?:\w+\s+)?for\s+(?:the\s+)?(?P<what>[a-z]+)", re.IGNORECASE)
_PERSON = re.compile(r"\b[A-Z][a-z]+\b")
_NOT_A_PERSON = frozenset("The We I It They He She You Only Everyone Yes No Not Our My Your Their This That There Sales".split())


# What holds both ways round: "Ben met Carla" is "Carla met Ben".
_BOTH_WAYS = re.compile(r"\b(?:met|meets?|meeting|married|spoke with|talked to|talked with|agreed with)\b", re.IGNORECASE)
_RELATIONS: dict = {}  # text -> what it says about these relations. Each fact is compared with every piece of both texts.


def _relations(text: str) -> tuple:
    if text not in _RELATIONS:
        if len(_RELATIONS) >= 4096:
            _RELATIONS.clear()
        _RELATIONS[text] = (
            bool(_EVERYONE.search(text)), bool(_ONLY.search(text)), bool(_BEGINS.search(text)), bool(_ENDS.search(text)),
            bool(_TAX_IN.search(text)), bool(_TAX_OUT.search(text)), bool(_REMAINS.search(text)), bool(_NOT_DONE.search(text)),
            # "Ben got the file from Carla" and "Carla sent Ben the file" name the two the other way round and agree.
            bool(re.search(r"\b(?:by|from)\b", text)), tuple(name for name in _PERSON.findall(text) if name not in _NOT_A_PERSON),
            bool(_BOTH_WAYS.search(text)))
    return _RELATIONS[text]


def _other_way_round(claim_text: str, piece_text: str) -> bool:
    """Whether the piece says something that only looks like the claim: the same words in another relation."""
    everyone, only, begins, ends, tax_in, tax_out, remains, _, by, names, both_ways = _relations(claim_text)
    everyone2, only2, begins2, ends2, tax_in2, tax_out2, remains2, not_done2, by2, names2, both_ways2 = _relations(piece_text)

    def differs(a, b, a2, b2):  # the claim says a and not b, the piece says b and not a
        return a and not b and b2 and not a2
    if differs(everyone, only, everyone2, only2) or differs(only, everyone, only2, everyone2) or differs(begins, ends, begins2, ends2) \
            or differs(ends, begins, ends2, begins2) or differs(tax_in, tax_out, tax_in2, tax_out2) or differs(tax_out, tax_in, tax_out2, tax_in2):
        return True
    if remains and not remains2 and not not_done2:
        return True   # "we did 28" does not say that 28 are left
    # "Carla is covering for Ben" is not "Ben is covering for Carla", unless one of them is turned round with "by".
    theirs = [name for name in names2 if name in names]
    ours = [name for name in names if name in theirs]
    return len(set(ours)) >= 2 and len(ours) == len(theirs) and ours != theirs and by == by2 and not (both_ways and both_ways2)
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
    r"\b(?:need|needs|have|has|must|should|ought|want|wants|plan|plans|due|request|propose|ask|about|ready|hope|hopes|hoping|intend|intends|aim|aims"
    r"|expect|expects|going|trying|try|wish|wishes)\s+to\b|\bto be\b|^\W*(?:request|propose|ask|offer)\b"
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
# Words that repeat a statement without making it: a doubt, or the one thing that is left out of "everything is right".
_DOUBTED = re.compile(r"\b(?:doubt\w*|not (?:so |quite |really )?(?:sure|certain|convinced)|unsure|uncertain|unlikely|wonder\w*|question(?:s|ed|ing)?"
                      r"|except(?: for)?|apart from|other than|aside from)\b", re.IGNORECASE)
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


_AT_MOST = re.compile(r"\b(?:at (?:the )?most|up to|no more than|not more than|max\.?)(?=\W|$)", re.IGNORECASE)
_AT_LEAST = re.compile(r"\b(?:at (?:the )?least|no less than|not less than|min\.?)(?=\W|$)", re.IGNORECASE)
# "The parcel was damaged when it got here" tells what was so. It hangs on nothing.
_PAST_WHEN = re.compile(r"\bwhen\s+(?:it|they|he|she|we|i|the \w+)\s+(?:got|arrived|came|was|were|did|had|went|left|opened|started|\w+ed)\b", re.IGNORECASE)


def _words(text: str) -> frozenset:
    """Content words in one common form, without figures."""
    text = re.sub(r"['’]s\b", "", text)
    text = _AT_LEAST.sub(" minimum ", _AT_MOST.sub(" maximum ", text))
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
    message: int = 0          # which of the user's texts it comes from
    first: bool = False       # the first piece of its sentence
    correcting: bool = False  # its sentence is offered as a correction: "sorry, it was 104"


def _pieces(authority: Authority, sender: bool = False) -> List[_Piece]:
    found: List[_Piece] = []
    statements = authority.statements
    origins = getattr(authority, "origins", None) or [0] * len(statements)
    asking = {sentence: bool(_ASKS.search(sentence)) for sentence in {statement.sentence for statement in statements}}
    # Asked once for each sentence, not once for each of its clauses: dictated text may be one very long sentence.
    judging = {sentence: bool(instructions._NOT_AN_ERROR.search(sentence)) for sentence in asking}
    correcting = {sentence: bool(_CORRECTS.search(sentence)) for sentence in asking} if not sender else {}
    seen = set()
    for position, statement in enumerate(statements):
        if not statement.by_user or statement.sentence.endswith("?") and not sender:
            continue  # The user asking about something does not say it is so.
        asks = asking[statement.sentence]
        wish = statement.requests and not statement.asserts and not REPORTED.search(statement.text)
        after = statements[position + 1:position + 2]
        # "It is wrong of them to ignore three reminders" judges them. It takes nothing back.
        mistake = not judging[statement.sentence]
        withdrawn = mistake and (bool(_TAKES_BACK.search(statement.text)) or any(  # "forget the 75 interviews, it was wrong"
            s.sentence == statement.sentence and _TAKES_BACK.search(s.text) and not _words(s.text) - _DENIAL_WORDS for s in after))
        for text in _PARTS.split(statement.text):
            words, figures = _words(text), instructions.amounts(text)
            if not words - _DENIAL_WORDS and figures and found:
                words |= found[-1].words  # "Budget: 2,000"
            found.append(_Piece(
                text=text, sentence=statement.sentence, words=words, figures=figures,
                denies=bool(_NEGATED.search(text)),
                hedged=bool(_IF.search(text)) if sender else (
                    statement.qualified and bool(QUALIFIED.search(_PAST_WHEN.sub(" ", statement.sentence))) or bool(_GUESSED.search(statement.sentence))),
                settled=statement.asserts and not asks and not FUTURE.search(text) and not _PLANNED.search(text) and not _IF.search(text)
                and not _UNFINISHED.search(text),
                reported=not statement.asserts and not sender and not wish, wish=wish and not sender, taken_back=withdrawn,
                asked=statement.sentence.endswith("?"), times=frozenset(instructions.times(text)),
                done=_done_words(text), outdated=bool(re.search(r"\b(?:was|were|used to)\b", text, re.IGNORECASE)
                                                      and re.search(r"\bnow\b", statement.sentence, re.IGNORECASE) and not re.search(r"\bnow\b", text, re.IGNORECASE)),
                message=origins[position], first=(origins[position], statement.sentence) not in seen,
                correcting=correcting.get(statement.sentence, False)))
            seen.add((origins[position], statement.sentence))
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
            and not re.search(r"\b(?:asked|requested|invited)\b", text, re.IGNORECASE) and not _IF.search(text),
            reported=bool(REPORTED.search(about_others)), wishes=bool(_WISHES.search(text)), unsure=bool(_UNSURE.search(text)),
            verbs=frozenset().union(*(_done_words(next(filter(None, match.groupdict().values()), "")) for match in happened)),
            times=frozenset(instructions.times(text)), names=frozenset(_NAME.findall(text)) - {"I", "The"})


_ASKS_TO_CONFIRM = re.compile(r"\b(?:confirm|verify|check|tell (?:me|us)|let (?:me|us) know)\b[^?]*\b(?:that|whether|if)\b", re.IGNORECASE)


def _usable(claim: _Claim, pieces: List[_Piece], sender: bool) -> List[_Piece]:
    usable = []
    # The pairs of opposites of which the claim holds one word, worked out once and not for every piece.
    opposites = [(pair, pair - claim.words) for pair in _OPPOSITES if len(pair & claim.words) == 1]
    for piece in pieces:
        if piece.denies and not claim.denies:
            continue
        if piece.hedged and not claim.hedged or piece.outdated and not re.search(r"\b(?:was|were|used to)\b", claim.text, re.IGNORECASE):
            continue
        if any(pair & piece.words == other for pair, other in opposites):
            continue
        if piece.words & claim.words and _other_way_round(claim.text, piece.text):
            continue
        # A question that asks for confirmation states nothing: "could you confirm that Omar will lead the project?"
        if sender and piece.asked and not claim.reported and len(piece.sentence) < 600 and _ASKS_TO_CONFIRM.search(piece.sentence) \
                and not _SENDER_ASKS.search(claim.text):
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
    for match in _FOR_WHAT.finditer(piece.text):
        named = _form(instructions._stem(match["what"].lower()))
        if named in claim.words and figure not in instructions.amounts(match["amount"]) and instructions.amounts(match["amount"]):
            return False  # the claim is about the delivery, and the delivery has a figure of its own here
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


# What the user's words, read in order, leave of something they said.
SAID, WITHDRAWN, PENDING = "said", "withdrawn", "pending"
# How many statements the reply is compared with for "you took this back". A bound on work, far above ordinary use.
MAX_STATEMENTS = 40
# Why a fact waits for the user: "ignore that" after several things were said, or words that may mean "it is wrong"
# as well as "leave it out of the reply".
WHICH, WRONG_OR_LEFT_OUT = "which", "wrong_or_left_out"

# "Sorry, it was 104 tickets": the figure or the date is new and the rest is the same statement.
_CORRECTS = re.compile(
    r"^\W*(?:sorry|actually|correction|oops|whoops|wait|no\b|my (?:mistake|bad|error))|\bi meant\b|\bshould (?:be|have been|read|say)\b",
    re.IGNORECASE)
_ADDS = re.compile(r"\b(?:more|another|additional|extra|also|further|plus|as well|too|other|second|third|next|then|later)\b", re.IGNORECASE)
_FILLER = frozenset(same_word(word) for word in instructions.tokens("part bit thing one point detail whole"))


def _matter(words: frozenset) -> frozenset:
    return words - _DENIAL_WORDS - _FRAME


def _says(claim: _Claim, piece: _Piece) -> bool:
    """Whether this piece of the user's words states the claim."""
    # "I doubt the fire inspection is done" repeats the words and does not say it.
    return bool(piece.words) and not piece.denies and not _DOUBTED.search(piece.sentence) and _share(claim, _usable(claim, [piece], False)) >= SUPPORT


def _names(topic: str, words: frozenset) -> bool:
    """Whether every word that names the topic belongs to these words. Sharing a word is not enough."""
    named = _matter(_words(topic)) - _FILLER
    return bool(named) and named <= words


def _unit_before(pieces: List[_Piece], index: int) -> List[_Piece]:
    """What "that" points at: the sentence before in the same text, or else the user's text before this one."""
    here = pieces[index]
    same = [p for p in pieces[:index] if p.message == here.message and p.sentence != here.sentence]
    if same:
        return [p for p in same if p.sentence == same[-1].sentence]
    earlier = [p for p in pieces[:index] if p.message < here.message]
    return [p for p in earlier if p.message == earlier[-1].message] if earlier else []


def _corrects(claim: _Claim, piece: _Piece, pieces: List[_Piece], index: int) -> bool:
    """A new figure or date for the same statement, given as a correction and not as something more."""
    new_figure = bool(piece.figures and claim.figures) and not piece.figures & claim.figures
    new_date = bool(piece.times and claim.times) and not piece.times & claim.times
    if not (new_figure or new_date) or piece.denies or not piece.correcting or _ADDS.search(piece.text):
        return False
    rest = _matter(piece.words) - _words(" ".join(piece.times))
    # "Sorry, it was 104": with no word of its own it is about what was said just before.
    return rest <= claim.words and (bool(rest) or any(_says(claim, other) for other in _unit_before(pieces, index)))


def _may_change_a_standing(piece: _Piece) -> bool:
    """Whether this piece could take something back at all. Most of what a user writes cannot, and is not walked through."""
    return piece.denies or piece.taken_back or bool(_NOT_THAT.search(piece.text)) or piece.correcting \
        or piece.first and bool(instructions.take_backs(piece.sentence))


def _about_something_else(piece: _Piece) -> bool:
    """"Scratch that, make it shorter" is about the draft, and "that was wrong of them" about somebody else: neither takes
    back what the user said before."""
    return bool(instructions._NOT_AN_ERROR.search(piece.sentence)) or len(piece.sentence) < 600 and bool(instructions.directives(piece.sentence))


def _standing(claim: _Claim, pieces: List[_Piece]) -> tuple:
    """(state, question, resolved) for something the user may have said.

    state: SAID, WITHDRAWN (they took it back and did not say it again), PENDING (they may have taken it back, and the
    words do not settle it) or None when they never said anything about it. question: why it is pending.
    resolved: it was pending and the user's later words settled it in its favour.
    """
    if claim.denies or _TAKES_BACK.search(claim.text):
        return None, None, False
    state, question, unit, resolved, before, handled, raised = None, None, [], False, None, None, None
    for index, piece in enumerate(pieces):
        if piece.reported:
            continue
        if piece.first:
            for meant in instructions.take_backs(piece.sentence):
                pointed = _unit_before(pieces, index) if meant.points_back else []
                covered = any(_says(claim, other) for other in pointed) if meant.points_back else _names(meant.topic, claim.words)
                several = len({other.text for other in pointed if _matter(other.words)}) > 1
                # "Leave it out", "it was wrong", right after the words that left it open: the answer to that question.
                answers = state == PENDING and question == WRONG_OR_LEFT_OUT and meant.points_back \
                    and bool(pointed) and all(other.message == raised for other in pointed)
                if meant.kind == instructions.KEEP:
                    if state == PENDING:
                        state, resolved = SAID, True   # "both are right": the question is answered, nothing was taken back
                    continue
                if meant.kind == instructions.MEANT:
                    # Only an answer to "which one did you mean?". By itself it takes nothing back.
                    if state == PENDING and question == WHICH:
                        if covered:
                            state, resolved, handled = WITHDRAWN, False, (piece.message, piece.sentence)
                        elif any(_names(meant.topic, other.words) for other in unit):
                            state, resolved = SAID, True
                    continue
                if answers:
                    covered, several = True, False
                if covered:
                    handled = (piece.message, piece.sentence)
                    if meant.kind == instructions.OMIT:
                        if state == PENDING and question == WRONG_OR_LEFT_OUT:
                            state, resolved = SAID, True   # "just leave it out": it is not wrong
                    elif meant.kind == instructions.WITHDRAW and not several:
                        state, resolved = WITHDRAWN, False
                    elif state != WITHDRAWN:
                        state, question, unit, raised = PENDING, WHICH if several else WRONG_OR_LEFT_OUT, pointed, piece.message
                elif state == PENDING and question == WHICH and meant.kind == instructions.WITHDRAW and not meant.points_back \
                        and any(_names(meant.topic, other.words) for other in unit):
                    state, resolved = SAID, True           # they have said which one was meant, and it was another
        mine = handled == (piece.message, piece.sentence)
        if _NOT_THAT.search(piece.text) and before and before.words & claim.words and not mine and not _about_something_else(piece):
            state, resolved = WITHDRAWN, False
            continue
        before = piece
        words = _matter(piece.words)
        about = words <= claim.words and (len(words) >= SUPPORT * len(claim.words) or bool(piece.figures & claim.figures))
        if piece.figures and claim.figures and not piece.figures & claim.figures:
            about = False
        if about and (piece.denies or piece.taken_back):
            # "Do not mention it" leaves it out of the reply. It neither takes the fact back nor gives it again.
            if not any(d.kind == "prohibition" for d in instructions.directives(piece.text)):
                state, resolved = WITHDRAWN, False
        elif _corrects(claim, piece, pieces, index):
            state, resolved = WITHDRAWN, False
        elif state == PENDING and question == WHICH and (piece.denies or piece.taken_back) and words and any(
                words <= other.words and len(words) >= SUPPORT * len(_matter(other.words)) for other in unit):
            state, resolved = SAID, True   # they denied another of the things "that" could have meant
        elif not mine and piece.words and not _DOUBTED.search(piece.sentence) and _share(claim, _usable(claim, [piece], False)) >= SUPPORT:
            state, resolved = SAID, resolved or state == PENDING   # said again. "I doubt that ..." does not say it
    return state, question, resolved


def _taken_back(claim: _Claim, pieces: List[_Piece]) -> bool:
    """The user said so and later denied it, or denied it and never said otherwise."""
    return _standing(claim, pieces)[0] == WITHDRAWN


class Provenance:
    """Both people's words, read once per turn, ready to be asked about facts."""

    def __init__(self, granted: Authority, sender_text: str, newest: Optional[int] = None):
        """`newest`: the position, among the user's texts, where their newest instruction starts (None on a first turn)."""
        self._granted = granted
        self._mine = _pieces(granted)
        self._newest = newest
        self._eventful = any(_may_change_a_standing(piece) for piece in self._mine)
        self._theirs = _pieces(Authority([Said(re.sub(r"[\"“”]", " ", sender_text), may_authorise=False)]), sender=True)
        self._mine_text = " ".join(statement.text for statement in granted.statements if statement.by_user)
        self._sender_text = sender_text
        self._questions = [sentence for sentence in instructions.sentences(sender_text) if sentence.endswith("?")]
        self._standing = {}

    @property
    def authority(self) -> Authority:
        """The user's statements these facts were read from, for whoever asks about permission in the same turn."""
        return self._granted

    def standing(self, text: str) -> tuple:
        """(state, question, resolved) for this fact, from the user's words alone: see _standing. Where nothing the
        user wrote can take anything back, the state is None: whether they said it is then source_of's question."""
        if text not in self._standing:
            self._standing[text] = _standing(_Claim.read(text), self._mine) if self._eventful else (None, None, False)
        return self._standing[text]

    def withheld(self, texts: List[str]) -> set:
        """Of these facts, the ones the user took back or may have taken back: not to be given to the AI as facts."""
        return {text for text in texts if self.standing(text)[0] in (WITHDRAWN, PENDING)} if self._eventful else set()

    def moved(self, text: str) -> Optional[str]:
        """WITHDRAWN or PENDING when the user's newest instruction is what took this back, or may have."""
        state = self.standing(text)[0]
        if self._newest is None or state not in (WITHDRAWN, PENDING):
            return None
        before = _standing(_Claim.read(text), [piece for piece in self._mine if piece.message < self._newest])[0]
        return state if before != state else None

    def _new(self) -> List[_Piece]:
        return [] if self._newest is None else [piece for piece in self._mine if piece.message >= self._newest]

    def left_out(self, text: str) -> bool:
        """Whether the user's newest instruction asks to leave this out of the reply, without saying that it is wrong."""
        words = _Claim.read(text).words
        return any(meant.kind == instructions.OMIT and not meant.points_back and _names(meant.topic, words)
                   for sentence in dict.fromkeys(piece.sentence for piece in self._new())
                   for meant in instructions.take_backs(sentence))

    def restated_now(self, text: str) -> bool:
        """Whether the user's newest instruction itself says this."""
        claim = _Claim.read(text)
        return any(_says(claim, piece) for piece in self._new() if not instructions.take_backs(piece.sentence))

    def statements(self) -> dict:
        """What the user said themselves and then took back (WITHDRAWN), or may have taken back (PENDING).

        Only statements that share a word with something that can take back, or stand right before it, are looked at:
        nothing else can have changed, and a long session is not read once for every sentence in it.
        """
        found = {WITHDRAWN: [], PENDING: []}
        if not self._eventful:
            return found
        touched, near = set(), set()
        for index, piece in enumerate(self._mine):
            if not _may_change_a_standing(piece):
                continue
            touched |= _matter(piece.words)
            backs = instructions.take_backs(piece.sentence) if piece.first else ()
            touched |= frozenset().union(*(_matter(_words(meant.topic)) for meant in backs)) if backs else frozenset()
            if any(meant.points_back for meant in backs) or _NOT_THAT.search(piece.text) or piece.correcting:
                near |= {id(other) for other in _unit_before(self._mine, index)} | {id(other) for other in self._mine[max(0, index - 1):index]}
        seen = set()
        for piece in self._mine:
            if piece.text in seen or not (piece.words & touched or id(piece) in near):
                continue
            if piece.denies or piece.reported or piece.wish or piece.asked or piece.taken_back or piece.hedged or FUTURE.search(piece.text) \
                    or len(_matter(piece.words)) + len(piece.figures) < 2 or instructions.take_backs(piece.sentence):
                continue
            seen.add(piece.text)
            state = _standing(_Claim.read(piece.text), self._mine)[0]
            if state in found and len(found[state]) < MAX_STATEMENTS:
                found[state].append(piece.text)
        return found

    def source_of(self, text: str, claimed: str) -> str:
        """"user", "sender" or "assumed". `claimed` only settles it when both people said it."""
        claim = _Claim.read(text)
        by_sender = self._supports(claim, self._theirs, self._sender_text, sender=True)
        if self.standing(text)[0] == WITHDRAWN:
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


def repeated_in(reply: str, statements: List[str]) -> List[tuple]:
    """(statement, sentence of the reply) where the reply says, in the user's voice, one of these statements again.

    Every word of the statement and its figures have to be there, and the place must not deny it: a reply that says
    "the inspection is not done" does not repeat "the inspection is done".
    """
    found = []
    for sentence in instructions.sentences(reply):
        if sentence.endswith("?"):
            continue
        clauses = [sentence] if not _NEGATED.search(sentence) else [
            clause for clause in re.split(r"[,;:](?!\d)|\s+(?:and|but|while|although|though)\s+", sentence) if not _NEGATED.search(clause)]
        for statement in statements:
            words, figures = _matter(_words(statement)), instructions.amounts(statement)
            if words and any(words <= _words(clause) and figures <= instructions.amounts(clause) for clause in clauses) \
                    and not any(sentence == other for _, other in found):
                found.append((statement, sentence))
    return found


def still_used(fact: str, reply: str, proposed: List[str]) -> bool:
    """Whether an unconfirmed item still matters: the reply says something like it, or the AI brought it up again."""
    words = _words(fact) - _FRAME
    near = [*instructions.sentences(reply), *proposed]
    return any(words and len(words & _words(text)) / len(words) >= 0.5 for text in near)


def find_equal(text: str, others: List[str]) -> Optional[str]:
    return next((other for other in others if instructions.equivalent(text, other)), None)
