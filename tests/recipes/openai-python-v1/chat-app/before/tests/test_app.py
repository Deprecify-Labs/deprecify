from unittest.mock import patch

import openai

import app


def fake(**kwargs):
    return openai.openai_object.OpenAIObject.construct_from(
        {"choices": [{"message": {"content": "hi"}}], "usage": {"total_tokens": 3}}
    )


def chunks(**kwargs):
    return [
        openai.util.convert_to_openai_object({"choices": [{"delta": {"content": word}}]})
        for word in ("a", "b")
    ]


def test_ask():
    with patch("app.openai.ChatCompletion.create", side_effect=fake) as create:
        assert app.ask("x") == ("hi", 3)
    assert create.call_args.kwargs["timeout"] == 30


def test_stream():
    with patch("openai.ChatCompletion.create", side_effect=chunks):
        assert list(app.stream("x")) == ["a", "b"]


def test_slow():
    with patch.object(openai.ChatCompletion, "create") as create:
        create.side_effect = openai.error.RateLimitError("slow down")
        assert app.ask("x") is None


def test_embed():
    with patch("openai.Embedding.create") as create:
        create.return_value = {"data": [{"embedding": [0.5]}]}
        assert app.embed("x", "key") == [[0.5]]
