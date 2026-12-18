"""Where a Python file holds prose rather than code: its comments and docstrings.

A model ID named there ("e.g. gpt-4o") describes something; it doesn't use it, so the model-ID
finder skips it. Read with the tokenizer, so a "#" inside a string is never taken for a comment.
"""

from __future__ import annotations

import io
import tokenize
from bisect import bisect_right
from itertools import accumulate

# A string that starts a statement and ends it is a docstring, or text left standing on its own.
_STARTS = {tokenize.NEWLINE, tokenize.NL, tokenize.INDENT, tokenize.DEDENT, tokenize.ENCODING}
_SKIP = {tokenize.COMMENT, tokenize.NL}


def spans(text: str) -> list[tuple[int, int]]:
    """Character ranges of comments and docstrings, in order. Empty if the file doesn't tokenize."""
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(text).readline))
    except (tokenize.TokenError, SyntaxError):
        return []
    starts = [0, *accumulate(len(line) for line in text.splitlines(keepends=True))]

    def offset(row: int, col: int) -> int:
        return starts[row - 1] + col

    found = []
    before = tokenize.NEWLINE
    for i, token in enumerate(tokens):
        if token.type == tokenize.COMMENT:
            found.append((offset(*token.start), offset(*token.end)))
        elif token.type == tokenize.STRING and before in _STARTS:
            after = next(
                (t.type for t in tokens[i + 1 :] if t.type not in _SKIP), tokenize.ENDMARKER
            )
            if after in (tokenize.NEWLINE, tokenize.ENDMARKER):
                found.append((offset(*token.start), offset(*token.end)))
        if token.type not in _SKIP:
            before = token.type
    return found


def inside(found: list[tuple[int, int]], position: int) -> bool:
    i = bisect_right(found, (position, float("inf"))) - 1
    return i >= 0 and found[i][0] <= position < found[i][1]
