import httpx
from unittest.mock import patch

import openai

import app


def fake(**kwargs):
    return openai.types.chat.ChatCompletion.construct(**{"choices": [{"message": {"content": "hi"}}], "usage": {"total_tokens": 3}})


def chunks(**kwargs):
    return [
        openai.types.chat.ChatCompletionChunk.construct(**{"choices": [{"delta": {"content": word}}]})
        for word in ("a", "b")
    ]


def test_ask():
    with patch("openai.resources.chat.Completions.create", side_effect=fake) as create:
        assert app.ask("x") == ("hi", 3)
    assert create.call_args.kwargs["timeout"] == 30


def test_stream():
    with patch("openai.resources.chat.Completions.create", side_effect=chunks):
        assert list(app.stream("x")) == ["a", "b"]


def test_slow():
    with patch.object(openai.resources.chat.Completions, "create") as create:
        create.side_effect = openai.RateLimitError("slow down", response=httpx.Response(429, request=httpx.Request("POST", "https://api.openai.com/v1")), body=None)
        assert app.ask("x") is None


def test_embed():
    with patch("openai.resources.Embeddings.create") as create:
        create.return_value = openai.types.CreateEmbeddingResponse.construct(**{"data": [{"embedding": [0.5]}]})
        assert app.embed("x", "key") == [[0.5]]
