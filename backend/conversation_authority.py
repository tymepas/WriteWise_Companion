"""Whether the user's own words authorise a commitment in the reply.

The only evidence is what the user typed or dictated and reviewed: the intention and the instructions,
oldest first. The context ledger, the drafts, the AI's notes and the sender's message are never
evidence, because the AI or a third party wrote them. The browser returns the ledger every turn, so a
"user" label on an entry proves nothing.

Not every sentence the user writes is permission either. Requests, refusals, conditions, guesses,
reassurance, quotations and what other people said or want are read as such. Statements are taken in
order and the latest clear one wins, so a commitment can be withdrawn or replaced.

English word patterns, not understanding. When in doubt the answer is "not authorised", which shows the
user a warning; it never blocks or changes a reply.
"""
import re
from dataclasses import dataclass
from typing import List, Optional, Set, Tuple

from conversation_instructions import NEGATION, sentences, times, tokens

# First-person promises: "we will", "I'll", "we guarantee", "will be delivered"...
COMMITMENT = re.compile(
    r"\b(?:we|i)(?:\s+will|\s+shall|['’]ll)\b"
    r"|\b(?:we|i)\s+(?:can\s+)?(?:confirm|guarantee|promise|commit|assure|undertake)\b"
    r"|\b(?:we\s+are|i\s+am|we['’]re|i['’]m)\s+(?:committed|going)\s+to\b"
    r"|\b(?:guaranteed?|rest assured|you have (?:my|our) word)\b"
    r"|\bwill\s+(?:(?:all|still|now|also|definitely|certainly|surely|soon|easily)\s+)*(?:be\s+)?(?:(?:all|fully)\s+)?"
    r"(?:completed?|delivered?|done|finish(?:ed)?|ready|resolved?|shipped|sent|paid|refunded|credited)\b",
    re.IGNORECASE,
)
# A promise that is declined is not a promise: "we will not be able to", "we cannot commit to".
DECLINED = re.compile(
    r"\b(?:will not|won['’]t|cannot|can['’]t|can not|unable|not able|not in a position|do not|don['’]t|not yet)\b",
    re.IGNORECASE,
)
# Any statement about what will happen, in the first person or not. Used for ledger entries, where a
# reworded promise ("to be completed by Monday") must not be shown as something the user said.
FUTURE = re.compile(
    r"\b(?:will|shall|going to|on track|the plan is to|(?:is|are) to be|(?:is|are) expected to)\b|['’]ll\b"
    r"|^\s*(?:confirm|promise|guarantee|commit to)\b(?!.*\b(?:whether|if|receipt)\b)"
    r".*\b(?:complet\w*|finish\w*|deliver\w*|refund\w*|payment)\b", re.IGNORECASE)

# The user asking for something is not the user promising it.
_REQUEST = re.compile(r"\b(?:request|ask(?:ing)?|extension|extend|propose|whether|see if|more time)\b", re.IGNORECASE)
# "Reassure them it will all be done on time" says how the reply should feel.
_REASSURE = re.compile(
    r"\b(?:re-?assur\w*|(?:not to|don['’]t|do not|no need to) worry|put (?:them|him|her) at ease"
    r"|calm (?:them|him|her)|set (?:their|his|her) mind)", re.IGNORECASE)
# What someone else said, wants or will do.
OTHERS = re.compile(
    r"\b(?:says|wants|expects|thinks|believes|assumes|insists|demands|claims|requires|hopes|according to)\b"
    r"|\b(?:they|he|she|you|clients|customers)\s+(?:(?:all|also|still|now|just|really)\s+)?"
    r"(?:want|expect|say|think|believe|assume|insist|demand|claim|require|hope|need|know|will|shall|must|should|would|said"
    r"|told|wrote|asked|promised|wanted|expected|are|is|were|was|have|has|had)\b"
    r"|\b(?:they|he|she|you)['’](?:ll|re|ve|d|s)\b"
    r"|\bthe (?:client|customer|sender|manager|supplier|vendor|agency|team lead)\s+"
    r"(?:will|shall|can|must|should|would|said|told|wrote|asked|promised|wanted|expected|is|was|has)\b"
    r"|(?<!\bi )(?<!\bwe )\b(?:said|wrote|told (?:me|us)|asked (?:me|us))\b", re.IGNORECASE)
