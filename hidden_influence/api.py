"""One small HTTP helper for OpenRouter-compatible chat endpoints. Calls made through it cost money."""

from __future__ import annotations

import os
from pathlib import Path

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


def api_key(explicit: str | None = None) -> str:
    """The key from the argument, the environment or a ``.env`` file in the working directory."""
    if explicit:
        return explicit
    if not os.environ.get("OPENROUTER_API_KEY") and Path(".env").is_file():
        from dotenv import load_dotenv

        load_dotenv(Path(".env"))
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise RuntimeError("set OPENROUTER_API_KEY (environment or .env) before making model calls")
    return key


def post_chat(body: dict, key: str, url: str = OPENROUTER_URL, timeout: int = 600) -> dict:
    """POST one chat-completion request and return the decoded JSON."""
    import requests

    return requests.post(url, headers={"Authorization": f"Bearer {key}"}, json=body, timeout=timeout).json()
