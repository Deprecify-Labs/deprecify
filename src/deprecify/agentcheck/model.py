"""What an agent check works with: tasks, an agent's attempts at them, and how each went."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Task:
    """A standard integration to build, such as "send one chat message"."""

    id: str
    prompt: str
    expect: list[str]  # operations the code must call successfully: "POST /chat/completions"


@dataclass
class Attempt:
    """One agent's answer to one task."""

    task: str
    code: str  # the program it submitted; empty when it gave none
    turns: int = 0
    cost: float = 0.0  # dollars
    note: str = ""  # why there's no code: a refusal, a budget stop, too many turns


@dataclass
class Outcome:
    """How an attempt went, run against the mock of the API."""

    attempt: Attempt
    passed: bool
    reasons: list[str] = field(default_factory=list)  # why it failed, in plain words
    calls: list[dict] = field(default_factory=list)  # the mock's log: operation, status...
    unknown: list[str] = field(default_factory=list)  # endpoints the spec doesn't have
    deprecated_operations: list[str] = field(default_factory=list)  # the spec marks deprecated
    deprecated_code: list[str] = field(default_factory=list)  # `deprecify check` findings
    output: str = ""  # the end of what the program printed


@dataclass
class Report:
    provider: str
    agent: str
    sandbox: str
    outcomes: list[Outcome] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)  # tasks not tried, and why

    def passed(self) -> int:
        return sum(o.passed for o in self.outcomes)

    def cost(self) -> float:
        return sum(o.attempt.cost for o in self.outcomes)

    def by_task(self) -> dict[str, list[Outcome]]:
        found: dict[str, list[Outcome]] = {}
        for outcome in self.outcomes:
            found.setdefault(outcome.attempt.task, []).append(outcome)
        return found