# The narrower case of reported speech. "The client will pay on Friday" is the user's own statement about someone
# else; "the client says they will pay" is not the user's statement at all.
_REPORTED = re.compile(
    r"\b(?:says|claims|thinks|believes|assumes|insists|wants|expects|asks|demands|hopes|according to)\b"
    r"|\b(?:they|he|she|you|(?:the )?(?:clients?|customers?|sender|manager|supplier))\s+(?:(?:all|also|still|just)\s+)?"
    r"(?:say|said|think|thought|believe|claim|claimed|assume|assumed|want|wanted|expect|expected|ask|asked|told|wrote|insist"
    r"|demand|mentioned)\b|(?<!\bi )(?<!\bwe )\b(?:said|wrote|told (?:me|us)|asked (?:me|us))\b", re.IGNORECASE)
# Bringing a topic up without saying whether it is so: "about the call", "acknowledge the delay", "ask whether...".
_ONLY_MENTIONS = re.compile(
    r"^\W*(?:about|regarding|re|as for|concerning|acknowledge|address|respond|reply|answer|react)\b"
    r"|\b(?:whether|question|asking)\b|^\W*(?:ask|request)\b", re.IGNORECASE)
_NEGATED = re.compile(r"\b(?:not|no|never|none|without|cannot)\b|n['’]t\b", re.IGNORECASE)
_YES = re.compile(r"^\W*(?:(?:yes|yep|yeah|yup|sure|correct|confirmed|right|exactly|of course)\b|that['’]s right|that is right)",
                  re.IGNORECASE)
_REPORTS_AT_END = re.compile(r"\b(?:say|says|said|wrote|told (?:me|us)|asked|claims?|quote)\s*$", re.IGNORECASE)
# Conditions and guesses. They support a reply that carries a condition or a hedge of its own, and nothing firmer.
QUALIFIED = re.compile(
    r"\b(?:if|unless|provided|assuming|depending|depends|subject to|as long as|once|maybe|perhaps|possibly|probably|might"
    r"|could|hopefully|hope|hoping|think|believe|expect|try|trying|aim|aiming|ideally|for example|for instance|suppose"
    r"|what if|estimate)\b|\be\.g\.|(?<!\bby )(?<!\bin )(?<!\buntil )(?<!\bon )(?<!\d )\bmay\b(?!\s+\d)", re.IGNORECASE)
# What turns a statement into permission: a promise in the user's voice, or telling the reply to make one.
_GRANTS = re.compile(
    r"\b(?:will|shall|going to)\b|['’]ll\b|\b(?:confirm|commit|promise|guarantee|agree|undertake)\b"
    r"|\b(?:we|i)(?:\s+(?:are|am)|['’](?:re|m))\s+\w+ing\b|\b(?:is|are)\s+(?:coming|arriving|on (?:its|the|their) way)\b|\b(?:happy|glad|willing|ready|prepared)\s+to\b"
    r"|^\W*(?:(?:please|also|then|just|and|actually|now|instead)\s+)*(?:offer|accept|approve|refund|reimburse|send|share|schedule"
    r"|book|bring|give|provide|pay|deliver|arrange|waive|credit)\b", re.IGNORECASE)
# "I have to ask my manager" says what the user is going to do. With a date it is an obligation, not a promise:
# "we need to finish by Friday" does not authorise "we will finish by Friday".
_INTENDS = re.compile(r"\b(?:we|i)\s+(?:still\s+|also\s+)?(?:need|have)\s+to\b", re.IGNORECASE)
_PLEDGE = re.compile(r"\b(?:commit\w*|promis\w*|guarantee\w*|confirm\w*|agree\w*|pledge\w*|offer\w*)\b", re.IGNORECASE)
_WITHDRAWS = re.compile(
    r"\b(?:cancel|withdraw|retract|revoke|take back|scrap|forget|drop|remove|undo|no longer|rather not|instead of|rather than)\b",
    re.IGNORECASE)
