"""Asks a model through OpenAI's Chat Completions API, or any server that speaks it (Ollama,
vLLM and many hosts do). Requests go from this machine straight to that server.

The key goes to that server only: redirects aren't followed, and plain http is for this
machine alone. It never appears in an error message.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from urllib.parse import urlsplit

from deprecify.compare.cost import TIMED_OUT, UNREADABLE
from deprecify.compare.model import Answer, CompareError, Gone
from deprecify.compare.reply import read_answer, read_error

OPENAI = "https://api.openai.com/v1"
LOCAL = {"localhost", "127.0.0.1", "::1"}
TRIES, TIMEOUT, LONGEST_WAIT = 4, 120, 30


class _NoRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def is_local(url: str) -> bool:
    return urlsplit(url).hostname in LOCAL


class ChatApi:
    def __init__(self, url: str = OPENAI, key: str | None = None, sleep=time.sleep) -> None:
        parts = urlsplit(url)
        if not parts.hostname or parts.username or not (
                parts.scheme == "https" or (parts.scheme == "http" and is_local(url))):  # fmt: skip
            raise CompareError(f"{url}: use an https address, or http on this machine")
        self.url, self._key, self._sleep = url.rstrip("/"), key, sleep
        self._opener = urllib.request.build_opener(_NoRedirects)

    def ask(self, body: dict) -> Answer:
        """One answer. Busy or broken servers are tried again; what can't work stops the run."""
        answer = Answer(error="no answer")
        for attempt in range(TRIES):
            wait = min(2.0**attempt, LONGEST_WAIT)
            started = time.monotonic()
            try:
                data = self._send(body)
                return read_answer(data, time.monotonic() - started)
            except urllib.error.HTTPError as exc:
                with exc:
                    answer = self._refused(exc.code, read_error(exc), body["model"])
                if answer.problem:
                    return answer
                after = exc.headers.get("Retry-After", "")
                wait = min(float(after), LONGEST_WAIT) if after.isdecimal() else wait
            except TimeoutError:
                return Answer(error=TIMED_OUT)  # it may have been charged for: don't pay twice
            except ValueError:
                return Answer(error=UNREADABLE)
            except OSError as exc:
                answer = Answer(error=f"couldn't reach {urlsplit(self.url).hostname}: "
                                      f"{exc.__class__.__name__}")  # fmt: skip
            if attempt < TRIES - 1:
                self._sleep(wait)
        return answer

    def _send(self, body: dict) -> dict:
        headers = {"Content-Type": "application/json", "User-Agent": "deprecify"}
        if self._key:
            headers["Authorization"] = f"Bearer {self._key}"
        request = urllib.request.Request(
            f"{self.url}/chat/completions", json.dumps(body).encode(), headers, method="POST"
        )
        opener = self._opener
        with opener.open(request, timeout=TIMEOUT) as response:
            return json.load(response)

    def _refused(self, status: int, error: dict, model: str) -> Answer:
        code, said = str(error.get("code") or ""), str(error.get("message") or "")[:300]
        if self._key:
            said = said.replace(self._key, "[key]")
        host = urlsplit(self.url).hostname
        if status in (401, 403):
            raise CompareError(f"{host} refused the key (HTTP {status}): check it's right, and "
                               f"allowed to use {model}")  # fmt: skip
        if status == 404 or code == "model_not_found":
            raise Gone(f"{host} doesn't serve {model}")
        if code == "insufficient_quota":
            raise CompareError(f"{host} says this account has no credit left")
        if code == "context_length_exceeded":
            return Answer(problem="the prompt is too long for this model")
        if status in (408, 409, 429) or status >= 500:
            return Answer(error=f"{host} answered HTTP {status}")
        raise CompareError(f"{model} refuses this request, so your app would fail too: {said}\n"
                           "Try it with other settings: --old-set or --new-set NAME=VALUE, or "
                           "NAME= to leave one out")  # fmt: skip
