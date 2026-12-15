"""The documentation an agent gets, and nothing else: the API's spec and the provider's docs
folder (Markdown, text, HTML, YAML and JSON), read in pages so no file floods its context."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

KINDS = (".md", ".mdx", ".txt", ".rst", ".html", ".htm", ".yaml", ".yml", ".json")
PAGE = 20_000  # characters per read
MAX_FILE = 2_000_000


@dataclass
class Docs:
    files: dict[str, str]

    @classmethod
    def gather(cls, spec: Path, folder: Path | None = None) -> Docs:
        files = {spec.name: spec.read_text(encoding="utf-8", errors="replace")}
        for path in sorted(folder.rglob("*")) if folder is not None else ():
            if path.is_file() and path.suffix.lower() in KINDS and path.stat().st_size <= MAX_FILE:
                files[path.relative_to(folder).as_posix()] = path.read_text(
                    encoding="utf-8", errors="replace"
                )
        return cls(files)

    def listing(self) -> str:
        return "\n".join(f"{name} ({len(text):,} characters)" for name, text in self.files.items())

    def read(self, name: str, start: int = 0) -> str:
        """A page of one file, saying where the next one starts."""
        if name not in self.files:
            return f"No file named {name!r}. The files are:\n{self.listing()}"
        text, start = self.files[name], max(0, int(start))
        page = text[start : start + PAGE]
        rest = len(text) - start - len(page)
        return page + (
            f"\n\n[{rest:,} more characters: read again with start={start + len(page)}]"
            if rest > 0
            else ""
        )
