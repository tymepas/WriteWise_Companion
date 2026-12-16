"""Anthropic provider for Conversation Studio.

One job: send a server-built system prompt and user message to Claude and return the
validated JSON object it answers with. The official SDK does the HTTP work, including its
own bounded retries, so there is no retry loop here.

Everything that can go wrong becomes a ProviderError carrying a status code and a message
that is safe to show to a user. Raw provider errors and user text are never logged or returned.
There is no fallback to another provider or model: a failure is reported as a failure.
"""
import json
import logging
import os
import re
from typing import Optional

import anthropic
from anthropic import AsyncAnthropic

logger = logging.getLogger(__name__)

# Used when ANTHROPIC_MODEL is not set. Access to a model depends on the account, so a
# model the key cannot use surfaces as a configuration error, never as a different model.
DEFAULT_MODEL = "claude-fable-5-2"
MODEL_ID = re.compile(r"^claude-[a-z0-9][a-z0-9.-]{2,60}$")

# Reply drafting is a short task. "low" keeps it responsive; raise it with ANTHROPIC_EFFORT.
DEFAULT_EFFORT = "low"
EFFORT_LEVELS = ("low", "medium", "high", "xhigh", "max")

# max_tokens covers the model's thinking as well as the JSON answer.
MAX_OUTPUT_TOKENS = 8000
# One retry at most: 2 x 60 s plus backoff stays well inside Vercel's 300 s function limit.
TIMEOUT_SECONDS = 60
MAX_RETRIES = 1

UNEXPECTED_RESPONSE = "The AI service returned an unexpected response. Please try again."
NOT_CONFIGURED = "Conversation Studio is not configured yet: the Anthropic API key is missing on the server."
MISCONFIGURED = "The AI service is not configured correctly."


class ProviderError(Exception):
    """A provider failure with a status code and a message that is safe to show to users."""

    def __init__(self, status_code: int, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


# Created on first use so the server starts (and reports a clear error) without a key.
_client: Optional[AsyncAnthropic] = None


def configured_model() -> str:
    model = (os.environ.get("ANTHROPIC_MODEL") or DEFAULT_MODEL).strip()
    if not MODEL_ID.match(model):
        logger.error("Anthropic configuration error: ANTHROPIC_MODEL is not a valid model id.")
        raise ProviderError(500, MISCONFIGURED)
    return model


def configured_effort() -> str:
    effort = (os.environ.get("ANTHROPIC_EFFORT") or DEFAULT_EFFORT).strip().lower()
    if effort not in EFFORT_LEVELS:
        logger.error("Anthropic configuration error: ANTHROPIC_EFFORT is not a known effort level.")
        raise ProviderError(500, MISCONFIGURED)
    return effort


def get_client() -> AsyncAnthropic:
    """The shared client. The key is read on the server only and passed explicitly, so a
    developer's local `ant` login or other ambient credentials are never picked up."""
    global _client
    api_key = (os.environ.get("ANTHROPIC_API_KEY") or "").strip()
    if not api_key:
        raise ProviderError(500, NOT_CONFIGURED)
    if _client is None:
        _client = AsyncAnthropic(api_key=api_key, timeout=TIMEOUT_SECONDS, max_retries=MAX_RETRIES)
    return _client


async def close_client() -> None:
    global _client
    if _client is not None:
        await _client.close()
        _client = None


def _log_error(e: Exception, context_chars: int) -> None:
    # Enough to debug in production, without the user's text or the provider's message.
    logger.error(
        "Anthropic error: type=%s status=%s request_id=%s context_chars=%d",
        type(e).__name__, getattr(e, "status_code", None), getattr(e, "request_id", None), context_chars,
    )


async def generate_json(
    *,
    system: str,
    user_content: str,
    schema: dict,
    model: Optional[str] = None,
    effort: Optional[str] = None,
    max_tokens: Optional[int] = None,
    max_retries: Optional[int] = None,
) -> dict:
    """One Claude call constrained to `schema`. Returns the parsed JSON object or raises ProviderError.

    The optional arguments let another feature (Smart Dictation cleanup) use its own validated
    model, effort, token cap and retry count. Conversation Studio passes none of them, so its
    behaviour is unchanged.
    """
    model = model or configured_model()
    effort = effort or configured_effort()
    client = get_client()
    if max_retries is not None:
        client = client.with_options(max_retries=max_retries)
    context_chars = len(user_content)

    try:
        response = await client.messages.create(
            model=model,
            max_tokens=max_tokens or MAX_OUTPUT_TOKENS,
            system=system,
            messages=[{"role": "user", "content": user_content}],
            # Thinking is left at the model's default (adaptive); effort controls its depth.
            # The schema makes the answer a single well-formed JSON object.
            output_config={"effort": effort, "format": {"type": "json_schema", "schema": schema}},
        )
    except anthropic.AuthenticationError as e:
        _log_error(e, context_chars)
        raise ProviderError(500, "The AI service rejected the server's credentials.")
    except (anthropic.PermissionDeniedError, anthropic.NotFoundError) as e:
        # For example, the configured ANTHROPIC_MODEL is not available to this API key.
        _log_error(e, context_chars)
        raise ProviderError(500, MISCONFIGURED)
    except anthropic.RateLimitError as e:
        _log_error(e, context_chars)
        raise ProviderError(429, "WriteWise is busy right now. Please try again in a moment.")
    except anthropic.BadRequestError as e:
        _log_error(e, context_chars)
        raise ProviderError(502, "The AI service could not process this request.")
    except anthropic.APIStatusError as e:
        _log_error(e, context_chars)
        if getattr(e, "status_code", None) == 529:
            raise ProviderError(503, "The AI service is overloaded right now. Please try again in a moment.")
        raise ProviderError(502, "The AI service had a problem. Please try again.")
    except anthropic.APITimeoutError as e:
        _log_error(e, context_chars)
        raise ProviderError(504, "The AI service took too long to respond. Please try again.")
    except anthropic.APIConnectionError as e:
        _log_error(e, context_chars)
        raise ProviderError(503, "Could not reach the AI service. Please try again.")

    stop_reason = getattr(response, "stop_reason", None)
    if stop_reason == "refusal":
        details = getattr(response, "stop_details", None)
        logger.warning("Anthropic refusal: category=%s context_chars=%d",
                       getattr(details, "category", None), context_chars)
        raise ProviderError(422, "The AI service declined to work on this message. "
                                 "Try rephrasing it or removing sensitive details.")
    if stop_reason == "max_tokens":
        # A cut-off answer is not valid JSON, so it is never shown as a result.
        logger.warning("Anthropic response truncated: context_chars=%d", context_chars)
        raise ProviderError(422, "The response was too long to generate in full. "
                                 "Try a shorter message or a simpler instruction.")
    if stop_reason not in ("end_turn", "stop_sequence"):
        logger.warning("Anthropic unexpected stop_reason=%s context_chars=%d", stop_reason, context_chars)
        raise ProviderError(502, UNEXPECTED_RESPONSE)

    text = next((block.text for block in response.content if getattr(block, "type", None) == "text"), None)
    try:
        data = json.loads(text) if isinstance(text, str) else None
    except json.JSONDecodeError:
        data = None
    if not isinstance(data, dict):
        logger.warning("Anthropic response was not a JSON object: context_chars=%d", context_chars)
        raise ProviderError(502, UNEXPECTED_RESPONSE)
    return data
