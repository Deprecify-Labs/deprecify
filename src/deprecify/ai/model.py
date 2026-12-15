"""The model that proposes a fix when no recipe covers a call: Claude, through the Anthropic SDK.

Off unless asked for (`deprecify migrate --verify --allow-llm`), and only with the user's
own key or sign-in. The request goes from this machine to Anthropic's API, never through
Deprecify. A refusal, or a reply that isn't code, is reported, never applied.
"""

from __future__ import annotations

from dataclasses import dataclass

MODEL = "claude-opus-5-5"
MAX_TOKENS = 16_000  # thinking and reply together: caps what one fix can cost
FALLBACK_BETA = "server-side-fallback-2026-07-01"  # a declined request is retried server-side
RATES = {MODEL: (4.00, 20.00)}  # dollars per million tokens, in and out
FALLBACK_RATES = (5.00, 25.00)  # the dearest model a declined request can be retried on


def dollars(model: str, tokens_in: int, tokens_out: int) -> float:
    rate_in, rate_out = RATES.get(model, FALLBACK_RATES)
    return (tokens_in * rate_in + tokens_out * rate_out) / 1_000_000


def most(tokens_in: int) -> float:
    """The most a request with `tokens_in` can cost, even if it falls back to another model."""
    return (tokens_in * FALLBACK_RATES[0] + MAX_TOKENS * FALLBACK_RATES[1]) / 1_000_000


@dataclass
class Reply:
    text: str
    cost: float
    refused: bool = False


class ClaudeModel:
    name = MODEL

    def __init__(self, client=None, key: str | None = None) -> None:
        if client is None:
            import anthropic  # the `ai` extra

            # No key given: the SDK reads ANTHROPIC_API_KEY, or an `ant auth login` profile.
            client = anthropic.Anthropic(api_key=key) if key else anthropic.Anthropic()
        self.client = client

    def count(self, system: str, prompt: str) -> int:
        """Input tokens, from the free token-counting endpoint."""
        messages = [{"role": "user", "content": prompt}]
        found = self.client.messages.count_tokens(model=MODEL, system=system, messages=messages)
        return found.input_tokens

    def complete(self, system: str, prompt: str) -> Reply:
        with self.client.beta.messages.stream(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            betas=[FALLBACK_BETA],
            fallbacks="default",
            output_config={"effort": "high"},
            system=system,
            messages=[{"role": "user", "content": prompt}],
        ) as stream:
            message = stream.get_final_message()
        cost = dollars(message.model, message.usage.input_tokens, message.usage.output_tokens)
        if message.stop_reason == "refusal":
            return Reply("", cost, refused=True)
        text = "".join(block.text for block in message.content if block.type == "text")
        return Reply(text, cost)
