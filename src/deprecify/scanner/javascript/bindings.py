"""What a name can be bound to while the scanner walks a file."""

from __future__ import annotations

from dataclasses import dataclass, field

from deprecify.known_apis import KnownApi


@dataclass(frozen=True)
class Sdk:
    """A name bound to an SDK package, class or object, e.g. `openai()`."""

    api: KnownApi
    symbol: str


@dataclass(frozen=True)
class Text:
    """A name bound to a string constant, kept so URLs built from it resolve."""

    value: str


@dataclass(frozen=True)
class Module:
    """A name bound to one of the project's own modules: `require("./openai")`."""

    exports: tuple[tuple[str, Sdk], ...]


# None means "known, but not an SDK": it hides outer bindings.
Binding = Sdk | Text | Module | None


@dataclass
class Scope:
    kind: str  # "module", "function", "arrow" or "class"
    names: dict[str, Binding] = field(default_factory=dict)
    attrs: dict[str, Binding] = field(default_factory=dict)  # class scopes: this.<field>
    owner: Scope | None = None  # methods: the class scope they belong to


def member_of(binding: Binding, name: str) -> Binding:
    if isinstance(binding, Module):  # const { client } = require("./openai")
        return dict(binding.exports).get(name)
    if not isinstance(binding, Sdk):
        return None
    if name == "default":  # require("x").default and { default: X } are the package
        return binding
    return Sdk(binding.api, f"{binding.symbol}.{name}")
