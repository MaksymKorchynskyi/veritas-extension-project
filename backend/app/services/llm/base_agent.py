"""Gemini client and a generic runner for LLM agents with structured output.

Every VERITAS agent is a pair of a system prompt and a Pydantic response schema, executed
by `run_agent`, which owns client setup, timeouts, retries and model fallback.
"""

import asyncio
import logging
import os
from functools import cache
from typing import TypeVar

import instructor
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel

logger = logging.getLogger(__name__)

# Retry attempts alternate between the primary and the fallback model.
MODEL_NAME = "gemini-2.5-flash"
FALLBACK_MODEL_NAME = "gemini-3-flash-preview"
LLM_CALL_TIMEOUT_S = 120.0  # Upper bound for a single model call, in seconds.
DEFAULT_MAX_RETRIES = 4
MAX_LOGGED_THOUGHTS_CHARS = 1500  # Truncation limit for logged chains of thought.

# The Pydantic model an agent returns.
T = TypeVar("T", bound=BaseModel)


@cache
def get_client() -> instructor.AsyncInstructor | None:
    """Create the asynchronous Gemini client on first use and reuse it afterwards.

    The API key is read from `GEMINI_API_KEY` (a `.env` file is loaded first). The client
    is wrapped by `instructor` in `GENAI_STRUCTURED_OUTPUTS` mode, so every response is
    validated against a Pydantic model. The result, including None, is memoized for the
    lifetime of the process, so a key added later requires a restart.

    Returns:
        The client, or None if no API key is configured (AI features are disabled).
    """
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        logger.warning("GEMINI_API_KEY not set — AI agents will be disabled.")
        return None
    return instructor.from_genai(
        genai.Client(api_key=api_key),
        mode=instructor.Mode.GENAI_STRUCTURED_OUTPUTS,
        use_async=True,
    )


def ai_available() -> bool:
    """Return True if the Gemini client is configured (`GEMINI_API_KEY` is set)."""
    return get_client() is not None


def default_generation_config() -> types.GenerateContentConfig:
    """Return the default generation settings shared by all agents.

    The near-zero temperature keeps extraction and verdicts as reproducible as possible.
    """
    return types.GenerateContentConfig(
        temperature=0.05,
        top_p=0.8,
        top_k=40,
        max_output_tokens=8192,
    )


async def run_agent(
    prompt: str,
    system_instruction: str,
    response_schema: type[T],
    *,
    max_retries: int = DEFAULT_MAX_RETRIES,
    retry_delay: float | None = None,
    generation_config: types.GenerateContentConfig | None = None,
) -> T | None:
    """Run a Gemini agent and return its response validated against a Pydantic schema.

    - Uses `instructor` to obtain Pydantic-validated responses.
    - Makes up to `max_retries` attempts, alternating between the primary and the
      fallback model.
    - Bounds every call by `LLM_CALL_TIMEOUT_S`.
    - Logs the chain of thought (`raw_thoughts`) when the response contains one.

    Args:
        prompt: User message with the input of the task.
        system_instruction: System prompt that defines the agent.
        response_schema: Pydantic model the response must conform to.
        max_retries: Total number of attempts.
        retry_delay: Pause between attempts, in seconds. By default it grows linearly:
            2, 4, 6, ... seconds.
        generation_config: Generation settings; `default_generation_config()` if omitted.

    Returns:
        The validated response, or None if the client is unavailable or every attempt
        failed. Errors are logged, never raised.
    """
    client = get_client()
    if client is None:
        logger.warning("AI client not available — skipping agent call.")
        return None

    models = (MODEL_NAME, FALLBACK_MODEL_NAME)
    config = generation_config or default_generation_config()

    for attempt in range(max_retries):
        current_model = models[attempt % len(models)]
        try:
            response: T = await asyncio.wait_for(
                client.chat.completions.create(
                    model=current_model,
                    response_model=response_schema,
                    messages=[
                        {"role": "system", "content": system_instruction},
                        {"role": "user", "content": prompt},
                    ],
                    config=config,
                ),
                timeout=LLM_CALL_TIMEOUT_S,
            )
        except Exception as exc:  # noqa: BLE001 - any provider error means another attempt
            if attempt == max_retries - 1:
                logger.error("Agent failed after %d attempts: %s", max_retries, exc)
                return None

            delay = retry_delay if retry_delay is not None else (attempt + 1) * 2
            # Overload (HTTP 503) is a transient, expected condition: log it as a warning.
            err_str = str(exc)
            is_overload = (
                "503" in err_str or "UNAVAILABLE" in err_str or "overloaded" in err_str.lower()
            )
            logger.log(
                logging.WARNING if is_overload else logging.ERROR,
                "Agent error (%s, attempt %d/%d): %s. Retrying in %ss with %s...",
                current_model,
                attempt + 1,
                max_retries,
                exc,
                delay,
                models[(attempt + 1) % len(models)],
            )
            await asyncio.sleep(delay)
        else:
            _log_chain_of_thought(response, current_model)
            return response

    return None


def _log_chain_of_thought(response: BaseModel, model: str) -> None:
    """Log the `raw_thoughts` of a response, if any, truncated to MAX_LOGGED_THOUGHTS_CHARS."""
    thoughts = getattr(response, "raw_thoughts", None)
    if thoughts:
        bar = "=" * 60
        logger.info(
            "\n%s\n[%s] Chain of Thought:\n%s\n%s\n%s",
            bar,
            model,
            bar,
            thoughts[:MAX_LOGGED_THOUGHTS_CHARS],
            bar,
        )
