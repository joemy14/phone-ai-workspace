"""Mocked unit tests for scripts/ask_ai.py (no real API keys or network calls)."""

from __future__ import annotations

import io
import json
import sys
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import ask_ai  # noqa: E402


class _FakeResponse:
    def __init__(self, payload: dict | str) -> None:
        raw = payload if isinstance(payload, str) else json.dumps(payload)
        self._data = raw.encode("utf-8")

    def read(self) -> bytes:
        return self._data

    def __enter__(self) -> "_FakeResponse":
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        return False


def _http_error(url: str, code: int, body: str = "") -> urllib.error.HTTPError:
    return urllib.error.HTTPError(
        url=url,
        code=code,
        msg=f"HTTP {code}",
        hdrs={},
        fp=io.BytesIO(body.encode("utf-8")),
    )


class TestAskAI(unittest.TestCase):
    def test_openrouter_primary_success(self) -> None:
        seen = []

        def fake_urlopen(req, timeout=30):
            seen.append(req)
            return _FakeResponse({"choices": [{"message": {"content": "hello from openrouter"}}]})

        err = io.StringIO()
        provider, text, errors = ask_ai.run_with_fallback(
            prompt="Say hi",
            system="Be concise",
            env={"OPENROUTER_API_KEY": "test-or-key", "GEMINI_API_KEY": "test-gem-key"},
            urlopen=fake_urlopen,
            err_stream=err,
        )

        self.assertEqual(provider, "openrouter")
        self.assertEqual(text, "hello from openrouter")
        self.assertEqual(errors, [])
        self.assertEqual(len(seen), 1)
        self.assertEqual(seen[0].full_url, ask_ai.OPENROUTER_URL)
        self.assertEqual(seen[0].get_header("Authorization"), "Bearer test-or-key")
        body = json.loads(seen[0].data.decode("utf-8"))
        self.assertEqual(body["model"], "openrouter/free")
        self.assertEqual(body["messages"][0]["role"], "system")

    def test_fallback_on_429_to_gemini_default_model(self) -> None:
        seen = []

        def fake_urlopen(req, timeout=30):
            seen.append(req)
            if "openrouter.ai" in req.full_url:
                raise _http_error(req.full_url, 429, "rate limit exceeded")
            return _FakeResponse(
                {
                    "candidates": [
                        {
                            "content": {
                                "parts": [
                                    {"text": "internal reasoning", "thought": True},
                                    {"text": "hello from gemini"},
                                ]
                            }
                        }
                    ]
                }
            )

        err = io.StringIO()
        provider, text, errors = ask_ai.run_with_fallback(
            prompt="Say hi",
            system="Single role",
            env={"OPENROUTER_API_KEY": "test-or-key", "GEMINI_API_KEY": "test-gem-key"},
            urlopen=fake_urlopen,
            err_stream=err,
        )

        self.assertEqual(provider, "gemini")
        self.assertEqual(text, "hello from gemini")
        self.assertEqual(len(errors), 1)
        self.assertIn("429", errors[0])
        self.assertEqual(len(seen), 2)
        gem_req = seen[1]
        self.assertIn("models/gemini-3.8-flash:generateContent", gem_req.full_url)
        self.assertNotIn("key=", gem_req.full_url)
        self.assertEqual(gem_req.get_header("X-goog-api-key"), "test-gem-key")
        gem_body = json.loads(gem_req.data.decode("utf-8"))
        self.assertIn("system_instruction", gem_body)
        self.assertNotIn("generationConfig", gem_body)

    def test_gemini_model_override_via_env(self) -> None:
        seen = []

        def fake_urlopen(req, timeout=30):
            seen.append(req)
            return _FakeResponse({"candidates": [{"content": {"parts": [{"text": "lite ok"}]}}]})

        provider, text, _ = ask_ai.run_with_fallback(
            prompt="hi",
            env={"GEMINI_API_KEY": "test-gem-key", "GEMINI_MODEL": "gemini-3.5-flash-lite"},
            urlopen=fake_urlopen,
            err_stream=io.StringIO(),
        )

        self.assertEqual(provider, "gemini")
        self.assertEqual(text, "lite ok")
        self.assertIn("models/gemini-3.5-flash-lite:generateContent", seen[0].full_url)

    def test_fallback_on_402_and_network_error_to_groq(self) -> None:
        seen = []

        def fake_urlopen(req, timeout=30):
            seen.append(req)
            if "openrouter.ai" in req.full_url:
                raise _http_error(req.full_url, 402, "insufficient credits")
            if "generativelanguage.googleapis.com" in req.full_url:
                raise urllib.error.URLError("connection reset")
            return _FakeResponse({"choices": [{"message": {"content": "hello from groq"}}]})

        err = io.StringIO()
        provider, text, errors = ask_ai.run_with_fallback(
            prompt="Say hi",
            env={
                "OPENROUTER_API_KEY": "test-or-key",
                "GEMINI_API_KEY": "test-gem-key",
                "GROQ_API_KEY": "test-groq-key",
            },
            urlopen=fake_urlopen,
            err_stream=err,
        )

        self.assertEqual(provider, "groq")
        self.assertEqual(text, "hello from groq")
        self.assertEqual(len(errors), 2)
        self.assertIn("402", errors[0])
        self.assertIn("network error", errors[1])
        self.assertEqual(seen[2].full_url, ask_ai.GROQ_URL)
        self.assertEqual(seen[2].get_header("Authorization"), "Bearer test-groq-key")
        body = json.loads(seen[2].data.decode("utf-8"))
        self.assertEqual(body["model"], "openai/gpt-oss-120b")

    def test_skips_missing_keys_and_respects_model_overrides(self) -> None:
        seen = []

        def fake_urlopen(req, timeout=30):
            seen.append(req)
            return _FakeResponse({"choices": [{"message": {"content": "groq custom"}}]})

        provider, text, _ = ask_ai.run_with_fallback(
            prompt="hi",
            env={"GROQ_API_KEY": "test-groq-key", "GROQ_MODEL": "qwen/qwen3.8-27b"},
            urlopen=fake_urlopen,
            err_stream=io.StringIO(),
        )

        self.assertEqual(provider, "groq")
        self.assertEqual(text, "groq custom")
        self.assertEqual(len(seen), 1)
        self.assertEqual(json.loads(seen[0].data.decode("utf-8"))["model"], "qwen/qwen3.8-27b")

    def test_malformed_json_triggers_fallback(self) -> None:
        def fake_urlopen(req, timeout=30):
            if "openrouter.ai" in req.full_url:
                return _FakeResponse("not-json")
            return _FakeResponse({"choices": [{"message": {"content": "recovered"}}]})

        provider, text, errors = ask_ai.run_with_fallback(
            prompt="hi",
            env={"OPENROUTER_API_KEY": "test-or-key", "GROQ_API_KEY": "test-groq-key"},
            urlopen=fake_urlopen,
            err_stream=io.StringIO(),
        )

        self.assertEqual(provider, "groq")
        self.assertEqual(text, "recovered")
        self.assertIn("invalid JSON", errors[0])

    def test_secret_redacted_on_error_echo(self) -> None:
        secret = "dummy-super-secret-value-12345"

        def fake_urlopen(req, timeout=30):
            raise _http_error(req.full_url, 401, f"bad key {secret}")

        err = io.StringIO()
        provider, text, errors = ask_ai.run_with_fallback(
            prompt="hi",
            env={"OPENROUTER_API_KEY": secret},
            urlopen=fake_urlopen,
            err_stream=err,
        )

        self.assertIsNone(provider)
        self.assertIsNone(text)
        checkpoint = ask_ai.build_checkpoint_message(errors)
        self.assertNotIn(secret, err.getvalue())
        self.assertNotIn(secret, checkpoint)
        self.assertIn("[REDACTED]", checkpoint)

    def test_main_all_missing_keys_prints_checkpoint_and_exits_nonzero(self) -> None:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with mock.patch.dict(ask_ai.os.environ, {}, clear=True):
            with mock.patch.object(sys, "stdout", stdout), mock.patch.object(sys, "stderr", stderr):
                code = ask_ai.main(["hello"])

        self.assertEqual(code, 1)
        self.assertEqual(stdout.getvalue(), "")
        self.assertIn("CHECKPOINT:", stderr.getvalue())
        self.assertIn("no provider API keys set", stderr.getvalue())

    def test_main_empty_prompt_exits_two(self) -> None:
        stderr = io.StringIO()
        with mock.patch.object(sys, "stdin", io.StringIO("   \n")), mock.patch.object(sys, "stderr", stderr):
            code = ask_ai.main([])

        self.assertEqual(code, 2)
        self.assertIn("empty prompt", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
