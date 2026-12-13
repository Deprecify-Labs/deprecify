"""Deprecify: find the APIs your code calls and the breaking changes coming for them."""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("deprecify")
except PackageNotFoundError:  # running from a source checkout without install
    __version__ = "0.0.0"

__all__ = ["__version__"]
