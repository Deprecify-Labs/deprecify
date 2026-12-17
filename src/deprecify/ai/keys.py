"""The user's Anthropic API key: kept in the operating system's keychain, never in a file
Deprecify writes, never in the repository, and never sent anywhere but Anthropic's API."""

from __future__ import annotations

import os

from deprecify.extras import missing

SERVICE, NAME = "deprecify", "anthropic-api-key"


def _keyring():
    try:
        import keyring  # the `ai` extra
    except ImportError:
        return None
    return keyring


def stored() -> str | None:
    """The key saved with `deprecify key set` (or the dashboard), if any."""
    keyring = _keyring()
    if keyring is None:
        return None
    try:
        return keyring.get_password(SERVICE, NAME)
    except Exception:  # no usable keychain on this machine
        return None


def store(key: str) -> None:
    keyring = _keyring()
    if keyring is None:
        raise RuntimeError(missing("saving a key", "ai"))
    keyring.set_password(SERVICE, NAME, key.strip())


def forget() -> bool:
    keyring = _keyring()
    if keyring is None or stored() is None:
        return False
    keyring.delete_password(SERVICE, NAME)
    return True


def source() -> str:
    """Where the key will come from, in words, without showing it."""
    if stored():
        return "the key saved in this machine's keychain"
    if os.environ.get("ANTHROPIC_API_KEY"):
        return "ANTHROPIC_API_KEY"
    return "an `ant auth login` sign-in or ANTHROPIC_AUTH_TOKEN, if there is one"
