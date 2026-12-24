"""`deprecify compare` as one self-contained HTML page. Prompts and answers are shown as text,
never as HTML; they can hold customers' data, so think before sharing the file."""

from __future__ import annotations

from deprecify.output.compare_text import basis, limits, table
from deprecify.output.html import esc, page

TONE = {"safe": "later", "not safe": "overdue", "not enough data": "d30"}
STATE = {"broke": "overdue", "worse": "d30", "better": "later"}
SHOWN = 200


def _text(text: str) -> str:
    return f"<pre style='white-space:pre-wrap'><code>{esc(text or '(nothing)')}</code></pre>"


def _side(name: str, side: dict) -> str:
    wrong = "".join(f"<li>{esc(w)}</li>" for w in side["wrong"])
    return (f"<h3>{esc(name)}: passed {side['passed']} of {side['runs']}</h3>"
            f"{f'<ul>{wrong}</ul>' if wrong else ''}"
            f"{_text(side['answer'])}")  # fmt: skip


def _item(item: dict, old: str, new: str) -> str:
    critical = " · critical" if item["critical"] else ""
    open_ = " open" if item["state"] == "broke" else ""
    return (f"<details{open_}><summary><span class='badge {STATE.get(item['state'], 'nodate')}'>"
            f"{esc(item['state'])}</span><span class='title'>{esc(item['id'])}</span>"
            f"<div class='meta'>{esc('; '.join(item['new']['wrong']) or 'passed')}{critical}</div>"
            f"</summary><div class='body'><h3>Prompt</h3>"
            f"{_text(item['prompt'])}{_side(old, item['old'])}"
            f"{_side(new, item['new'])}</div></details>")  # fmt: skip


def render(result: dict) -> str:
    old, new = result["old"]["model"], result["new"]["model"]
    body = f"<h2><span class='badge {TONE[result['verdict']]}'>{esc(result['verdict'])}</span></h2>"
    body += "".join(f"<p>{esc(reason)}.</p>" for reason in result["reasons"])
    rows = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>"
                   for a, b, c in table(result))  # fmt: skip
    body += f"<table><tr><th></th><th>{esc(old)}</th><th>{esc(new)}</th></tr>{rows}</table>"
    body += "".join(f"<p>{esc(text)}</p>" for text in
                    (basis(result) + ".", *(f"Note: {n}." for n in result["notes"]),
                     *limits(result)))  # fmt: skip
    changed = [i for i in result["items"] if i["state"] != "same"]
    order = ["broke", "worse", "could not run", "better", "not checked"]
    changed.sort(key=lambda i: (order.index(i["state"]), not i["critical"]))
    body += f"<h2>Prompts that differ ({len(changed)})</h2>"
    body += "".join(_item(item, old, new) for item in changed[:SHOWN])
    if len(changed) > SHOWN:
        body += f"<p>{len(changed) - SHOWN} more are in the JSON output.</p>"
    return page(
        f"{old} to {new}", f"Model comparison on {result['name']}, {result['date'][:10]}", body
    )
