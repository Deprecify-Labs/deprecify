"""What a name can be bound to while the scanner walks a file."""

from __future__ import annotations

from dataclasses import dataclass, field

from deprecify.known_apis import KnownApi


@dataclass(frozen=True)
class Sdk:
    """A name bound to an SDK module, class or object, e.g. `openai.OpenAI()`."""

    api: KnownApi
    symbol: str


@dataclass
class Namespace:
    """`import google.genai` binds `google`, but only `google.genai.*` is the SDK."""

    modules: dict[str, KnownApi] = field(default_factory=dict)


@dataclass(frozen=True)
class Text:
    """A name bound to a string constant, kept so URLs built from it resolve."""

    value: str


# What a name can mean. None means "known, but not an SDK": it hides outer bindings.
Binding = Sdk | Namespace | Text | None


@dataclass
class Scope:
    kind: str  # "module", "class" or "function"
    names: dict[str, Binding] = field(default_factory=dict)
    attrs: dict[str, Binding] = field(default_factory=dict)  # class scopes: self.<attr>
    self_name: str | None = None  # methods: the first parameter, usually "self"
    owner: Scope | None = None  # methods: the class scope they belong to
