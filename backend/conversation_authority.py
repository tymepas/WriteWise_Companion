"""Whether the user's own words authorise a commitment in the reply.

The only evidence is what the user typed or dictated and reviewed: the intention and the instructions,
oldest first. The context ledger, the drafts, the AI's notes and the sender's message are never
evidence, because the AI or a third party wrote them. The browser returns the ledger every turn, so a
"user" label on an entry proves nothing.

Not every sentence the user writes is permission either. Requests, refusals, conditions, guesses,
reassurance, quotations and what other people said or want are read as such. Statements are taken in
order and the latest clear one wins, so a commitment can be withdrawn or replaced.

A reply is covered when the user promised the same act, on the same thing, for the same time, by the same side, under
the same condition, and no more of it. A later refusal that is not understood withdraws the permission. It never gives one.

English word patterns, not understanding. When in doubt the answer is "not authorised", which shows the
user a warning; it never blocks or changes a reply.
"""
import re
from dataclasses import dataclass
from typing import List, Optional, Set, Tuple

from conversation_commitments import only_says_possible, promising
from conversation_instructions import NEGATION, _stem, amounts, directives, sentences, times, tokens, without_times

# Any statement about what will happen, in the first person or not. Used for ledger entries, where a
# reworded promise ("to be completed by Monday") must not be shown as something the user said.
FUTURE = re.compile(
    r"\b(?:will|shall|going to|on track|the plan is to|(?:is|are) to be|(?:is|are) expected to)\b|['’]ll\b"
    r"|^\s*(?:confirm|promise|guarantee|commit to)\b(?!.*\b(?:whether|if|receipt)\b)"
    r".*\b(?:complet\w*|finish\w*|deliver\w*|refund\w*|payment)\b", re.IGNORECASE)

# The user asking for something is not the user promising it.
_REQUEST = re.compile(r"\b(?:request|ask(?:ing)?|extension|(?<!will )(?<!['’]ll )extend|propose|whether|see if|more time)\b", re.IGNORECASE)
# "Reassure them it will all be done on time" says how the reply should feel.
_REASSURE = re.compile(
    r"\b(?:re-?assur\w*|(?:not to|don['’]t|do not|no need to) worry|put (?:them|him|her) at ease"
    r"|calm (?:them|him|her)|set (?:their|his|her) mind)", re.IGNORECASE)
# What someone else said, wants or will do.
OTHERS = re.compile(
    r"\b(?:says|saying|states|stipulates|wants|expects|thinks|believes|assumes|insists|demands|claims|requires|hopes|according to)\b"
    r"|\b(?:they|he|she|you|clients|customers)\s+(?:(?:all|also|still|now|just|really)\s+)?"
    r"(?:want|expect|say|think|believe|assume|insist|demand|claim|require|hope|need|know|will|shall|must|should|would|said|mentioned"
    r"|told|wrote|asked|promised|wanted|expected|are|is|were|was|have|has|had)\b"
    r"|\b(?:they|he|she|you)['’](?:ll|re|ve|d|s)\b"
    r"|\b(?!(?:we|i|and|have|has|already)\b)\w+\s+(?:has\s+|have\s+)?(?:already\s+)?(?:promised|told|assured|informed)\s+(?:them|him|her|me|us|the \w+)\b"
    r"|\bthe (?:client|customer|sender|manager|supplier|vendor|agency|team lead)\s+"
    r"(?:will|shall|can|must|should|would|said|told|wrote|asked|promised|wanted|expected|is|was|has)\b"
    r"|(?<!\bi )(?<!\bwe )\b(?:said|wrote|told (?:me|us)|asked (?:me|us))\b", re.IGNORECASE)
# The narrower case of reported speech. "The client will pay on Friday" is the user's own statement about someone
# else; "the client says they will pay" is not the user's statement at all.
REPORTED = re.compile(
    r"\b(?:says|claims|thinks|believes|assumes|insists|wants|expects|asks|demands|hopes|according to)\b"
    r"|\b(?:they|he|she|you|(?:the )?(?:clients?|customers?|sender|manager|supplier))\s+(?:(?:all|also|still|just)\s+)?"
    r"(?:say|said|think|thought|believe|claim|claimed|assume|assumed|want|wanted|expect|expected|ask|asked|told|wrote|insist"
    r"|demand|mentioned)\b|(?<!\bi )(?<!\bwe )\b(?:said|wrote|told (?:me|us)|asked (?:me|us))\b"
    r"|\b(?:i|we)(?:\s+(?:was|were|have been)|['’]ve been)\s+(?:told|informed|advised)\b|\bapparently\b", re.IGNORECASE)
