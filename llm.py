"""One place for every LLM call in PRISM.

Settings are read from Streamlit secrets first, then environment variables
(a local .env file works too):

    LLM_BASE_URL   OpenAI-compatible endpoint. Default: Google Gemini.
    LLM_API_KEY    Key for that endpoint. Not needed for a local Ollama.
    LLM_MODEL      Model name. Default: gemini-3.6-flash.

Optional:
    LLM_REASONING_EFFORT   low / medium / high. Default "low" on Gemini,
                           unset elsewhere. Gemini 3 models always "think";
                           low keeps answers fast and saves free quota.
    LLM_EXTRA_TOKENS       Extra room added to every max_tokens so a
                           thinking model does not run out of tokens before
                           it writes the answer. Default 2048.

See README.md for Groq, OpenRouter and Ollama examples.
"""

import os

import openai
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
DEFAULT_BASE_URL = GEMINI_BASE_URL
DEFAULT_MODEL = "gemini-3.6-flash"
DEFAULT_EXTRA_TOKENS = 2048

# Cached answers are reused for a day: the same prompt always gives the
# same comparison, and it saves free-tier quota.
CACHE_SECONDS = 24 * 60 * 60


class LLMError(Exception):
    """An LLM problem with a message that is safe to show to app users."""


class LLMNotConfigured(LLMError):
    pass


class LLMRateLimited(LLMError):
    pass


def _setting(name, default=None):
    try:
        if name in st.secrets:
            value = st.secrets[name]
            if value not in (None, ""):
                return str(value)
    except Exception:
        # No secrets.toml (local runs, scripts): fall back to env vars.
        pass
    value = os.getenv(name)
    return value if value not in (None, "") else default


def _is_local(base_url):
    return "localhost" in base_url or "127.0.0.1" in base_url


def get_settings():
    base_url = _setting("LLM_BASE_URL", DEFAULT_BASE_URL)
    is_gemini = "generativelanguage.googleapis.com" in base_url
    api_key = _setting("LLM_API_KEY")
    if not api_key and _is_local(base_url):
        api_key = "ollama"  # Ollama ignores the key but the SDK needs one.
    return {
        "base_url": base_url,
        "api_key": api_key,
        "model": _setting("LLM_MODEL", DEFAULT_MODEL),
        "reasoning_effort": _setting(
            "LLM_REASONING_EFFORT", "low" if is_gemini else None),
        "extra_tokens": int(_setting("LLM_EXTRA_TOKENS", DEFAULT_EXTRA_TOKENS)),
    }


def is_configured():
    return bool(get_settings()["api_key"])


def model_label():
    return get_settings()["model"]


def autogen_config_list():
    """The same settings in AutoGen's config_list format."""
    s = get_settings()
    if not s["api_key"]:
        raise LLMNotConfigured(
            "No LLM key set. Set LLM_API_KEY (see README.md).")
    return [{"model": s["model"], "api_key": s["api_key"],
             "base_url": s["base_url"]}]


@st.cache_data(show_spinner=False, ttl=CACHE_SECONDS, max_entries=500)
def _cached_chat(prompt, max_tokens, temperature, base_url, model,
                 reasoning_effort, extra_tokens, _api_key):
    # _api_key starts with "_" so Streamlit leaves it out of the cache key.
    client = OpenAI(base_url=base_url, api_key=_api_key,
                    timeout=180, max_retries=2)
    kwargs = {"model": model,
              "messages": [{"role": "user", "content": prompt}]}
    if max_tokens:
        kwargs["max_tokens"] = max_tokens + extra_tokens
    if temperature is not None:
        kwargs["temperature"] = temperature
    if reasoning_effort:
        kwargs["reasoning_effort"] = reasoning_effort

    response = client.chat.completions.create(**kwargs)
    choice = response.choices[0]
    content = (choice.message.content or "").strip()
    if not content:
        # Raising keeps an empty answer out of the cache.
        if choice.finish_reason == "length":
            raise LLMError(
                "The model ran out of tokens before answering. "
                "Raise LLM_EXTRA_TOKENS and try again.")
        raise LLMError("The model returned an empty answer. Please try again.")
    return content


def chat(prompt, max_tokens=None, temperature=None):
    """Send one user message and return the reply text.

    Raises LLMError (or a subclass) with a user-friendly message.
    """
    s = get_settings()
    if not s["api_key"]:
        raise LLMNotConfigured(
            "No AI key is set for this app, so live comparisons are off. "
            "Demo mode still shows real saved comparisons.")
    try:
        return _cached_chat(prompt, max_tokens, temperature, s["base_url"],
                            s["model"], s["reasoning_effort"],
                            s["extra_tokens"], s["api_key"])
    except LLMError:
        raise
    except openai.RateLimitError as e:
        raise LLMRateLimited(
            "PRISM runs on a free AI model with a limited number of requests "
            "per minute and per day, and that limit has been reached. Please "
            "wait a minute and try again, or open Demo mode to see saved "
            "comparisons.") from e
    except (openai.AuthenticationError, openai.PermissionDeniedError) as e:
        raise LLMError(
            "The AI provider rejected this app's key. The app owner needs to "
            "check LLM_API_KEY.") from e
    except openai.NotFoundError as e:
        raise LLMError(
            f"The AI provider does not know the model '{s['model']}'. The app "
            "owner needs to check LLM_MODEL.") from e
    except openai.BadRequestError as e:
        raise LLMError(
            "The AI provider could not handle this request. The articles may "
            f"be too long for this model. Details: {e.message}") from e
    except (openai.APIConnectionError, openai.APITimeoutError) as e:
        raise LLMError(
            "Could not reach the AI provider. Please try again in a moment.") from e
    except openai.APIError as e:
        raise LLMError(f"The AI provider returned an error: {e.message}") from e
