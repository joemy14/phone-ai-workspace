#!/usr/bin/env python3
"""Minimal zero-dependency AI runner with free-tier provider fallback.

Fallback order:
  1. OpenRouter (OPENROUTER_API_KEY, default model: openrouter/free)
  2. Gemini     (GEMINI_API_KEY,     default model: gemini-3.8-flash)
  3. Groq       (GROQ_API_KEY,       default model: openai/gpt-oss-120b)
  4. Manual checkpoint message on stderr + non-zero exit

Usage:
  python3 scripts/ask_ai.py "Summarize this diff"
  echo "Review notes" | python3 scripts/ask_ai.py --system "You are a strict reviewer."
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Callable, Mapping

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
GEMINI_URL_TEMPLATE = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

DEFAULT_MODELS = {
    "openrouter": "openrouter/free",
    "gemini": "gemini-3.8-flash",
    "groq": "openai/gpt-oss-120b",
}

PROVIDERS = (
    ("openrouter", "OPENROUTER_API_KEY", "OPENROUTER_MODEL"),
    ("gemini", "GEMINI_API_KEY", "GEMINI_MODEL"),
    ("groq", "GROQ_API_KEY", "GROQ_MODEL"),
)

DEFAULT_TIMEOUT = 30
USER_AGENT = "phone-ai-workspace/1.0"


class ProviderError(Exception):
    """Sanitized provider failure that triggers fallback."""


def redact_secrets(text: str, secrets: list[str]) -> str:
    """Replace any non-empty secret values inside diagnostic text."""
    sanitized = text
    for secret in secrets:
        if secret:
            sanitized = sanitized.replace(secret, "[REDACTED]")
    return sanitized


def _classify_http_status(code: int) -> str:
    if code == 429:
        return "HTTP 429 (rate limited)"
    if code == 402:
        return "HTTP 402 (quota/payment required)"
    if code in (401, 403):
        return f"HTTP {code} (auth/access error)"
    if code >= 500:
        return f"HTTP {code} (provider outage)"
    return f"HTTP {code}"


def _build_request(
    provider: str,
    api_key: str,
    model: str,
    prompt: str,
    system: str | None = None,
) -> urllib.request.Request:
    headers = {
        "Content-Type": "application/json",
        "User-Agent": USER_AGENT,
    }

    if provider in ("openrouter", "groq"):
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        payload: dict = {"model": model, "messages": messages}
        headers["Authorization"] = f"Bearer {api_key}"
        url = OPENROUTER_URL if provider == "openrouter" else GROQ_URL
    elif provider == "gemini":
        # Keep API key in header instead of URL query string for safer logging.
        # Omit deprecated temperature/top_p/top_k parameters for Gemini 3.x+.
        headers["x-goog-api-key"] = api_key
        payload = {"contents": [{"role": "user", "parts": [{"text": prompt}]}]}
        if system:
            payload["system_instruction"] = {"parts": [{"text": system}]}
        safe_model = urllib.parse.quote(model, safe="-._")
        url = GEMINI_URL_TEMPLATE.format(model=safe_model)
    else:
        raise ValueError(f"Unsupported provider: {provider}")

    body = json.dumps(payload).encode("utf-8")
    return urllib.request.Request(url=url, data=body, headers=headers, method="POST")


def _extract_text(provider: str, data: dict) -> str:
    if provider in ("openrouter", "groq"):
        choices = data.get("choices") or []
        if not choices or not isinstance(choices[0], dict):
            raise ProviderError("empty choices in response")
        message = choices[0].get("message") or {}
        content = message.get("content")
        if not isinstance(content, str) or not content.strip():
            raise ProviderError("empty message content in response")
        return content.strip()

    if provider == "gemini":
        candidates = data.get("candidates") or []
        if not candidates or not isinstance(candidates[0], dict):
            raise ProviderError("empty candidates in response")
        content = candidates[0].get("content") or {}
        parts = content.get("parts") or []
        texts = [
            part["text"]
            for part in parts
            if isinstance(part, dict)
            and isinstance(part.get("text"), str)
            and not part.get("thought")
        ]
        result = "\n".join(texts).strip()
        if not result:
            raise ProviderError("empty text parts in response")
        return result

    raise ValueError(f"Unsupported provider: {provider}")


def call_provider(
    provider: str,
    api_key: str,
    model: str,
    prompt: str,
    system: str | None = None,
    timeout: int = DEFAULT_TIMEOUT,
    urlopen: Callable = urllib.request.urlopen,
) -> str:
    """Send a single request to a provider and return the text response."""
    req = _build_request(provider, api_key, model, prompt, system=system)
    secrets = [api_key]

    try:
        with urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        label = _classify_http_status(exc.code)
        detail = ""
        try:
            snippet = exc.read().decode("utf-8", errors="replace").strip().replace("\n", " ")
            if snippet:
                detail = f": {snippet[:160]}"
        except OSError:
            detail = ""
        raise ProviderError(redact_secrets(f"{label}{detail}", secrets)) from None
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        reason = getattr(exc, "reason", exc)
        raise ProviderError(redact_secrets(f"network error: {reason}", secrets)) from None

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ProviderError(f"invalid JSON response: {exc.msg}") from None

    if not isinstance(data, dict):
        raise ProviderError("unexpected non-object JSON response")

    return _extract_text(provider, data)


def run_with_fallback(
    prompt: str,
    system: str | None = None,
    env: Mapping[str, str] | None = None,
    timeout: int = DEFAULT_TIMEOUT,
    urlopen: Callable = urllib.request.urlopen,
    err_stream=None,
) -> tuple[str | None, str | None, list[str]]:
    """Try configured providers in order.

    Returns (provider_name, response_text, errors). If all fail or none are
    configured, provider_name and response_text are None.
    """
    environ = os.environ if env is None else env
    err = sys.stderr if err_stream is None else err_stream
    secrets = [environ.get(key_var, "").strip() for _, key_var, _ in PROVIDERS]
    errors: list[str] = []
    configured = 0

    for provider, key_var, model_var in PROVIDERS:
        api_key = environ.get(key_var, "").strip()
        if not api_key:
            continue
        configured += 1
        model = environ.get(model_var, "").strip() or DEFAULT_MODELS[provider]
        try:
            text = call_provider(
                provider=provider,
                api_key=api_key,
                model=model,
                prompt=prompt,
                system=system,
                timeout=timeout,
                urlopen=urlopen,
            )
            err.write(f"[ask_ai] ok via {provider} ({model})\n")
            return provider, text, errors
        except ProviderError as exc:
            msg = redact_secrets(f"{provider} ({model}) failed: {exc}", secrets)
            errors.append(msg)
            err.write(f"[ask_ai] fallback: {msg}\n")

    if configured == 0:
        errors.append("no provider API keys set (OPENROUTER_API_KEY, GEMINI_API_KEY, GROQ_API_KEY)")

    return None, None, errors


def build_checkpoint_message(errors: list[str]) -> str:
    """Format a concise manual checkpoint message when no provider succeeds."""
    details = "; ".join(errors) if errors else "all providers unavailable"
    return (
        "CHECKPOINT: All free AI providers unavailable "
        f"({details}). "
        "Next step: commit your feat/ branch, log the pending task in a GitHub Issue "
        "or draft PR, and retry after rate limits reset or a valid key is configured."
    )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run a single prompt through OpenRouter -> Gemini -> Groq free-tier fallback."
    )
    parser.add_argument("prompt", nargs="?", help="Prompt text (reads stdin if omitted).")
    parser.add_argument("--system", default=None, help="Optional system instruction for single-role runs.")
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT, help="HTTP timeout in seconds (default: 30).")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    prompt = args.prompt if args.prompt is not None else sys.stdin.read()
    if not prompt.strip():
        sys.stderr.write("ERROR: empty prompt. Pass text as an argument or via stdin.\n")
        return 2

    provider, text, errors = run_with_fallback(
        prompt=prompt.strip(),
        system=args.system,
        timeout=args.timeout,
    )
    if provider is not None and text is not None:
        sys.stdout.write(text + "\n")
        return 0

    sys.stderr.write(build_checkpoint_message(errors) + "\n")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