# Bringing a topic up without saying whether it is so: "about the call", "acknowledge the delay", "ask whether...".
_ONLY_MENTIONS = re.compile(
    r"^\W*(?:about|regarding|re|as for|concerning|acknowledge|address|respond|reply|answer|react)\b"
    r"|\b(?:whether|question|asking)\b|^\W*(?:ask|request)\b", re.IGNORECASE)
_NEGATED = re.compile(r"\b(?:not|no|never|none|without|cannot)\b|n['’]t\b", re.IGNORECASE)
# "Ravi will finish it" or "our supplier will deliver" lets the reply say that, and not "we will".
_OTHER_DOER = re.compile(
    r"(?:^\W*|\b(?:that|[Tt]ell (?:them|him|her)|[Ss]ay|[Cc]onfirm|[Aa]dd|[Ll]et (?:them|him|her) know)\s+)"
    r"(?:(?!(?:We|It|I|They|He|She|You|That|This|There|Everything|All|Nobody)\b)(?P<name>[A-Z][a-z]+)"
    r"|(?:[Tt]he|[Yy]our|[Tt]heir|[Oo]ur|[Mm]y)\s+(?:\w+\s+)?(?!team|office|staff|company|side)(?P<role>\w+))(?:\s+(?:will|shall|is going to)|['’]ll)\s+(?!be\b|reach\b|arrive\b|come\b|follow\b|go\b)")
_OUTSIDE_DOER = re.compile(
    r"\bour\s+(?:\w+\s+)?(?P<who>supplier|vendor|contractor|subcontractor|courier|bank|landlord|agency)s?(?:\s+(?:will|shall|can|is|are)\b|['’]ll\b)",
    re.IGNORECASE)
_REPORTS_AT_END = re.compile(r"\b(?:say|says|said|wrote|told (?:me|us)|asked|claims?|quote)\s*$", re.IGNORECASE)
# Conditions and guesses. They support a reply that carries a condition or a hedge of its own, and nothing firmer.
_WHEN_SOMETHING = r"(?:when|after|as soon as|once)\s+(?:they|he|she|you|we|i|it|the|their|your|his|her)\b"
_CONDITION = re.compile(
    rf"\b(?:if|unless|provided|assuming|depend(?:ing|s)|subject to|as long as|once|in case|pending|only (?:if|with|after|when|once)|on (?:the )?condition|weather permitting"
    rf"|after (?:payment|approval|receipt|delivery|signature)|{_WHEN_SOMETHING})", re.IGNORECASE)
# "They have to pay first.", right after the promise.
_THEY_FIRST = re.compile(r"\b(?:they|he|she|you|the (?:client|customer|sender))\b.*\b(?:first|before (?:that|then))\b"
    r"|\bbut\s+(?:they|he|she|you|the (?:client|customer|sender))\s+(?:have|has|must|needs?)\b", re.IGNORECASE)
