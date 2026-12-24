"""Gets the answers a comparison needs: saved ones first, then paid calls, several at a time."""

from __future__ import annotations

from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from typing import Protocol

from deprecify.compare.answers import Store, fingerprint
from deprecify.compare.cost import OverBudget, Price, Wallet, most
from deprecify.compare.model import Answer, CompareError

Say = Callable[[str], None]


class Api(Protocol):
    url: str

    def ask(self, body: dict) -> Answer: ...


@dataclass(frozen=True)
class Want:
    """`count` answers to one request, after the first `start`. `salt` keeps the two sides'
    answers apart when a model is compared with itself."""

    prompt: str
    body: dict
    start: int
    count: int
    salt: str = ""


class Asker:
    def __init__(self, api: Api, store: Store, wallet: Wallet, prices: dict[str, Price],
                 workers: int = 8, say: Say = lambda text: None) -> None:  # fmt: skip
        self.api, self.store, self.wallet, self.prices = api, store, wallet, prices
        self.workers, self.say = workers, say
        self.stopped = ""  # why the run ended early, if it did

    def key(self, want: Want) -> str:
        return fingerprint(self.api.url, want.body, want.salt)

    def missing(self, want: Want) -> int:
        return max(0, want.start + want.count - len(self.store.get(self.key(want))))

    def most(self, wants: list[Want]) -> tuple[int, float]:
        """How many calls are still to be paid for, and the most they can cost."""
        calls, cost = 0, 0.0
        for want in wants:
            if needed := self.missing(want):
                calls += needed
                cost += needed * most(self._price(want.body["model"]), want.body)
        return calls, cost

    def _price(self, model: str) -> Price:
        if model not in self.prices:
            raise CompareError(f"no price is known for {model}, so its cost can't be limited: add "
                               f"--price {model}=IN,OUT (dollars per million tokens)")  # fmt: skip
        return self.prices[model]

    def gather(self, wants: list[Want]) -> list[list[Answer]]:
        """The answers to each want, in order. Fewer than asked for if the money ran out."""
        jobs = [i for i, want in enumerate(wants) for _ in range(self.missing(want))]
        errors: dict[int, list[Answer]] = {}
        if jobs and not self.stopped:
            pool = ThreadPoolExecutor(min(self.workers, len(jobs)))
            try:
                futures = {pool.submit(self._pay, wants[i]): i for i in jobs}
                for done, future in enumerate(as_completed(futures), 1):
                    if (answer := future.result()).error:
                        errors.setdefault(futures[future], []).append(answer)
                    if done == len(jobs) or done % max(1, len(jobs) // 4) == 0:
                        self.say(f"  {done} of {len(jobs)} calls, ${self.wallet.spent:.2f} spent")
            except OverBudget as exc:
                self.stopped = str(exc)
            finally:  # what has arrived is saved; what hasn't started is never sent
                pool.shutdown(cancel_futures=True)
        found = []
        for i, want in enumerate(wants):
            saved = self.store.get(self.key(want))[want.start : want.start + want.count]
            found.append(saved + errors.get(i, [])[: want.count - len(saved)])
        return found

    def _pay(self, want: Want) -> Answer:
        price = self._price(want.body["model"])
        held = most(price, want.body)
        self.wallet.hold(held)
        answer = Answer(error="not sent")
        try:
            answer = self.api.ask(want.body)
        finally:
            self.wallet.settle(held, price, answer)
        if not answer.error:
            self.store.add(self.key(want), want.body["model"], want.prompt, answer)
        return answer
