"""What a name can be bound to while the scanner walks a file."""

from __future__ import annotations

from dataclasses import dataclass, field

from deprecify.known_apis import KnownApi


@dataclass(frozen=True)
class Sdk:
    """A name bound to an SDK class or object, e.g. `com.openai.client.OpenAIClient()`."""

    api: KnownApi
    symbol: str
    # True when the value comes from a method whose return type isn't known, so it may
    # be a plain String or List: `client.getName()`, or a lambda parameter `r` in
    # `client.getProperties().subscribe(r -> ...)`.
    derived: bool = False
    # What it holds, from its declared type: `PagedIterable<BlobItem>` holds BlobItem.
    element: Sdk | None = None


@dataclass(frozen=True)
class Container:
    """A JDK or Reactor container of SDK objects: `List<Charge>`, `Optional<ChatCompletion>`."""

    element: Sdk


@dataclass(frozen=True)
class Text:
    """A name bound to a string constant, kept so URLs built from it resolve."""

    value: str


# None means "known, but not an SDK": it hides outer bindings.
Binding = Sdk | Container | Text | None


@dataclass
class Scope:
    kind: str  # "file", "class", "method" or "block"
    names: dict[str, Binding] = field(default_factory=dict)


def instance(binding: Sdk | None) -> Sdk | None:
    return Sdk(binding.api, binding.symbol + "()") if binding is not None else None
