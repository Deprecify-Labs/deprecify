"""A base for recipes that change one method call, at the places `check` found it."""

from __future__ import annotations

import libcst as cst

from deprecify.migrate.recipe import PythonRecipe


class OnLines(cst.CSTTransformer):
    """Calls `fix(call)` for calls to `method` that start on a line the scan flagged."""

    METADATA_DEPENDENCIES = (cst.metadata.PositionProvider,)
    method = ""

    def __init__(self, context) -> None:
        super().__init__()
        self.context, self.lines = context, {site.line for site in context.sites}

    def leave_Call(self, original: cst.Call, updated: cst.Call):
        func = updated.func
        name = func.attr.value if isinstance(func, cst.Attribute) else getattr(func, "value", "")
        if name != self.method or self.context.line(original) not in self.lines:
            return updated
        return self.fix(original, updated)

    def fix(self, original: cst.Call, updated: cst.Call) -> cst.Call:
        raise NotImplementedError

    def renamed(self, updated: cst.Call, new: str) -> cst.Call:
        func = updated.func
        if isinstance(func, cst.Attribute):
            return updated.with_changes(func=func.with_changes(attr=cst.Name(new)))
        return updated.with_changes(func=cst.Name(new))


class MethodRecipe(PythonRecipe):
    transformer: type[OnLines] = OnLines

    def wants(self, text: str) -> bool:
        return self.transformer.method in text

    def transformers(self):
        return [self.transformer]