_INABILITY = re.compile(r"\b(?:we|i)\s+(?:can['’]t|cannot|can not|won['’]t|will not|do not|don['’]t)\b", re.IGNORECASE)
_MOVES = re.compile(r"\b(?:change|move|push|shift|switch|swap)\b.*\b(?:to|for|with)\b", re.IGNORECASE)

# Words that name the act of committing, not what is committed to.
_PLEDGE_WORDS = frozenset(tokens(
    "commit committed committing commitment confirm confirmed promise promised guarantee guaranteed agree agreed pledge "
    "anything any deadline date timeline time yet fine okay actually instead now firm specific new longer cancel withdraw "
    "retract revoke forget drop remove rather something"))
_SAME_ACTION = {word: "complete" for word in (
    "complete", "complet", "completion", "finish", "finalise", "finalis", "finalize", "finaliz", "done", "conclude", "conclud")}

# A clause that does not start a statement of its own continues the one before it, with its "not",
# "they said" or "if": "do not say we will finish and deliver by Monday".
_OWN_START = re.compile(
    r"^(?:(?:please|then|also|actually|instead|just|now|so|ok|okay)\s+)*"
    r"(?:we|i|you|it|they|he|she|there|our|my|the|confirm|commit|promise|guarantee|agree|say|tell|add|state|mention|include|let"
    r"|ask|request|propose|make|keep|do|don['’]t|offer|send|share|thank|apologi[sz]e|explain|give)\b|^(?:we|i)['’]", re.IGNORECASE)
_QUOTED = re.compile(r"[\"“](?P<text>[^\"“”]{3,}?)[\"”]")
_TOLD_TO_SAY = re.compile(
    r"\b(?:say|add|write|include|reply|reply with|use|put|state|mention|tell (?:them|him|her))\b[^.!?\"“”]{0,30}$", re.IGNORECASE)


@dataclass(frozen=True)
class Said:
    """One instruction. `may_authorise` is False for text that cannot give permission: an instruction that
    came from an AI suggestion, or an intention whose later corrections can no longer be seen. Such text can
    still withhold permission. `by_user` is False when the AI wrote it or part of it."""
    text: str
    may_authorise: bool = True
    by_user: bool = True


@dataclass(frozen=True)
class _Statement:
    text: str
    raw: frozenset
    words: frozenset
    subject: frozenset
    times: frozenset
    refuses: bool
    requests: bool
    reassures: bool
    others: bool
    qualified: bool
    moves: bool
    grants: bool
    pledges: bool
    by_user: bool
    asserts: bool


def _action_words(text: str) -> Set[str]:
    return {_SAME_ACTION.get(word, word) for word in tokens(text)}


def _without_quotations(text: str) -> str:
    """Drop quoted speech, except words the user tells the reply to say."""
    def keep(match):
        before = text[:match.start()]
        return f" {match['text']} " if _TOLD_TO_SAY.search(before) and not OTHERS.search(before[-60:]) else " "
    return _QUOTED.sub(keep, text)


