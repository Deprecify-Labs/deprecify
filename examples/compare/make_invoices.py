"""Writes invoices.jsonl: 200 made-up invoices and what a right answer holds, for
`deprecify compare`. The totals are worked out here, so the expected values are never a guess.

    python examples/compare/make_invoices.py
"""

from __future__ import annotations

import json
import random
from datetime import date, timedelta
from pathlib import Path

COUNT = 200
ASK = """Read this invoice into JSON with exactly these keys:
number (text), date (YYYY-MM-DD), currency (three letters), total (a number: the full amount
of the invoice, tax included, before any payment already made), items (how many lines were billed).
Answer with the JSON only.

"""
SELLERS = [
    "Harbour Print Co",
    "Müller & Söhne GmbH",
    "Café Lumière",
    "Northgate Tools",
    "Oak and Iron Ltd",
    "Studio Ångström",
    "Pérez Hermanos S.L.",
    "Blue Kite Media",
]
GOODS = [
    "A4 posters",
    "Oak shelf",
    "Site visit",
    "Espresso beans 1kg",
    "Steel brackets",
    "Logo design",
    "Copper wire 25m",
    "Translation, 2 pages",
    "Gift boxes",
    "Repair, pump",
]
SIGNS = {"GBP": "£", "EUR": "€", "USD": "$"}


def _money(pence: int, european: bool) -> str:
    text = f"{pence / 100:,.2f}"
    return text.translate(str.maketrans(",.", ".,")) if european else text


def invoice(number: int, dice: random.Random) -> dict:
    currency, european = dice.choice(list(SIGNS)), dice.random() < 0.3
    sign = SIGNS[currency] if dice.random() < 0.6 else f"{currency} "
    day = date(2026, 1, 1) + timedelta(days=dice.randrange(350))
    shown = dice.choice([f"{day:%d %B %Y}", day.isoformat(), f"{day:%B %d, %Y}", f"{day:%d %b %y}"])
    code = f"{dice.choice(['INV', 'R', 'F-26'])}-{dice.randrange(1000, 99999)}"
    lines, subtotal = [], 0
    for name in dice.sample(GOODS, dice.randint(1, 6)):
        count, price = dice.randint(1, 12), dice.randint(250, 48000)
        subtotal += count * price
        lines.append(f"{count} x {name} @ {sign}{_money(price, european)}"
                     f" = {sign}{_money(count * price, european)}")  # fmt: skip
    rate = dice.choice([0, 5, 19, 20])
    tax = (subtotal * rate + 50) // 100
    total = subtotal + tax
    after = [f"Subtotal: {sign}{_money(subtotal, european)}",
             f"VAT {rate}%: {sign}{_money(tax, european)}",
             f"Total: {sign}{_money(total, european)}"]  # fmt: skip
    if dice.random() < 0.35:  # the amount still to pay is not the total
        paid = total // dice.choice([2, 4])
        after += [f"Paid on account: {sign}{_money(paid, european)}",
                  f"Balance due: {sign}{_money(total - paid, european)}"]  # fmt: skip
    text = "\n".join([dice.choice(SELLERS), f"Invoice {code}", f"Date: {shown}",
                      f"Currency: {currency}", *lines, *after])  # fmt: skip
    values = {"number": code, "date": day.isoformat(), "currency": currency,
              "total": total / 100, "items": len(lines)}  # fmt: skip
    return {"id": f"inv-{number:03}", "critical": number % 20 == 0, "prompt": ASK + text,
            "options": {"max_completion_tokens": 300}, "expect": {"values": values}}  # fmt: skip


def main() -> None:
    dice = random.Random(2027)
    rows = [json.dumps(invoice(n, dice), ensure_ascii=False) for n in range(1, COUNT + 1)]
    path = Path(__file__).with_name("invoices.jsonl")
    path.write_text("\n".join(rows) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
