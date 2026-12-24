"""What a prompt, an answer and a compared prompt are."""

from __future__ import annotations

from dataclasses import dataclass, field

SAFE, NOT_SAFE, UNSURE = "safe", "not safe", "not enough data"

# What happened to one prompt.
BROKE = "broke"  # worked, now fails, and failed again when re-run
WORSE = "worse"  # did worse, and couldn't be re-run to be sure
STEADY = "same"  # includes the ones that passed when re-run
BETTER = "better"
UNCHECKED = "not checked"  # nothing in `expect`, so nothing says what a right answer is
FAILED = "could not run"


class CompareError(Exception):
    """Something the user has to fix: a bad prompt file, a refused key, a rejected setting."""


class Gone(CompareError):
    """The provider doesn't serve this model (any more)."""


@dataclass(frozen=True)
class Prompt:
    id: str
    messages: list[dict]
    expect: dict = field(default_factory=dict)
    tools: list[dict] = field(default_factory=list)
    options: dict = field(default_factory=dict)  # settings the app sends, such as temperature
    critical: bool = False


@dataclass(frozen=True)
class Answer:
    text: str = ""
    tools: list[dict] = field(default_factory=list)  # [{"name": ..., "arguments": "{...}"}]
    finish: str = "stop"
    tokens_in: int = 0
    tokens_out: int = 0
    seconds: float = 0.0
    model: str = ""  # the exact version the provider says answered
    refused: bool = False
    problem: str = ""  # the model can't take this prompt at all: it counts as a wrong answer
    error: str = ""  # the call didn't work: it says nothing about the model, so isn't counted


@dataclass
class Side:
    """One model's answers to one prompt."""

    answers: list[Answer]
    failures: list[list[str]]  # what was wrong with each answer; [] when it passed
    errors: list[str] = field(default_factory=list)  # calls that didn't work, not counted

    @property
    def passed(self) -> int:
        return sum(not f for f in self.failures)

    @property
    def rate(self) -> float:
        return self.passed / len(self.failures) if self.failures else 0.0

    def example(self, wrong: bool) -> tuple[Answer, list[str]] | None:
        """An answer to show: a wrong one if asked for and there is one, else the first."""
        pairs = list(zip(self.answers, self.failures, strict=True))
        return next((p for p in pairs if bool(p[1]) == wrong), pairs[0] if pairs else None)


@dataclass
class Row:
    """One prompt on both models, and on the re-run, if it had one."""

    prompt: Prompt
    old: Side
    new: Side
    state: str = STEADY
    again: tuple[Side, Side] | None = None
