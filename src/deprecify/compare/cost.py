"""What calls cost, and a limit no run can go past.

Before a call is sent, the most it can cost is set aside; if that doesn't fit in this run's
limit or the month's, the call isn't sent. Both count in the same file as AI fixes.
"""

from __future__ import annotations

import json
import threading

from deprecify.ai.budget import Budget
from deprecify.compare.model import Answer, CompareError

# Dollars per million tokens, in and out. OpenAI's standard prices, read on 24 December 2026:
# https://developers.openai.com/api/docs/pricing
PRICES = {"gpt-4o": (2.50, 10.00), "gpt-4o-mini": (0.15, 0.60), "gpt-6-luna": (0.10, 0.50),
          "gpt-5.6-luna": (0.20, 1.20), "gpt-5.4-nano": (0.20, 1.25)}  # fmt: skip
PRICES_FROM = "24 December 2026"
LIMITS = ("max_completion_tokens", "max_tokens")

# Errors where the provider may have charged for the call all the same.
TIMED_OUT, UNREADABLE = "no answer in time", "an answer that isn't a Chat Completions answer"

Price = tuple[float, float]


class OverBudget(CompareError):
    """The next call could go past a spending limit."""


def parse_prices(values: list[str]) -> dict[str, Price]:
    """--price MODEL=IN,OUT, in dollars per million tokens."""
    found = {}
    for value in values:
        model, _, rates = value.rpartition("=")
        try:
            rate_in, rate_out = (float(r) for r in rates.split(","))
        except ValueError:
            rate_in = rate_out = -1.0
        if not model or not (0 <= rate_in < 1e6 and 0 <= rate_out < 1e6):
            raise CompareError(f"--price {value}: write it as MODEL=IN,OUT, such as gpt-4o=2.5,10")
        found[model] = (rate_in, rate_out)
    return found


def dollars(price: Price, tokens_in: float, tokens_out: float) -> float:
    return (tokens_in * price[0] + tokens_out * price[1]) / 1_000_000


def most(price: Price, body: dict) -> float:
    """The most a request can cost. A token is at least one byte, so its size in bytes is
    never fewer than its tokens; the answer stops at its limit."""
    sent = json.dumps([body.get("messages"), body.get("tools"), body.get("response_format")],
                      ensure_ascii=False)  # fmt: skip
    limit = next(body[name] for name in LIMITS if name in body)
    return dollars(price, len(sent.encode("utf-8", "replace")) + 100, limit)


class Wallet:
    """`Budget`, safe to use from several calls at once."""

    def __init__(self, budget: Budget) -> None:
        self.budget, self._held, self._lock = budget, 0.0, threading.Lock()

    @property
    def spent(self) -> float:
        return self.budget.spent

    def hold(self, amount: float) -> None:
        with self._lock:
            if why := self.budget.refuses(self._held + amount) if amount else None:
                raise OverBudget(f"stopped at the spending limit: {why}")
            self._held += amount

    def settle(self, held: float, price: Price, answer: Answer) -> None:
        """Swap what was set aside for what it cost, or for the most it could have, if the
        provider may have charged for an answer that never arrived."""
        cost = dollars(price, answer.tokens_in, answer.tokens_out)
        if answer.error in (TIMED_OUT, UNREADABLE):
            cost = held
        with self._lock:
            self._held -= held
            if cost:
                self.budget.charge(cost)
