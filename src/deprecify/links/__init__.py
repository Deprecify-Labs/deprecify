"""Spec changes meet code: which lines a breaking change or deprecation reaches.

* `routes`: the operations in both versions of a spec, and the servers they are served from
* `match`, `sdk`: the operation a call uses, by its URL (raw HTTP) or its SDK method's name
* `sent`, `python_fields`, `js_fields`, `reader`: the request fields a call writes out, so
  a removed field points at the calls that send it, and a new required one at those that don't
* `join`:   `link()`, which puts them together into a `CodeReport`
"""

from deprecify.links.join import CodeReport, Place, Reach, link

__all__ = ["CodeReport", "Place", "Reach", "link"]
