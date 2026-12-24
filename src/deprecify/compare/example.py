"""A comparison to try with no key and no cost: 120 invoices, and two made-up models whose
answers are written here. The new one is cheaper, and gets three things wrong on purpose."""

from __future__ import annotations

import json
import zlib

from deprecify.compare.model import Answer, Prompt

OLD, NEW = "example-old-model", "example-new-model"
PRICES = {OLD: (2.50, 10.00), NEW: (0.10, 0.50)}
CURRENCIES = ("GBP", "EUR", "USD")
PENCE, NO_CURRENCY, UNLUCKY = 14, 87, 33  # the invoices the new model trips on


def _facts(number: int) -> dict:
    total = round(20 + (number * 37.31) % 900, 2)
    return {"invoice": f"INV-{1000 + number}", "total": total, "currency": CURRENCIES[number % 3]}


def prompts() -> list[Prompt]:
    found = []
    for number in range(1, 121):
        facts = _facts(number)
        text = (f"Read this invoice into JSON with invoice, total and currency.\n\n"
                f"Invoice {facts['invoice']}. Amount due: {facts['total']:.2f} "
                f"{facts['currency']}. Thank you for your business.")  # fmt: skip
        found.append(Prompt(f"inv-{number:03}", [{"role": "user", "content": text}],
                            {"values": facts}, critical=number == PENCE))  # fmt: skip
    return found


class ExampleApi:
    """Answers like a provider would, from the invoice's own number."""

    url = "https://example.invalid/v1"

    def __init__(self) -> None:
        self.asked: dict[tuple[str, int], int] = {}

    def ask(self, body: dict) -> Answer:
        text, model = body["messages"][-1]["content"], body["model"]
        number = int(text.split("INV-")[1].split(".")[0]) - 1000
        time = self.asked[model, number] = self.asked.get((model, number), 0) + 1
        facts = _facts(number)
        if model == NEW and number == PENCE:
            facts["total"] = round(facts["total"] * 100)
        if model == NEW and number == NO_CURRENCY:
            del facts["currency"]
        if model == NEW and number == UNLUCKY and time in (1, 2):
            facts["currency"] = "GBP or EUR"
        answer = json.dumps(facts)
        noise = zlib.crc32(f"{model}{number}{time}".encode()) % 100 / 100
        return Answer(answer, tokens_in=len(text) // 4, tokens_out=len(answer) // 3,
                      seconds=round((1.4 if model == OLD else 0.7) + noise, 2),
                      model=model)  # fmt: skip
