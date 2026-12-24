"""Checks one answer against what the prompt expects. Only certain checks: no AI judge."""

from __future__ import annotations

import json
import re

from deprecify.compare.model import Answer

FENCE = re.compile(r"\A\s*```[a-zA-Z]*\s*\n(.*?)\n?```\s*\Z", re.DOTALL)
MISSING = object()


def failures(answer: Answer, expect: dict) -> list[str]:
    """What is wrong with an answer, in words; empty when it passes."""
    if answer.problem:
        return [answer.problem]
    if answer.refused:
        return ["refused to answer"]
    if answer.finish == "length":
        return ["the answer was cut off by the app's own length limit"]
    if not answer.text.strip() and not answer.tools:
        return ["empty answer"]
    fold = str.casefold if expect.get("ignore_case") else str
    text, found = answer.text, []
    if expect.get("json") or "values" in expect:
        found += _json(text, expect, fold)
    if "label" in expect and fold(text.strip()) != fold(expect["label"].strip()):
        found.append(f"expected {expect['label']!r}, got {_short(text.strip())}")
    found += [
        f"doesn't contain {t!r}" for t in expect.get("contains", []) if fold(t) not in fold(text)
    ]
    found += [f"contains {t!r}" for t in expect.get("excludes", []) if fold(t) in fold(text)]
    if "tool" in expect:
        found += _tool(answer.tools, expect, fold)
    return found


def _json(text: str, expect: dict, fold) -> list[str]:
    fenced = FENCE.match(text)
    try:
        data = json.loads(fenced[1] if fenced and expect.get("fenced") else text)
    except (ValueError, RecursionError):
        return ["JSON inside a ``` block, not plain JSON" if fenced else "not valid JSON"]
    return _values(data, expect.get("values", {}), expect, fold)


def _values(data: object, wanted: dict, expect: dict, fold) -> list[str]:
    found = []
    for path, value in wanted.items():
        got = data
        for part in [path] if isinstance(data, dict) and path in data else path.split("."):
            if isinstance(got, list) and part.isdecimal() and int(part) < len(got):
                got = got[int(part)]
            else:
                got = got.get(part, MISSING) if isinstance(got, dict) else MISSING
        if got is MISSING:
            found.append(f"{path}: missing")
        elif not _same(got, value, expect.get("tolerance", 0), fold):
            found.append(f"{path}: expected {_short(value)}, got {_short(got)}")
    return found


def _same(got: object, wanted: object, tolerance: float, fold) -> bool:
    numbers = [isinstance(v, int | float) and not isinstance(v, bool) for v in (got, wanted)]
    if all(numbers):
        return abs(got - wanted) <= tolerance + 1e-9
    if isinstance(got, str) and isinstance(wanted, str):
        return fold(got) == fold(wanted)
    return type(got) is type(wanted) and got == wanted


def _tool(calls: list[dict], expect: dict, fold) -> list[str]:
    wanted, names = expect["tool"], [c["name"] for c in calls]
    if wanted is None:
        return [f"called {names[0]}, and should have answered"] if names else []
    if names != [wanted["name"]]:
        return [f"expected one call to {wanted['name']}, got {', '.join(names) or 'no call'}"]
    try:
        data = json.loads(calls[0]["arguments"] or "{}")
    except ValueError:
        return [f"{names[0]}: its arguments aren't valid JSON"]
    return [f"{names[0]}: {f}" for f in _values(data, wanted.get("arguments", {}), expect, fold)]


def _short(value: object) -> str:
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    text = text if len(text) <= 60 else text[:57] + "..."
    return repr(text) if isinstance(value, str) else text
