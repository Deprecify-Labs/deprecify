"""Why a file couldn't be read, in words a person can act on, not a Python exception name."""

from __future__ import annotations

import configparser
import json
import tomllib
from xml.etree.ElementTree import ParseError


def why(exc: BaseException) -> str:
    """The reason `exc` stopped a file being read, such as "isn't UTF-8 text"."""
    if isinstance(exc, UnicodeDecodeError):
        return "isn't UTF-8 text"
    if isinstance(exc, json.JSONDecodeError):
        return f"isn't valid JSON (line {exc.lineno}: {exc.msg})"
    if isinstance(exc, tomllib.TOMLDecodeError):
        return f"isn't valid TOML ({exc})"
    if isinstance(exc, ParseError):
        return f"isn't valid XML ({exc})"
    if isinstance(exc, configparser.Error):
        return "isn't a valid settings file"
    if isinstance(exc, SyntaxError):
        return f"doesn't parse (line {exc.lineno}: {exc.msg})"
    if isinstance(exc, PermissionError):
        return "no permission to read it"
    if isinstance(exc, FileNotFoundError):
        return "a link to a file that isn't there, or removed during the scan"
    if isinstance(exc, IsADirectoryError):
        return "a folder, not a file"
    if isinstance(exc, RecursionError):
        return "nested too deeply to read"
    if isinstance(exc, OSError):
        return exc.strerror or str(exc)
    if isinstance(exc, AttributeError):
        return "not the shape this kind of file has"
    return f"{exc.__class__.__name__}: {exc}"
