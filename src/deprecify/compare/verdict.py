"""Safe, not safe, or not enough data. The numbers behind the rules were chosen by simulation:
see docs/COMPARE.md.

A model gives different answers to the same question, so one wrong answer proves nothing.
A prompt that does clearly worse on the new model is run again on both, and only counts as
broken if it fails again.
"""

from __future__ import annotations

import math

from deprecify.compare.model import (
    BETTER,
    BROKE,
    FAILED,
    NOT_SAFE,
    SAFE,
    STEADY,
    UNSURE,
    WORSE,
    Row,
    Side,
)  # fmt: skip

SUSPECT_GAP = 0.66  # did worse in 2 runs of 3
AGAIN = 5  # runs of each model when a suspect is run again
MAX_UNRUN = 0.05  # of the prompts that couldn't be compared
WEAK = 0.8  # below this, the old model or the checks are the problem


def suspect(row: Row) -> bool:
    gap = row.old.rate - row.new.rate
    return gap > 0 if row.prompt.critical else gap >= SUSPECT_GAP


def confirmed(row: Row, old: Side, new: Side) -> bool:
    """Whether a re-run shows the same break. A critical prompt needs less to count."""
    allowed = 2 if row.prompt.critical else 1
    return old.passed >= AGAIN - 1 and new.passed <= allowed


def could_miss(prompts: int) -> float:
    """With no break in `prompts` prompts, the largest share that could still break (95%)."""
    return 1 - 0.05 ** (1 / prompts) if prompts else 1.0


def spread(rows: list[Row]) -> tuple[float, float, float]:
    """How much more often the new model passes, and the range that is likely to hold it (95%)."""
    gaps = [row.new.rate - row.old.rate for row in rows]
    if not gaps:
        return 0.0, -1.0, 1.0
    mean = sum(gaps) / len(gaps)
    variance = sum((g - mean) ** 2 for g in gaps) / max(1, len(gaps) - 1)
    error = 1.96 * max(math.sqrt(variance), 0.02) / math.sqrt(len(gaps))
    return mean, mean - error, mean + error


def decide(rows: list[Row], margin: float, stopped: str = "") -> tuple[str, list[str]]:
    """The verdict, and why."""
    broke = [r for r in rows if r.state == BROKE]
    scored = [r for r in rows if r.state in (BROKE, WORSE, STEADY, BETTER)]
    mean, low, high = spread(scored)
    if broke:
        count = f"{len(broke)} prompt{'s' if len(broke) > 1 else ''}"
        return NOT_SAFE, [f"{count} worked on the old model, and fail on the new one"]
    if scored and high < -margin:
        return NOT_SAFE, [
            f"the new model passes {-mean:.1%} less often, and {margin:.0%} is allowed"
        ]
    why = [stopped] if stopped else []
    if len(scored) == 0:
        return UNSURE, [*why, "no prompt says what a right answer is: add `expect` to them"]
    if (unrun := sum(r.state == FAILED for r in rows)) > MAX_UNRUN * len(rows):
        why.append(f"{unrun} of {len(rows)} prompts couldn't be compared")
    if worse := sum(r.state == WORSE for r in rows):
        why.append(f"{worse} did worse, and couldn't be run again to be sure")
    if (miss := could_miss(len(scored))) > margin:
        need = math.ceil(math.log(0.05) / math.log(1 - margin))
        why.append(f"with {len(scored)} checked prompts, a problem in up to {miss:.0%} of prompts "
                   f"could go unseen: use at least {need}, or better, 200")  # fmt: skip
    elif low < -margin:
        why.append(f"the new model could pass up to {-low:.1%} less often, and {margin:.0%} is "
                   "allowed: add more prompts")  # fmt: skip
    return (UNSURE, why) if why else (SAFE, [])
