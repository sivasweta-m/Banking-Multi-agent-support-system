"""Groq LLM adapter. The application can still classify and create tickets without an API key."""
from __future__ import annotations

from groq import Groq

from .config import GROQ_API_KEY, GROQ_MODEL


class LLMConfigurationError(RuntimeError):
    """Raised when an LLM-backed action is requested without configuration."""


def call_groq(prompt: str) -> str:
    if not GROQ_API_KEY:
        raise LLMConfigurationError(
            "GROQ_API_KEY is not configured. Add it to your local .env or environment."
        )

    client = Groq(api_key=GROQ_API_KEY)
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
        max_completion_tokens=500,
    )
    content = response.choices[0].message.content or ""
    return content.strip()
