"""The dashboard's AI key setting. A key is saved in this machine's keychain and never sent
back to the page: GET says only whether one is saved and where AI fixes will get theirs."""

from __future__ import annotations

from starlette.requests import Request
from starlette.responses import JSONResponse

from deprecify.ai import keys

BAD = "that doesn't look like an Anthropic API key"


def _status(code: int = 200) -> JSONResponse:
    return JSONResponse({"saved": keys.stored() is not None, "source": keys.source()}, code)


async def ai_key(request: Request) -> JSONResponse:
    if request.method == "DELETE":
        keys.forget()
    elif request.method == "POST":
        try:
            key = (await request.json()).get("key")
        except (ValueError, AttributeError):
            return JSONResponse({"error": "expected a JSON object"}, status_code=400)
        if not isinstance(key, str) or not key.strip() or len(key) > 300:
            return JSONResponse({"error": BAD}, status_code=400)
        if any(ch.isspace() for ch in key.strip()):
            return JSONResponse({"error": BAD}, status_code=400)
        try:
            keys.store(key)
        except Exception as exc:  # no keyring installed, or no usable keychain here
            return JSONResponse({"error": str(exc) or "no usable keychain"}, status_code=501)
    return _status()
