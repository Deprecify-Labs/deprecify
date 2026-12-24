"""`deprecify compare` as text: the verdict first, then what it rests on."""

from __future__ import annotations

SHOWN = 10
NOT_COVERED = "anything outside these prompts, and anything `expect` doesn't check, such as tone"


def percent(value: float | None) -> str:
    return "–" if value is None else f"{value:.1%}"


def money(value: float | None) -> str:
    return "–" if value is None else f"${value:,.2f}"


def table(result: dict) -> list[tuple[str, str, str]]:
    """Label, old and new, for every number worth showing side by side."""
    old, new = result["old"], result["new"]
    seconds = [f"{m['seconds']:.1f} s" if m["seconds"] else "–" for m in (old, new)]
    rows = [("Passed the checks", percent(old["pass_rate"]), percent(new["pass_rate"])),
            ("Cost, 1,000 calls", money(old["cost_per_1000"]), money(new["cost_per_1000"])),
            ("Typical time", *seconds)]  # fmt: skip
    if old["refused"] or new["refused"]:
        rows.append(("Refused", str(old["refused"]), str(new["refused"])))
    return rows


def basis(result: dict) -> str:
    text = (f"{result['checked']} of {result['prompts']} prompts checked, {result['runs']} runs "
            "each on both models")  # fmt: skip
    if result["difference"] is None:
        return text
    low, high = result["range"]
    return (f"{text}. Difference: {result['difference'] * 100:+.1f} points "
            f"(95% range {low * 100:+.1f} to {high * 100:+.1f}; {-result['margin'] * 100:.0f} is "
            "allowed)")  # fmt: skip


def limits(result: dict) -> list[str]:
    """What the verdict doesn't say, on every report."""
    found = [f"Not covered: {NOT_COVERED}."]
    if result["verdict"] == "safe":
        found.insert(0, "Safe means: on these prompts, for these checks. A problem in up to "
                        f"{result['could_miss']:.1%} of prompts like these could still go "
                        "unseen.")  # fmt: skip
    return found


def plain(text: str) -> str:
    """An answer can hold terminal codes: show them, never run them."""
    return "".join(c if c.isprintable() else " " for c in text)


def render(result: dict) -> str:
    old, new = result["old"]["model"], result["new"]["model"]
    lines = [f"{result['verdict'].upper()}: {old} to {new}"]
    lines += [f"  {plain(reason)}" for reason in result["reasons"]]
    rows = [("", old, new), *table(result)]
    widths = [max(len(row[i]) for row in rows) for i in range(3)]
    lines.append("")
    lines += [f"  {a:<{widths[0]}}   {b:>{widths[1]}}   {c:>{widths[2]}}" for a, b, c in rows]
    wrong = [i for i in result["items"] if i["state"] in ("broke", "worse")]
    if wrong:
        lines.append("")
    for item in sorted(wrong, key=lambda i: (i["state"], not i["critical"]))[:SHOWN]:
        mark = "✖" if item["state"] == "broke" else "?"
        name = plain(item["id"]) + (" (critical)" if item["critical"] else "")
        lines.append(f"  {mark} {name}: {plain('; '.join(item['new']['wrong']))}")
    if len(wrong) > SHOWN:
        lines.append(f"  and {len(wrong) - SHOWN} more")
    lines += ["", basis(result) + "."]
    lines += [f"Note: {plain(note)}." for note in result["notes"]]
    return "\n".join([*lines, *limits(result)]) + "\n"
