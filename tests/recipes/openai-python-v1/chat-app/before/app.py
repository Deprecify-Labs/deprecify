"""Ask the model."""
import os

import openai
from openai.error import InvalidRequestError, RateLimitError as Slow

openai.api_key = os.getenv("OPENAI_API_KEY")


def ask(prompt):
    try:
        resp = openai.ChatCompletion.create(
            model="gpt-4o",  # the model
            messages=[{"role": "user", "content": prompt}],
            request_timeout=30,
        )
    except (Slow, openai.error.Timeout):
        return None
    except InvalidRequestError:
        raise
    message = resp["choices"][0]["message"]
    return message["content"], resp["usage"]["total_tokens"]


def stream(prompt):
    chunks = openai.ChatCompletion.create(model="gpt-4o", messages=[], stream=True)
    for chunk in chunks:
        yield chunk["choices"][0]["delta"].get("content", "")


def embed(text, key):
    data = openai.Embedding.create(input=text, engine="text-embedding-3-small", api_key=key)
    return [d["embedding"] for d in data["data"]]


def transcribe(path):
    with open(path, "rb") as f:
        return openai.Audio.transcribe("whisper-1", f)["text"]


def download(file_id):
    return openai.File.download(id=file_id)


def details(job):
    found = openai.FineTuningJob.retrieve(id=job)
    return found.to_dict()
