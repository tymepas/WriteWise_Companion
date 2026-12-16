"""The owner's written permission for one live batch, checked before anything is sent and again for every request.

A manifest is bound to its batch by `plan_sha256`, the digest of everything that decides what is sent and what it may
cost. Changing the dataset, a scenario, a model or a limit changes the digest, and the permission no longer fits.
The digest finds changes and mistakes. It is not a signature: whoever can write files here could write a manifest.
"""
import hashlib
import math
import re
from datetime import datetime, timezone
from pathlib import Path

from evaluation.accounting import Refused
from evaluation.common import LOCAL, REPO, digest, load_json, parse_json

ENDPOINTS = {"writing": "https://api.openai.com/v1/responses", "conversation": "https://api.openai.com/v1/responses",
             "cleanup": "https://api.openai.com/v1/responses"}
# Speech is not here: it needs recordings and reference transcripts, which have their own plan (docs/EVALUATION_PROTOCOL.md).
PLAN_FIELDS = ("run_id", "purpose", "provider", "dataset", "scenarios", "operations", "max_requests", "ceiling_usd", "pricing", "retries",
               "max_critical_failures", "application", "accounting_id")
APPLICATION_FIELDS = {"backend_sha256", "framework_sha256", "packages"}
EFFORTS = ("none", "low", "medium", "high", "xhigh", "max")
# What the application writes today, per feature. Anything else in a request is refused, known or not.
BODY = {"writing": {"model", "instructions", "input", "text", "max_output_tokens"},
        "conversation": {"model", "instructions", "input", "text", "max_output_tokens", "store", "reasoning"}}
BODY["cleanup"] = BODY["conversation"]
HEADERS = {"host", "accept", "accept-encoding", "connection", "content-length", "content-type", "user-agent", "authorization"}
# The application names no tier, so the provider uses the one set for the project, and need not say which. Only "default" proves the
# standard price. With None or "auto" the run goes on, and the cost is booked at the dearest tier (`highest_tier_factor`).
CONFIRMED, UNCONFIRMED = "default", (None, "auto")

OPERATION_FIELDS = {"model", "reasoning_effort", "max_requests", "max_request_bytes", "max_output_tokens"}
RUN_ID = re.compile(r"^[a-z0-9][a-z0-9-]{5,60}$")
# One token is at least one byte of text, so the size of the request in bytes bounds its tokens from above. The provider
# adds a little of its own around the schema and the messages; this allowance covers that.
PROVIDER_OVERHEAD_TOKENS = 1000


def plan_digest(manifest) -> str:
    return digest({k: manifest.get(k) for k in PLAN_FIELDS})


def worst_case(manifest, operation, request_bytes) -> float:
    o = manifest["operations"][operation]
    p = manifest["pricing"]["usd_per_million"][o["model"]]
    return ((request_bytes + PROVIDER_OVERHEAD_TOKENS) * _uncached(p) + o["max_output_tokens"] * p["output"]) / 1e6


def _uncached(price) -> float:
    """Writing to the provider's cache costs more than plain input and happens by itself, so the higher price counts."""
    return max(price["input"], price.get("cache_write", 0))


def usage_problem(usage):
    """Token counts that cannot be true must not lower what has been spent."""
    counts = {k: v for k, v in usage.items() if v is not None}
    if any(type(v) is not int or v < 0 for v in counts.values()):
        return "token counts that are not whole numbers from 0"
    if counts.get("input_tokens") == 0 or counts.get("output_tokens") == 0:
        return "no tokens for an answer"
    if counts.get("cached_tokens", 0) > counts.get("input_tokens", 0) or counts.get("reasoning_tokens", 0) > counts.get("output_tokens", 0):
        return "token counts that contradict each other"
    return None


def actual_cost(manifest, operation, usage):
    """From the provider's own token counts, or None. Never guessed; an upper estimate, not an invoice."""
    i, o, cached = usage.get("input_tokens"), usage.get("output_tokens"), usage.get("cached_tokens") or 0
    if i is None or o is None or usage_problem(usage):
        return None
    p = manifest["pricing"]["usd_per_million"][manifest["operations"][operation]["model"]]
    return round(((i - cached) * _uncached(p) + cached * p["cached_input"] + o * p["output"]) / 1e6, 6)


