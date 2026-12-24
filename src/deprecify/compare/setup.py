"""Puts a comparison together from what the command was given, or from the example."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from deprecify.ai.budget import Budget
from deprecify.compare import example as made_up
from deprecify.compare import result
from deprecify.compare.answers import Store
from deprecify.compare.ask import Asker, Say
from deprecify.compare.cost import PRICES, Wallet, parse_prices
from deprecify.compare.engine import compare
from deprecify.compare.model import CompareError, Gone, Prompt
from deprecify.compare.plan import Plan, estimate, recording
from deprecify.compare.prompts import load, repeated
from deprecify.compare.provider import OPENAI, ChatApi, is_local

MADE_UP = "this is an example: both models and their answers are made up"


@dataclass
class Run:
    plan: Plan
    prompts: list[Prompt]
    asker: Asker
    name: str
    free: bool = False
    needs_key: bool = False
    notes: tuple[str, ...] = ()

    def estimate(self, record: bool = False) -> tuple[int, float]:
        if record:
            return self.asker.most(recording(self.plan, self.prompts, self.asker.api.url))
        return estimate(self.plan, self.prompts, self.asker)

    def record(self) -> str:
        found = self.asker.gather(recording(self.plan, self.prompts, self.asker.api.url))
        good = sum(not answer.error for answers in found for answer in answers)
        wanted = len(self.prompts) * (self.plan.runs + 5)
        text = f"{good} of {wanted} answers from {self.plan.old} are in {self.asker.store.folder}"
        return f"{text}\n{self.asker.stopped}" if self.asker.stopped else text

    def compare(self) -> dict:
        try:
            rows = compare(self.plan, self.prompts, self.asker)
        except Gone as exc:
            raise CompareError(f"{exc}, and not every answer it needs is saved in "
                               f"{self.asker.store.folder}") from None  # fmt: skip
        found = result.summarise(self.plan, rows, self.asker.prices, name=self.name,
                                 stopped=self.asker.stopped,
                                 spent=0.0 if self.free else self.asker.wallet.spent,
                                 notes=self.notes,
                                 example=self.notes == (MADE_UP,))  # fmt: skip
        result.save(found)
        return found


def real(path: Path, old: str, new: str | None, *, prices: list[str], url: str | None,
         key: str | None, folder: Path, budget: Budget, record: bool, say: Say,
         **settings) -> Run:  # fmt: skip
    prompts = load(path)
    if new is None and not record:
        from deprecify.deprecations.loader import load as knowledge

        new = knowledge().final(old)
        if new is None:
            raise CompareError(f"no provider names one replacement for {old}: add --to MODEL")
        say(f"{new} is the replacement its provider names for {old}")
    plan = Plan(old, new or old, **settings)
    local = url is not None and is_local(url)
    rates = {**({} if url else PRICES), **parse_prices(prices)}
    if local:
        rates = {plan.old: (0.0, 0.0), plan.new: (0.0, 0.0), **rates}
    asker = Asker(ChatApi(url or OPENAI, key), Store(folder), Wallet(budget), rates,
                  workers=2 if local else 8, say=say)  # fmt: skip
    copies = repeated(prompts)
    notes = (f"{copies} prompts are copies of others, which makes this look surer than it is",)
    return Run(plan, prompts, asker, path.stem, free=local, needs_key=not key and url is None,
               notes=notes if copies else ())  # fmt: skip


def example(folder: Path) -> Run:
    """Made-up models, in a temporary folder, with made-up money that isn't counted."""
    budget = Budget(100.0, 100.0, folder / "spend.json")
    asker = Asker(made_up.ExampleApi(), Store(folder), Wallet(budget), made_up.PRICES,
                  workers=1)  # fmt: skip
    return Run(Plan(made_up.OLD, made_up.NEW), made_up.prompts(), asker, "example-invoices",
               free=True, notes=(MADE_UP,))  # fmt: skip
