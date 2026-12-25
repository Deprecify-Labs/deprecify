"""SPDX licence expressions: "MIT OR Apache-2.0", "(MIT AND BSD-3-Clause)", "GPL-2.0-only WITH
Classpath-exception-2.0". Read into nested tuples: ("OR", left, right), or a licence's name."""

from __future__ import annotations

import re

_PARTS = re.compile(r"\(|\)|[^\s()]+")
_LATER = re.compile(r"(-only|-or-later|\+)$", re.I)

Tree = str | tuple


def base(name: str) -> str:
    """GPL-3.0-or-later, GPL-3.0-only and GPL-3.0+ ask the same of you: GPL-3.0."""
    return _LATER.sub("", name)


def parse(text: str) -> Tree | None:
    """None when it isn't an expression. AND binds tighter than OR, and WITH tighter still."""
    parts, at = _PARTS.findall(text), 0

    def peek() -> str:
        return parts[at].upper() if at < len(parts) else ""

    def take() -> str:
        nonlocal at
        at += 1
        return parts[at - 1]

    def one() -> Tree:
        if peek() == "(":
            take()
            inside = either()
            if peek() != ")":
                raise ValueError(text)
            take()
            return inside
        if peek() in ("", ")", "AND", "OR", "WITH"):
            raise ValueError(text)
        name = take()
        if peek() == "WITH":
            take()
            if peek() in ("", "(", ")", "AND", "OR", "WITH"):
                raise ValueError(text)
            return f"{name} WITH {take()}"
        return name

    def joined(word: str, inner) -> Tree:
        left = inner()
        while peek() == word:
            take()
            left = (word, left, inner())
        return left

    def either() -> Tree:
        return joined("OR", lambda: joined("AND", one))

    try:
        tree = either()
    except (ValueError, RecursionError):
        return None
    return tree if at == len(parts) else None


def leaves(tree: Tree) -> list[str]:
    return [tree] if isinstance(tree, str) else [*leaves(tree[1]), *leaves(tree[2])]


def written(tree: Tree, inside: str = "") -> str:
    """The tree as text again, with brackets only where they are needed."""
    if isinstance(tree, str):
        return tree
    word, left, right = tree
    text = f"{written(left, word)} {word} {written(right, word)}"
    return f"({text})" if inside == "AND" and word == "OR" else text