def check_structure(m) -> list:
    """Problems with a manifest or a proposed plan, whether or not it has been approved."""
    if not isinstance(m, dict):
        return ["it is not a JSON object"]
    problems = [f"`{k}` is missing" for k in PLAN_FIELDS if k not in m]
    # A restriction that nobody reads would be worse than an error, so nothing unknown is accepted.
    problems += [f"unknown field `{k}`" for k in sorted(set(m) - set(PLAN_FIELDS) - {"about", "plan_sha256", "approval", "example"})]
    approval = m.get("approval", {})
    if not isinstance(approval, dict) or set(approval) - {"approved", "approved_by", "expires_at", "plan_sha256"}:
        problems.append("`approval` may hold only approved, approved_by, expires_at and plan_sha256")
    if problems:
        return problems

    def number(value, least=0, whole=False):
        return isinstance(value, int if whole else (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value > least

    def price(value):
        return value == 0 and type(value) in (int, float) or number(value)

    if not isinstance(m["run_id"], str) or not RUN_ID.fullmatch(m["run_id"]):
        problems.append("`run_id` must be lowercase letters, digits and dashes")
    if m["provider"] != "openai":
        problems.append(f"provider {m['provider']!r} is not one the application uses")
    if type(m["retries"]) is not int or m["retries"] != 0:
        problems.append("`retries` must be 0")
    if not (isinstance(m["dataset"], dict) and set(m["dataset"]) == {"name", "version", "sha256"}):
        problems.append("`dataset` needs name, version and sha256")
    if not (isinstance(m["scenarios"], list) and m["scenarios"] and all(isinstance(i, str) for i in m["scenarios"]) and len(set(m["scenarios"])) == len(m["scenarios"])):
        problems.append("`scenarios` must be a list of different ids")
    if not (isinstance(m["application"], dict) and set(m["application"]) == APPLICATION_FIELDS):
        problems.append(f"`application` needs exactly: {', '.join(sorted(APPLICATION_FIELDS))}")
    if type(m["max_critical_failures"]) is not int or m["max_critical_failures"] < 0:
        problems.append("`max_critical_failures` must be a whole number from 0: with more potential critical failures than that the run stops")
    if not isinstance(m["accounting_id"], str) or not m["accounting_id"]:
        problems.append("`accounting_id` is missing")
    if not number(m["max_requests"], whole=True):
        problems.append("`max_requests` must be a whole number above 0")
    if not number(m["ceiling_usd"]):
        problems.append("`ceiling_usd` must be above 0")
    prices = (m["pricing"] or {}).get("usd_per_million") if isinstance(m["pricing"], dict) else None
    if not isinstance(prices, dict) or set(m["pricing"]) != {"usd_per_million", "highest_tier_factor", "source", "checked_on"} or not m["pricing"]["source"] or not m["pricing"]["checked_on"]:
        problems.append("`pricing` needs exactly usd_per_million, highest_tier_factor, source and checked_on")
        prices = {}
    elif not number(m["pricing"]["highest_tier_factor"], 0.999):
        problems.append("`pricing.highest_tier_factor` must be 1 or more: how much dearer the dearest service tier is than the standard one")
    if not isinstance(m["operations"], dict) or not m["operations"]:
        return problems + ["`operations` is empty"]
    for name, o in m["operations"].items():
        if name not in ENDPOINTS:
            problems.append(f"operation {name!r} cannot be authorised (known: {', '.join(ENDPOINTS)})")
            continue
        if not isinstance(o, dict) or set(o) != OPERATION_FIELDS:
            problems.append(f"operation {name} needs exactly: {', '.join(sorted(OPERATION_FIELDS))}")
            continue
        problems += [f"{name}.{k} must be a whole number above 0" for k in ("max_requests", "max_request_bytes", "max_output_tokens")
                     if not number(o[k], whole=True)]
        if o["reasoning_effort"] not in (None, *EFFORTS) or isinstance(o["reasoning_effort"], (int, float)):
            problems.append(f"{name}.reasoning_effort must be null or one of {', '.join(EFFORTS)}")
        p = prices.get(o["model"]) if isinstance(o["model"], str) else None
        if not isinstance(p, dict) or set(p) - {"cache_write"} != {"input", "cached_input", "output"} or not all(map(price, p.values())) or not number(p["output"]) or not number(p["input"]):
            problems.append(f"no valid price for {o['model']}")
    if not problems and m["max_requests"] > sum(o["max_requests"] for o in m["operations"].values()):
        problems.append("`max_requests` is more than the operations allow together")
    return problems


def load(path, *, dataset, steps, application, confirm, now=None) -> dict:
    """The manifest, if it permits exactly this batch now. Raises Refused otherwise.

    `dataset` is the loaded dataset, `steps` {scenario id: [operation of each request]} of what would be sent.
    """
    if not path:
        raise Refused("A live run needs --authorization with a file written by the owner.")
    path = Path(path).resolve()
    if path.is_relative_to(REPO) and not path.is_relative_to(LOCAL):
        raise Refused("Authorisation files stay out of the repository. Keep them in evaluation/local/ or elsewhere on this computer.")
    m = load_json(path)
    problems = check_structure(m)
    if problems:
        raise Refused("The authorisation is malformed: " + "; ".join(problems) + ".")
    if m.get("example"):
        raise Refused("This is the example file. It authorises nothing.")
    approval = m.get("approval")
    if not isinstance(approval, dict) or approval.get("approved") is not True or not approval.get("approved_by") or not approval.get("expires_at"):
        raise Refused("The plan has not been approved: `approval` needs approved: true, approved_by and expires_at.")
    try:
        expires = datetime.fromisoformat(approval["expires_at"])
        assert expires.tzinfo
    except (ValueError, TypeError, AssertionError):
        raise Refused("`expires_at` must be a date and time with a time zone, such as 2026-12-31T18:00:00+05:30.")
    check_expiry(m, now)
    if m.get("plan_sha256") != plan_digest(m) or approval.get("plan_sha256") != plan_digest(m):
        raise Refused("The plan is not the one that was approved: its digest does not match. A dataset, model, scenario or limit was changed.")
    if confirm != m["run_id"]:
        raise Refused(f"To start, repeat the run id: --confirm {m['run_id']}")
    if (m["dataset"]["name"], m["dataset"]["version"], m["dataset"]["sha256"]) != (dataset["dataset"], dataset["version"], digest(dataset)):
        raise Refused("The dataset is not the approved one (name, version or content differs).")
    changed = [k for k in sorted(APPLICATION_FIELDS) if m["application"][k] != application[k]]
    if changed:
        raise Refused(f"The code has changed since the approval ({', '.join(changed)}).")
    if set(steps) != set(m["scenarios"]):
        raise Refused("The selected scenarios are not the approved ones: " + ", ".join(sorted(set(steps) ^ set(m["scenarios"]))))
    planned = [op for ops in steps.values() for op in ops]
    for op in set(planned):
        if op not in m["operations"]:
            raise Refused(f"The batch needs {op}, which is not authorised.")
        if planned.count(op) > m["operations"][op]["max_requests"]:
            raise Refused(f"The batch needs {planned.count(op)} {op} requests; {m['operations'][op]['max_requests']} are authorised.")
    if len(planned) > m["max_requests"]:
        raise Refused(f"The batch needs {len(planned)} requests; {m['max_requests']} are authorised.")
    return m


def check_expiry(m, now=None):
    if (now or datetime.now(timezone.utc)) >= datetime.fromisoformat(m["approval"]["expires_at"]):
        raise Refused(f"The authorisation expired at {m['approval']['expires_at']}.")


def check_request(m, operation, method, url, raw: bytes, headers, key):
    """Every request is compared with the plan once more, as the application actually wrote it. What is not expected is refused."""
    check_expiry(m)
    o = m["operations"].get(operation)
    if not o:
        raise Refused(f"{operation} is not authorised.")
    if method != "POST" or url != ENDPOINTS[operation]:
        raise Refused(f"Endpoint not authorised: {method} {url}")
    strange = sorted(h for h in {k.lower() for k in headers} if h not in HEADERS and not h.startswith("x-stainless-"))
    if strange:
        raise Refused(f"Headers outside the plan: {', '.join(strange)}")
    if headers.get("authorization") != f"Bearer {key}":
        raise Refused("The request carries another key than the one of this application.")
    body = parse_json(raw)
    if set(body) != BODY[operation] - ({"reasoning"} if o["reasoning_effort"] is None else set()):
        raise Refused(f"The request has other fields than planned: {', '.join(sorted(set(body) ^ BODY[operation]))}")
    if body["model"] != o["model"]:
        raise Refused(f"Model not authorised: {body['model']}")
    if type(body["max_output_tokens"]) is not int or body["max_output_tokens"] != o["max_output_tokens"]:
        raise Refused(f"Output limit {body['max_output_tokens']} differs from the plan ({o['max_output_tokens']}).")
    if o["reasoning_effort"] is not None and body["reasoning"] != {"effort": o["reasoning_effort"]}:
        raise Refused("The reasoning setting differs from the plan.")
    if body.get("store", False) is not False:
        raise Refused("The request would store the answer, which the plan does not allow.")
    if not isinstance(body["instructions"], str) or not _text_only(operation, body["input"]) or not _known_format(operation, body["text"]):
        raise Refused("The request refers to something besides its own text.")
    if len(raw) > o["max_request_bytes"]:
        raise Refused(f"The request has {len(raw)} bytes; {o['max_request_bytes']} are authorised.")


def _text_only(operation, value) -> bool:
    """No files, images or stored items: their size would not show in the request, and the cost bound rests on that."""
    if operation == "writing":
        return isinstance(value, str)
    return isinstance(value, list) and len(value) == 1 and isinstance(value[0], dict) and set(value[0]) == {"role", "content"} \
        and value[0]["role"] == "user" and isinstance(value[0]["content"], str)


def _known_format(operation, value) -> bool:
    if not isinstance(value, dict) or set(value) != {"format"} or not isinstance(value["format"], dict):
        return False
    form = value["format"]
    return form == {"type": "json_object"} if operation == "writing" else set(form) == {"type", "name", "schema", "strict"} and form["strict"] is True


def is_model(answered, approved) -> bool:
    """The approved model, or its dated snapshot. "gpt-x-pro" is another model than "gpt-x"."""
    return isinstance(answered, str) and re.fullmatch(re.escape(approved) + r"(-\d{4}-\d{2}-\d{2})?", answered) is not None


def answer_sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()
