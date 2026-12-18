"""A first draft of a knowledge-base entry for each new shutdown date, with the sentence that
mentions it, so turning the watcher's news into data takes minutes. A person checks every line.
"""

from __future__ import annotations

from deprecify.dates import find_date_spans


def sentence_at(text: str, at: int, limit: int = 320) -> str:
    """The sentence around position `at`. In a table, which has no full stops, the words
    around it instead, so the quote shows the row the date is in."""
    start = text.rfind(". ", 0, at) + 1
    ends = [i for i in (text.find(". ", at),) if i != -1]
    end = min(ends) + 1 if ends else len(text)
    if end - start > limit:
        start, end = max(0, at - 150), min(len(text), at + 170)
        return "…" + " ".join(text[start:end].split()) + "…"
    return " ".join(text[start:end].split())


def draft(name: str, page: str, text: str, news: list[str]) -> list[str]:
    """TOML drafts for the new dates in `news`, as Markdown code blocks."""
    new_ids = [fact[3:] for fact in news if fact.startswith("id:")]
    wanted = {fact[5:] for fact in news if fact.startswith("date:")}
    blocks, seen, quoted = [], set(), set()
    for start, _end, day in find_date_spans(text):
        if day.isoformat() not in wanted or day in seen:
            continue
        seen.add(day)
        said = sentence_at(text, start)
        if said in quoted:  # one sentence with two dates: one draft
            continue
        quoted.add(said)
        models = [model for model in new_ids if model in said]
        lines = [
            f"# From {page}, which says:",
            f"#   {said}",
            "[[deprecation]]",
            f'id = "{name}-{day.isoformat()}"  # rename: say what shuts down',
            'title = "TODO: what shuts down, in plain words"',
            'kind = "shutdown"  # or removal, end-of-support, deprecation',
            f"sunset = {day.isoformat()}",
        ]
        if models:
            lines.append("models = [" + ", ".join(f'"{m}"' for m in models) + "]")
        lines += [f'source = "{page}"', 'replacement = "TODO, if the notice names one"']
        blocks.append("```toml\n" + "\n".join(lines) + "\n```")
    return blocks