QUALIFIED = re.compile(
    rf"{_CONDITION.pattern}|"
    r"\b(?:maybe|perhaps|possibly|probably|might"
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
# A refusal without "not", or without its apostrophe: "I doubt we will", "it will be impossible", "dont say".
_DOUBTS = re.compile(
    r"\b(?:unable|impossible|unlikely|(?<!no )(?<!without )doubt\w*|not sure|(?:hard|difficult) to|struggl\w+|fail to|tight|tough|a stretch|optimistic|broken|unavailable|sold out|against|nobody|no one|(?:was|were) going to|postponed|delayed|cancell?ed|called off"
    r"|(?:are|is|was|were|wo|ca|do|does|did|have|has|could|would|should)n['’]?t)\b|\bmiss(?:ed)?\s+(?:the|this|that|our|your)\b", re.IGNORECASE)
_NO_DOUBT = re.compile(r"\b(?:no doubt|without (?:a |any )?doubt|no problem|not a problem|no worries)\b", re.IGNORECASE)
_ASKS_THE_ASSISTANT = re.compile(r"^\W*(?:please\s+)?(?:can|could|would|will) you\s+(?:please\s+|also\s+)?", re.IGNORECASE)
# "Scratch that", "hold off on that", "do not say that", "take out the date": about what the user said before.
_TAKES_IT_BACK = re.compile(
    r"\b(?:scratch|cancel|forget|undo|withdraw|retract|drop|scrap) (?:that|it|this)\b|\bhold (?:off|on)\b|\bnever ?mind\b|\bchanged my mind\b|\bforget what i\b|\bignore (?:that|what i)\b|\bleave (?:that|it) out\b"
    r"|\btake (?:that|it|this) (?:back|out)\b|\b(?:do not|don['’]?t) (?:say|promise|commit to|confirm|include|mention|send|do) (?:that|it|this)\b"
    r"|\b(?:that|it|this)(?:['’]s| is) (?:not|no longer) (?:possible|happening|true|right|correct|going to)|\b(?:that|this)(?:['’]s| is| was) (?:wrong|impossible|off)\b"
    r"|\b(?:take out|remove|drop|delete|leave out) (?:the|that|any|our|my) (?:\w+ )?(?:date|deadline|commitment|promise)\b", re.IGNORECASE)
_WITHDRAWS = re.compile(
    r"\b(?:cancel|withdraw|retract|revoke|take back|scrap|forget|drop|remove|undo|no longer|rather not|instead of|rather than)\b",
    re.IGNORECASE)
# "They will receive the data on Monday" is what the user promises them, unless it is what they think or said.
_THEY_RECEIVE = re.compile(
    r"\b(?:they|he|she|you|the (?:client|customer|sender))(?:\s+will|['’]ll)\s+(?:\w+ly\s+|all\s+|then\s+|also\s+)*"
    r"(?:receive|have|get|hear (?:back )?from (?:us|me|our)|be (?:paid|refunded|reimbursed|contacted|notified|informed|updated|sent|given))\b"
    # "She will have the site ready" and "they will get the data to us" are about what they do.
    r"(?!\s+to\b)(?![^,;.]*\b(?:to (?:us|me|our)|ready|(?:sent|paid|done|made|built|\w+(?:ed|en))\s*(?:$|by|on|to|in|at|before|for)\b))", re.IGNORECASE)
# "We can do it by Friday": enough for a reply that says the same, not for "we will".
_OFFERS = re.compile(r"\b(?:we|i)\s+(?:can|could|(?:are|am)\s+able\s+to)\b|\b(?:works|is fine|is ok|is okay) (?:for|with) (?:me|us)\b", re.IGNORECASE)
_EXPECT_IT = re.compile(r"\byou\s+(?:can|may|will)\s+(?:\w+ly\s+)?expect\b", re.IGNORECASE)
_INABILITY = re.compile(r"\b(?:we|i)\s+(?:can['’]t|cannot|can not|won['’]t|will not|do not|don['’]t)\b", re.IGNORECASE)
# "Change Monday to Wednesday", "no, make it Wednesday". What follows is the new date.
_MOVES = re.compile(
    r"\b(?:change|move|push|shift|switch|swap|postpone)\b.*\b(?:to|for|with|until)\b(?P<new>.*)|\b(?:make|let['’]?s (?:say|make)) (?:it|that)\b(?P<new2>.*)"
    r"|\b(?:it|that) should be\b(?P<new3>.*)", re.IGNORECASE | re.DOTALL)
_WHOLE = ("full", "everything", "amount", "rest", "entire", "whole", "total", "balance", "remaining")
_PART = ("half", "part", "partial", "batch", "third", "quarter", "portion", "deposit", "draft", "instalment", "installment", "percent", "fraction")
_REMEDY_WORDS = re.compile(r"\b(?:refund|discount|compensat|reimburs|credit|off\b|waive|rebate|voucher)", re.IGNORECASE)
_TO_THE_READER = re.compile(
    r"\byou(?:\s+will|['’]ll)\s+(?:\w+ly\s+)?(?:receive|have|get|hear|be)\b|\b(?:reach|with) (?:you|them)\b"
    r"|\bbe\s+(?:\w+ly\s+)?(?:delivered|sent|shared|provided)\b|\b(?:send|deliver|share|provide)\b", re.IGNORECASE)

_SAME_ACTION = {
    **dict.fromkeys(("complete", "complet", "completion", "finish", "finalise", "finalis", "finalize", "finaliz", "done", "conclude",
                     "conclud"), "complete"),
    "sent": "send", "paid": "pay", "payment": "pay", "given": "give", "gave": "give", "made": "make", "brought": "bring", "kept": "keep",
    "held": "hold", "met": "meet", "built": "build", "bought": "buy", "sold": "sell", "written": "write", "taken": "take", "shown": "show",
    "told": "tell", "lent": "lend", "led": "lead", "left": "leave", "driven": "drive", "drawn": "draw", "spoken": "speak", "chosen": "choose",
    "begun": "begin", "taught": "teach", "found": "find", "spent": "spend", "thrown": "throw", "hung": "hang", "laid": "lay",
}


def _action_words(text: str) -> Set[str]:
    """Content words with the forms of one verb brought together: "process" and "processed", "share" and "shared"."""
    return {same_word(word) for word in tokens(text)}


def same_word(word: str) -> str:
    word = _SAME_ACTION.get(word, word)
    return word if word.isdigit() else re.sub(r"([a-z])\1$", r"\1", word.rstrip("e"))


# Words that name the act of committing, not what is committed to.
_PLEDGE_WORDS = frozenset(_action_words(
    "want commit committed committing commitment confirm confirmed promise promised guarantee guaranteed agree agreed pledge "
    "anything any deadline date timeline time yet fine okay actually instead now firm specific new longer cancel withdraw "
    "retract revoke forget drop remove rather something"))

# Verbs that promise the same thing in other words. Any other verb stands for itself.
_ACTS = {same_word(word): group for group, words in {
    "finish": "complete finish completed done ready conclude finalise finalize wrap place",
    "give": "send deliver share provide give receive get have reach ship forward email mail post arrive come coming arriving bring submit "
            "transfer upload hand with way inbox account follow follows",
    "pay": "pay payment settle clear",
    "refund": "refund reimburse credit compensate",
    "talk": "call contact update inform notify tell respond reply answer ring phone message hear know back touch let talk speak",
    "attend": "attend join visit present there meet",
    "fix": "fix repair resolve correct",
    "handle": "handle sort arrange care",
    "ask": "ask check find enquire inquire",
}.items() for word in words.split()}
# These carry no meaning of their own: "the payment will be made", "we will give you a discount", "the repair will be done".
_LIGHT = frozenset(same_word(word) for word in "make do process issue offer give carry have get complete finish done".split())
_NAME = re.compile(r"(?<=[\w,] )[A-Z][a-z]+\b")
_ACT_NOUNS = frozenset(same_word(word) for word in "pay payment refund repair call discount".split())
_VERB_AFTER = re.compile(
    r"(?:\b(?:will|shall|can|able to|going to|want to|(?:promise|offer|commit|agree|happy|glad|ready|prepared|undertake|have|need)(?:\s+(?:them|him|her))?\s+to)\b|['’]ll\b)"
    r"(?:[\s,]+(?:\w+ly|also|all|still|then|now|soon|be|you|it|in|on|your|its|their|the|a|not|never)\b,?)*\s+(?P<verb>[a-z]+)", re.IGNORECASE)
_VERB_ONGOING = re.compile(r"\b(?:is|are|am|['’](?:s|re|m))\s+(?:on (?:its|their) )?(?P<verb>\w+ing|way)\b", re.IGNORECASE)
_VERB_FIRST = re.compile(
    r"^\W*(?:(?:please|also|then|just|and|but|actually|now|instead|so|ok|okay|yes|no)\W+)*(?P<verb>[a-z]+)", re.IGNORECASE)

# Words that stand for any thing, or for the people. They do not say what a commitment is about.
_NO_OBJECT = frozenset(_action_words(
    "full fully final signed remaining rest everything work job task thing available "
    "them they him her team colleague client customer sender someone also soon shortly today tomorrow possible able latest expect "
    "offer amount account inbox hands place way morning afternoon evening time day week first need")) | frozenset(_ACTS) | _LIGHT
# "Say Monday instead", "sorry, I meant Thursday", "it may slip to Wednesday": only the date is new.
_DATE_TALK = frozenset(_action_words(
    "say use instead sorry meant mean better best postpone slip correction make change move push shift switch swap let rather work works "
    "now actually moved bring forward earlier later sooner may might could possible fine okay good date deadline one realistic would likely")) | _PLEDGE_WORDS

_ALL_OF_IT = frozenset(_action_words(" ".join(_WHOLE)))
_VAGUE = frozenset(_action_words("that this any more longer anymore sure mind what said all hold please let matter reflection second thought thoughts turns out decided broken unavailable impossible unlikely against tight tough sold"))
_SOME_OF_IT = frozenset(_action_words(" ".join(_PART)))


def _verbs(text: str, first: bool = False) -> Set[str]:
    """What is promised to happen: the verb after "will", an ongoing one, or the one an instruction opens with."""
    found = [match["verb"] for pattern in (_VERB_AFTER, _VERB_ONGOING) for match in pattern.finditer(text) if not times(match["verb"])]
    if not found and first:
        found = [match["verb"] for match in [_VERB_FIRST.match(text)] if match]
    return {same_word(_stem(word)) for word in map(str.lower, found)}


def _acts(verbs: Set[str], words: Set[str]) -> Set[str]:
    """The kinds of act, with the noun in place of a verb that says nothing ("the payment will be made")."""
    acts = {_ACTS.get(verb, verb) for verb in verbs}
    if same_word("come") in verbs:
        acts.add("attend")
    if same_word("have") in verbs and "ready" in words:
        acts.add("finish")  # "we'll have the samples ready"
    if verbs & _LIGHT or "give" in acts:
        acts |= {_ACTS.get(word, word) for word in words if word in _ACT_NOUNS}
    return acts


def _objects(words: Set[str], verbs: Set[str]) -> Set[str]:
    """What the act is done to. "Payment" is a thing too, unless it is the verb."""
    return {word for word in words - _NO_OBJECT - _PLEDGE_WORDS | words & _ACT_NOUNS if word not in verbs and not word.isdigit()}


def _plain(text: str) -> str:
    return " ".join(re.findall(r"\w+", re.sub(r"['’]ll\b", " will", text.lower())))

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
class Statement:
    text: str
    sentence: str
    raw: frozenset
    words: frozenset
    subject: frozenset
    times: frozenset
    condition_times: frozenset
    refuses: bool
    requests: bool
    reassures: bool
    others: bool
    qualified: bool
    moves: bool
    grants: bool
    offers: bool
    pledges: bool
    by_user: bool
    asserts: bool
    gives_them: bool        # what the recipient will get
    doer: str               # an outside party that will do it, or ""
    takes_back: bool
    condition: str
    amounts: frozenset      # in the whole sentence: "75 chairs and 10 tables"
    verbs: frozenset
    plain: str              # the whole sentence, for comparing it word by word
    sentence_objects: frozenset
    sentence_verbs: frozenset
    named: bool             # the sentence holds a name
    they_first: bool
    own: bool               # may give permission (not text from an AI suggestion)
    style: bool             # about how the reply reads, or what it leaves out


_IF = (r"(?:if|unless|once|provided|assuming|as long as|as soon as|subject to|pending|in case|only (?:if|with|after|when|once)"
       rf"|on (?:the )?condition|weather permitting|after (?:payment|approval|receipt|delivery|signature)|{_WHEN_SOMETHING})")


def _split_condition(text: str) -> Tuple[str, str]:
    """(what is promised, the condition), so that a date in the condition is not taken for the date of the promise."""
    first = re.match(rf"\W*{_IF}\b[^,]*,\s*(?P<rest>\S.*)$", text, re.IGNORECASE | re.DOTALL)
    if first:
        return first["rest"], text[:first.start("rest")]
    later = re.search(rf"\b{_IF}\b", text, re.IGNORECASE)
    return (text[:later.start()], text[later.start():]) if later and later.start() > 3 else (text, "")


def _doer(clause: str) -> str:
    match = _OTHER_DOER.search(clause)
    if match:
        return (match["name"] or match["role"]).lower()
    match = _OUTSIDE_DOER.search(clause)
    return match["who"].lower() if match else ""


def _without_quotations(text: str) -> str:
    """Drop quoted speech, except words the user tells the reply to say."""
    def keep(match):
        before = text[:match.start()]
        return f" {match['text']} " if _TOLD_TO_SAY.search(before) and not OTHERS.search(before[-60:]) else " "
    return _QUOTED.sub(keep, text)


def _statements(said: Said) -> List[Statement]:
    found = []
    for sentence in sentences(_without_quotations(said.text)):
        # "Can you say we will finish by Friday?" asks the assistant to say it.
        told = _ASKS_THE_ASSISTANT.sub("", sentence) if said.may_authorise else sentence
        asks = told == sentence and bool(sentence.endswith("?") or re.match(r"\W*(?:can|could|should|may|shall|would|do) (?:we|i)\b", sentence, re.IGNORECASE))
        sentence = _NO_DOUBT.sub(" ", told)
        reassures = bool(_REASSURE.search(sentence))
        conditional = bool(re.match(r"\W*(?:if|unless|once|as soon as|as long as|when|after|subject to|pending|in case|assuming|provided|suppose|for example|for instance|maybe|perhaps|hopefully|ideally)\b", sentence, re.IGNORECASE))
        condition = _split_condition(sentence)[1]
        condition_times = frozenset(times(condition))
        figures = amounts(without_times(sentence))
        meant = directives(sentence)
        style = bool(meant) and all(d.kind in ("length", "tone", "format") or d.value.startswith("mention|") for d in meant)
        plain, sentence_verbs = _plain(sentence), frozenset(_verbs(sentence))
        sentence_objects = frozenset(_objects(_action_words(sentence), set()))
        named, they_first = bool(_NAME.search(without_times(sentence))), bool(_THEY_FIRST.search(sentence))
        previous: Optional[Statement] = None
        reported = False
        for clause in re.split(r"[,;:](?!\d)|\s+(?:and|but|then)\s+", sentence):
            clause = clause.strip()
            if not clause:
                continue
            when = frozenset(times(_split_condition(clause)[0]))
            continues = previous is not None and not _OWN_START.match(clause)
            # "tell them not to worry" refuses nothing.
            comforts = reassures and not when and not _PLEDGE.search(clause) and not _INABILITY.search(clause)
            intends = bool(_INTENDS.search(clause)) and not when
            words = frozenset(_action_words(clause))
            gives = bool(_THEY_RECEIVE.search(clause)) and not REPORTED.search(clause)
            statement = Statement(
                text=clause, sentence=sentence, raw=frozenset(tokens(clause)), words=words, times=when,
                condition_times=condition_times, condition=condition,
                plain=plain, sentence_objects=sentence_objects, sentence_verbs=sentence_verbs, named=named, they_first=they_first,
                amounts=figures, style=style, own=said.may_authorise, verbs=frozenset(_verbs(clause, first=True)), takes_back=said.by_user and bool(_TAKES_IT_BACK.search(clause)),
                gives_them=gives, doer=_doer(clause),
                # What it is about, without the pledge itself, the date and figures.
                subject=frozenset(word for word in words - _PLEDGE_WORDS - _action_words(" ".join(when))
                                  if not word.isdigit() and "'" not in word and "’" not in word),
                refuses=not comforts and (
                    bool(NEGATION.search(clause) or _WITHDRAWS.search(clause) or _DOUBTS.search(clause)) or (continues and previous.refuses)),
                requests=not intends and bool(_REQUEST.search(clause)) or (continues and previous.requests),
                # With the user's own date it is a commitment: "reassure them and say we will finish by Monday".
                reassures=reassures and not when,
                others=bool(OTHERS.search(clause)) and not gives or reported or (continues and previous.others),
                qualified=conditional or bool(QUALIFIED.search(clause)),
                moves=bool(_MOVES.search(clause)),
                grants=said.may_authorise and not asks and bool(intends or _GRANTS.search(clause) or (continues and previous.grants)),
                offers=said.may_authorise and not asks and bool(_OFFERS.search(clause) or (continues and previous.offers)),
                pledges=bool(_PLEDGE.search(clause) or _INABILITY.search(clause)),
                by_user=said.by_user,
                asserts=said.by_user and not sentence.endswith("?") and not reported
                and not REPORTED.search(clause) and not _ONLY_MENTIONS.search(clause)
                and not (continues and not previous.asserts),
            )
            reported = bool(_REPORTS_AT_END.search(clause)) and not _TOLD_TO_SAY.search(clause)
            found.append(statement)
            previous = statement
    return found


# What the user's words say about one sentence of the reply.
AUTHORISED, REFUSED, REQUESTED, CHANGED, REASSURANCE, UNSUPPORTED = (
    "authorised", "refused", "requested", "changed", "reassurance", "unsupported")


class _Reply:
    """One promising sentence of the reply, and what the user would have had to say for it."""

    def __init__(self, sentence: str, typed_amounts: Set[str]):
        part = promising(sentence)
        promised, self.condition = _split_condition(sentence)
        self.when, self.condition_times = times(promised), times(self.condition)
        self.words, self.plain = _action_words(sentence), _plain(sentence)
        self.figures = amounts(without_times(part))
        # A refund or a discount has an amount only if the user named one. The sender's "I want 900 back" is a wish.
        self.unnamed_amount = bool(_REMEDY_WORDS.search(part)) and not self.figures <= typed_amounts
        self.hedged = bool(QUALIFIED.search(_EXPECT_IT.sub(" ", part)))  # "you can expect it on Friday" is firm
        self.possible, self.to_the_reader = only_says_possible(sentence), bool(_TO_THE_READER.search(sentence))
        self.verbs = _verbs(part)
        dates = _action_words(" ".join(self.when | self.condition_times))
        self.objects = _objects(self.words - dates, self.verbs)
        self.names = {name.lower() for name in _NAME.findall(part)} - self.when

    def repeats(self, s: Statement) -> bool:
        """The user wrote this very sentence."""
        return s.grants and not s.refuses and not s.reassures and bool(self.condition or not s.condition) and (self.hedged or not s.qualified) and len(self.plain.split()) >= 4 and self.plain in s.plain

    def matches(self, s: Statement) -> bool:
        """The same act, on the same thing, under the same condition, and no larger."""
        if self.unnamed_amount or s.amounts and not self.figures <= s.amounts or not self._condition_kept(s):
            return False
        # "Commit to Friday", "we can do Friday": names only the date.
        promised = _verbs(s.text)
        if (s.pledges or self.possible and s.offers) and self.when and s.times and not s.subject and promised <= _LIGHT:
            return True
        mine = _objects(set(s.subject), set(s.verbs))
        theirs = self.objects
        acts, asked = _acts(set(s.verbs), set(s.words)), _acts(self.verbs, self.words)
        wider = (self.words & _ALL_OF_IT) - s.words
        # "Finish the interviews" does cover "finish the remaining work".
        if (s.words & _SOME_OF_IT) - self.words or mine and not theirs and wider and not s.words & _ALL_OF_IT and not (asked == {"finish"} and wider <= {"remain", "remaining"}):
            return False
        if s.named and self.names - set(s.plain.split()):
            return False  # the Pune invoice and the Mumbai invoice
        if len(self.verbs) > 1:
            acts |= _acts(set(s.sentence_verbs), set(s.words))
        if acts and asked and not (asked <= acts if len(self.verbs) > 1 else asked & acts):
            return False
        if mine and theirs:
            return bool(mine & theirs)
        if theirs & (s.sentence_objects - s.verbs):
            return True  # "the parcel is on its way and comes tomorrow"
        # One of the two names no thing. Then the verb itself and the date, or two other words, have to agree.
        return len(self.words & s.words) >= 2 or not mine and not theirs and bool(asked & acts)

    def _condition_kept(self, s: Statement) -> bool:
        """A condition has to come back as a condition about the same thing, and a guess as a guess."""
        if not s.condition:
            return self.hedged or not s.qualified
        theirs, ours = tokens(s.condition), tokens(self.condition)
        if amounts(s.condition) and not amounts(self.condition) <= amounts(s.condition):
            return False  # "if they sign for two years", "if you sign for one year"
        return bool(self.condition) and (not theirs or any(a.startswith(b[:3]) and b.startswith(a[:3]) for a in theirs for b in ours))


class Authority:
    """The user's statements in order, ready to be asked about sentences of a reply."""

    def __init__(self, said: List[Said]):
        self.statements = [statement for item in said for statement in _statements(item)]
        self._typed_amounts = frozenset().union(*(s.amounts for s in self.statements if s.by_user))

    def verdict(self, sentence: str) -> Tuple[str, Set[str]]:
        """(verdict, the dates it is about). The latest statement that concerns the sentence decides."""
        reply = _Reply(sentence, self._typed_amounts)
        verdict, about = UNSUPPORTED, set()
        granted_in = None        # the sentence that gave the permission, perhaps for another date
        needs_condition = False
        for s in self.statements:
            shared = (reply.when | reply.condition_times) & (s.times | s.condition_times if s.refuses else s.times)
            later = granted_in is not None and s.sentence is not granted_in
            if s.others and verdict == AUTHORISED and s.they_first:
                needs_condition = True
            if s.others or s.gives_them and not reply.to_the_reader or s.doer and s.doer not in sentence.lower():
                continue
            if reply.repeats(s):
                verdict, about, granted_in = AUTHORISED, set(), s.sentence
            elif verdict == AUTHORISED and s.sentence is granted_in and reply.plain in s.plain:
                continue  # "we will deliver on Monday, not Friday", said and written
            elif s.takes_back:
                if verdict == AUTHORISED:
                    verdict, about = REFUSED, set(reply.when)
                granted_in = None
            elif s.times and not s.refuses and (s.moves or later and not s.pledges and s.subject <= _DATE_TALK):
                # Only the date is new. The permission moves with it, unless the new date is a guess.
                move = _MOVES.search(s.text)
                new = times(move["new"] or move["new2"] or move["new3"] or "") if move else s.times
                if granted_in is not None and reply.when and reply.when <= new and not s.qualified and s.own:
                    verdict, about = AUTHORISED, set()
                elif verdict == AUTHORISED and reply.when and not reply.when <= new or shared - new:
                    verdict, about = CHANGED, shared - new or set(reply.when)
            elif s.refuses:
                # "not Friday", "do not promise a refund", "do not commit to any date".
                if shared or (not s.times and s.pledges and s.subject <= reply.words):
                    verdict, about = REFUSED, shared
                # Anything else that says no afterwards and names nothing else: "let's not", "that won't work". What is
                # not understood withdraws the permission. It never gives one.
                elif later and verdict == AUTHORISED and not s.style and not s.times and s.subject - _NO_OBJECT - _DATE_TALK - _VAGUE <= reply.words:
                    verdict, about = REFUSED, set(reply.when)
            elif s.requests:
                if shared:
                    verdict, about = REQUESTED, shared
            elif s.reassures:
                if verdict == UNSUPPORTED:
                    verdict = REASSURANCE
            elif s.grants or (reply.possible and s.offers):
                matter = reply.matches(s)
                if matter:
                    granted_in = s.sentence
                if reply.when <= s.times and reply.condition_times <= s.condition_times and matter:
                    verdict, about, needs_condition = AUTHORISED, set(), False
                elif verdict == AUTHORISED and reply.when and s.times and not shared and s.subject <= reply.words:
                    verdict, about = CHANGED, set(reply.when)  # the same commitment with another date
        if verdict == AUTHORISED and needs_condition and not reply.condition:
            return UNSUPPORTED, set()
        return verdict, about

    @property
    def said(self) -> str:
        return ". ".join(s.text for s in self.statements if s.asserts)

    def authorises(self, text: str) -> bool:
        return self.verdict(text)[0] == AUTHORISED

    @property
    def words(self) -> Set[str]:
        """Content words of what the user said themselves, without what they refuse or attribute to others."""
        return {word for s in self.statements if s.by_user and not s.others and not s.refuses for word in s.raw}
