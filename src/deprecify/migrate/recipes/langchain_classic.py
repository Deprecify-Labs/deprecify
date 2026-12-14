"""LangChain 1.0 moved chains, retrievers, the hub and older modules to langchain-classic:
`from langchain.chains import LLMChain` -> `from langchain_classic.chains import LLMChain`.

The modules moved are the knowledge-base entry's own list. `langchain` 1.0 keeps agents,
messages, tools, chat_models and embeddings, so those imports stay.
"""

from __future__ import annotations

import libcst as cst

from deprecify.migrate.model import Note
from deprecify.migrate.recipe import PythonRecipe
from deprecify.migrate.recipes.pytools import dotted, expr

ENTRY = "langchain-python-v1-classic"
MOVED = {
    "chains", "retrievers", "indexes", "hub", "llms", "vectorstores", "document_loaders",
    "memory", "prompts", "schema", "text_splitter", "callbacks", "output_parsers",
}  # fmt: skip
ONLY = {"embeddings": {"CacheBackedEmbeddings"}}  # modules where only some names moved


def _moved(module: str | None) -> bool:
    parts = (module or "").split(".")
    return len(parts) > 1 and parts[0] == "langchain" and parts[1] in MOVED


class Imports(cst.CSTTransformer):
    def __init__(self, context) -> None:
        super().__init__()
        self.context = context

    def leave_ImportFrom(self, original: cst.ImportFrom, updated: cst.ImportFrom):
        module = dotted(original.module) or ""
        part = module.split(".")[1] if module.startswith("langchain.") else ""
        if part in ONLY and not isinstance(original.names, cst.ImportStar):
            names = {dotted(alias.name) for alias in original.names}
            if not names <= ONLY[part]:
                if names & ONLY[part]:
                    moved = ", ".join(sorted(ONLY[part]))
                    self.context.note(original, f"Import {moved} from langchain_classic")
                return updated
        elif not _moved(module):
            return updated
        return updated.with_changes(
            module=expr(module.replace("langchain", "langchain_classic", 1))
        )

    def leave_Import(self, original: cst.Import, updated: cst.Import):
        aliases = []
        for alias in updated.names:
            name = dotted(alias.name)
            if _moved(name) and alias.asname is None:
                self.context.note(original, f"`import {name}`: change uses of {name} by hand")
            elif _moved(name):
                alias = alias.with_changes(
                    name=expr(name.replace("langchain", "langchain_classic", 1))
                )
            aliases.append(alias)
        return updated.with_changes(names=aliases)


class LangChainClassic(PythonRecipe):
    id = "langchain-classic"
    title = "LangChain 1.0: import moved modules from langchain_classic"
    entries = (ENTRY,)

    def wants(self, text: str) -> bool:
        return "langchain" in text

    def transformers(self):
        return [Imports]

    def rewrite(self, text, file, sites, kb):
        after, notes = super().rewrite(text, file, sites, kb)
        if after != text:
            notes.append(Note(file, 1, self.id, "Add langchain-classic to your requirements"))
        return after, notes
