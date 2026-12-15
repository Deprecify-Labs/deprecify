"""Reading and writing text files in the encoding they came in.

UTF-8, with or without a byte-order mark, and UTF-16, which Windows PowerShell writes
for `pip freeze > requirements.txt`.
"""

from __future__ import annotations

import codecs
from pathlib import Path

_BOMS = (
    (codecs.BOM_UTF8, "utf-8-sig"),
    (codecs.BOM_UTF16_LE, "utf-16"),
    (codecs.BOM_UTF16_BE, "utf-16"),
)


def encoding_of(raw: bytes) -> str:
    return next((name for bom, name in _BOMS if raw.startswith(bom)), "utf-8")


def decode(raw: bytes) -> str:
    return raw.decode(encoding_of(raw), errors="replace").lstrip("﻿")


def read(path: Path) -> str:
    return decode(path.read_bytes())


def write(path: Path, text: str, like: bytes) -> None:
    """Write `text` in the encoding `like` (the file's bytes as read) used."""
    encoding = encoding_of(like)
    if encoding == "utf-16":  # keep the byte order the file had
        bom = like[:2]
        codec = "utf-16-le" if bom == codecs.BOM_UTF16_LE else "utf-16-be"
        path.write_bytes(bom + text.encode(codec))
    else:
        path.write_bytes(text.encode(encoding))
