"""How long the application's own checks take. Local timings of this computer with scripted answers: not what a user waits."""
import time

from evaluation.application import Application
from evaluation.common import distribution
from evaluation.provider import Gate
from evaluation.runner import Runner, Session, model_turn

SPOKEN = "so we will send the report on friday and then the client will check it and we need to call them about the invoice, "
REPLY = "We will deliver the report on Friday, and the team will call you on Monday. Everything will be ready by 14 March. "


def _sizes():
    """(name, repeats, request, model fields). The long ones are at the limits the application accepts."""
    goods = ", ".join(f"{n} oak chairs and {n + 1} folding tables" for n in range(10, 400))
    ledger = [{"text": f"The order has {n} oak chairs", "source": "sender"} for n in range(10, 40)]
    yield "ordinary message", 60, {"received_message": "Can you send the report by Friday?", "intent": "We will send it on Monday."}, {"reply": "We will send the report on Monday."}
    yield "long email, 3,000 characters", 20, {"received_message": ("Could you confirm the delivery of the report? " * 70)[:3000], "intent": "We will send the report on Monday."}, {"reply": REPLY * 5}
    yield "received message at the limit, no full stop, full ledger", 5, {"received_message": goods[:8000], "intent": "Thank them."}, {"reply": "Thank you.", "facts": ledger}
    yield "long dictated intention, long reply", 5, {"received_message": "Any news?", "intent": (SPOKEN * 20)[:2000]}, {"reply": (REPLY * 70)[:8000]}


def _long_session():
    """Fifty dictated instructions without punctuation, the most the application reads for permission (14,000 characters)."""
    s = Session("Any news?", (SPOKEN * 20)[:2000])
    s.versions.append({"reply": (REPLY * 20)[:2000], "facts": [], "constraints": [], "turns": [{"instruction": (SPOKEN * 3)[:290], "reply": REPLY, "suggested": None} for _ in range(49)]})
    return s


async def measure(backend=None) -> dict:
    gate, cases, requests = Gate("mock"), {}, 0
    with Application(gate, backend=backend) as app:
        runner = Runner(gate, app)
        for name, repeats, request, fields in _sizes():
            times = []
            for n in range(repeats):
                c = await runner.call(name, n, "conversation", "/api/conversation/turn", request, [model_turn(fields, Session("", ""))])
                assert c["http"] == 200, c["response"]
                times.append(c["application_ms"])
            cases[name] = distribution(times)
            requests += repeats
        session, times = _long_session(), []
        for n in range(5):
            c = await runner.call("long session", n, "conversation", "/api/conversation/turn", session.request("make it warmer"), [model_turn({"reply": (REPLY * 20)[:2000]}, session)])
            assert c["http"] == 200, c["response"]
            times.append(c["application_ms"])
        cases["fifty dictated instructions without punctuation"] = distribution(times)
        for name, size, repeats in (("cleanup of 60 words", 60, 40), ("cleanup at the limit of 5,000 characters", 830, 5)):
            text, times = " ".join(f"word{chr(97 + i % 26)}{chr(97 + i // 26 % 26)}" for i in range(size))[:5000], []
            for n in range(repeats):
                c = await runner.call(name, n, "cleanup", "/api/dictation/cleanup", {"transcript": "um " + text[:4990]}, [{"cleaned_transcript": text[:4990].replace("wordaa", "wordab"), "review_notes": [], "possible_corrections": []}])
                assert c["http"] == 200, c["response"]
                times.append(c["application_ms"])
            cases[name] = distribution(times)
            requests += repeats
    return {"what": "milliseconds in the application, provider excluded, scripted answers, one local process", "measured": time.strftime("%Y-%m-%d"), "requests": requests + 5, "cases": cases}