def _statements(said: Said) -> List[_Statement]:
    found = []
    for sentence in sentences(_without_quotations(said.text)):
        reassures = bool(_REASSURE.search(sentence))
        conditional = bool(re.match(r"\W*(?:if|unless|once|assuming|provided|suppose|for example|for instance|maybe|perhaps|hopefully|ideally)\b", sentence, re.IGNORECASE))
        previous: Optional[_Statement] = None
        reported = False
        for clause in re.split(r"[,;:]|\s+(?:and|but|then)\s+", sentence):
            clause = clause.strip()
            if not clause:
                continue
            when = frozenset(times(clause))
            continues = previous is not None and not _OWN_START.match(clause)
            # "tell them not to worry" refuses nothing.
            comforts = reassures and not when and not _PLEDGE.search(clause) and not _INABILITY.search(clause)
            intends = bool(_INTENDS.search(clause)) and not when
            words = frozenset(_action_words(clause))
            statement = _Statement(
                text=clause, raw=frozenset(tokens(clause)), words=words, times=when,
                # What it is about, without the pledge itself, the date and figures.
                subject=frozenset(word for word in words - _PLEDGE_WORDS - _action_words(" ".join(when))
                                  if not word.isdigit() and "'" not in word and "’" not in word),
                refuses=not comforts and (
                    bool(NEGATION.search(clause) or _WITHDRAWS.search(clause)) or (continues and previous.refuses)),
                requests=not intends and bool(_REQUEST.search(clause)) or (continues and previous.requests),
                # With the user's own date it is a commitment: "reassure them and say we will finish by Monday".
                reassures=reassures and not when,
                others=bool(OTHERS.search(clause)) or reported or (continues and previous.others),
                qualified=conditional or bool(QUALIFIED.search(clause)),
                moves=bool(_MOVES.search(clause)),
                grants=said.may_authorise and bool(intends or _GRANTS.search(clause) or (continues and previous.grants)),
                pledges=bool(_PLEDGE.search(clause) or _INABILITY.search(clause)),
                by_user=said.by_user,
                asserts=said.by_user and not sentence.endswith("?") and not reported
                and not _REPORTED.search(clause) and not _ONLY_MENTIONS.search(clause)
                and not (continues and not previous.asserts),
            )
            reported = bool(_REPORTS_AT_END.search(clause)) and not _TOLD_TO_SAY.search(clause)
            found.append(statement)
            previous = statement
    return found


# What the user's words say about one sentence of the reply.
AUTHORISED, REFUSED, REQUESTED, CHANGED, REASSURANCE, UNSUPPORTED = (
    "authorised", "refused", "requested", "changed", "reassurance", "unsupported")


class Authority:
    """The user's statements in order, ready to be asked about sentences of a reply."""

    def __init__(self, said: List[Said]):
        self._statements = [statement for item in said for statement in _statements(item)]

    def verdict(self, sentence: str) -> Tuple[str, Set[str]]:
        """(verdict, the dates it is about). The latest statement that concerns the sentence decides."""
        when, words = times(sentence), _action_words(sentence)
        qualified = bool(QUALIFIED.search(sentence))
        verdict, about = UNSUPPORTED, set()
        for s in self._statements:
            shared = when & s.times
            if s.others:
                continue
            if s.moves and shared:
                verdict, about = CHANGED, shared
            elif s.refuses:
                # "not Friday", "do not promise a refund", "do not commit to any date".
                if shared or (not s.times and s.pledges and s.subject <= words):
                    verdict, about = REFUSED, shared
            elif s.requests:
                if shared:
                    verdict, about = REQUESTED, shared
            elif s.reassures:
                if verdict == UNSUPPORTED:
                    verdict = REASSURANCE
            elif s.grants:
                # "commit to Friday": a pledge that names only the date.
                date_only = s.pledges and bool(when) and bool(s.times) and not s.subject
                if when <= s.times and (date_only or len(words & s.words) >= 2) and (qualified or not s.qualified):
                    verdict, about = AUTHORISED, set()
                elif verdict == AUTHORISED and when and s.times and not shared and s.subject <= words:
                    verdict, about = CHANGED, set(when)  # the same commitment with another date
        return verdict, about

    def asserted(self, fact: str) -> str:
        """What the user states themselves, as far as it can support `fact`. Their "not joining" does not support
        "joining". This is about who said something; it never authorises a commitment."""
        denies = bool(_NEGATED.search(fact))
        return ". ".join(s.text for s in self._statements if s.asserts and (denies or not _NEGATED.search(s.text)))

    @property
    def says_yes(self) -> bool:
        return any(s.asserts and _YES.match(s.text) for s in self._statements)

    def authorises(self, text: str) -> bool:
        return self.verdict(text)[0] == AUTHORISED

    @property
    def words(self) -> Set[str]:
        """Content words of what the user said themselves, without what they refuse or attribute to others."""
        return {word for s in self._statements if s.by_user and not s.others and not s.refuses for word in s.raw}
