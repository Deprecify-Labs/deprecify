"""Tests: mock targets that name 0.x classes, and fake responses built the 0.x way.

patch("app.openai.ChatCompletion.create") -> patch("openai.resources.chat.Completions.create"):
patching the resource class reaches every client, as patching 0.x's class did.
OpenAIObject.construct_from({...}) -> openai.types.chat.ChatCompletion.construct(**{...}),
which builds nested objects without checking every field, as fakes need.
"""

from __future__ import annotations

import re

import libcst as cst

from deprecify.migrate.recipes.openai_v1.arguments import old_call
from deprecify.migrate.recipes.openai_v1.fakes import patch_target, response_type
from deprecify.migrate.recipes.openai_v1.names import METHODS, RESOURCES
from deprecify.migrate.recipes.pytools import add_imports, expr, names, string

TARGET = re.compile(r"(?:[\w.]*\.)?openai\.([A-Z]\w*)\.(\w+)")
FAKES = {"openai.openai_object.OpenAIObject.construct_from", "openai.util.convert_to_openai_object"}


class Testing(cst.CSTTransformer):
    METADATA_DEPENDENCIES = (cst.metadata.QualifiedNameProvider,)

    def __init__(self, context) -> None:
        super().__init__()
        self.context, self.needs_openai = context, False

    def leave_SimpleString(self, original: cst.SimpleString, updated: cst.SimpleString):
        text = string(original)
        match = TARGET.fullmatch(text or "")
        found = old_call({f"openai.{match[1]}.{match[2]}"}) if match else None
        if found is None or found[0] not in RESOURCES or found[:2] not in METHODS:
            return updated
        quote = original.value[len(original.prefix)]
        target = f"openai.resources.{patch_target(*found)}"
        return updated.with_changes(value=f"{quote}{target}{quote}")

    def leave_Call(self, original: cst.Call, updated: cst.Call):
        patched = self._patch_object(original, updated)
        if patched is not None:
            return patched
        if names(self, original.func) & FAKES and updated.args:
            kind = response_type(updated.args[0].value)
            if kind is None:
                self.context.note(original, "Build this fake response with an openai.types class")
                return updated
            self.needs_openai = True
            data = cst.Module([]).code_for_node(updated.args[0].value)
            return expr(f"openai.types.{kind}.construct(**{data})")
        return updated

    def _patch_object(self, original: cst.Call, updated: cst.Call) -> cst.Call | None:
        """patch.object(openai.ChatCompletion, "create") and monkeypatch.setattr(...)."""
        if len(updated.args) < 2:
            return None
        method = string(updated.args[1].value)
        classes = {q.split(".")[1] for q in names(self, original.args[0].value)
                   if q.count(".") == 1 and q.startswith("openai.")}  # fmt: skip
        found = old_call({f"openai.{c}.{method}" for c in classes}) if method else None
        if found is None or found[0] not in RESOURCES or found[:2] not in METHODS:
            return None
        cls, attr = patch_target(*found).rsplit(".", 1)
        self.needs_openai = True
        first = updated.args[0].with_changes(value=expr(f"openai.resources.{cls}"))
        second = updated.args[1].with_changes(value=cst.SimpleString(f'"{attr}"'))
        return updated.with_changes(args=[first, second, *updated.args[2:]])

    def leave_Assign(self, original: cst.Assign, updated: cst.Assign):
        """mock.return_value = {"choices": [...]}: 1.x code reads attributes, not keys."""
        target = original.targets[0].target if len(original.targets) == 1 else None
        kind = response_type(updated.value)
        if not (isinstance(target, cst.Attribute) and target.attr.value == "return_value" and kind):
            return updated
        self.needs_openai = True
        data = cst.Module([]).code_for_node(updated.value)
        return updated.with_changes(value=expr(f"openai.types.{kind}.construct(**{data})"))

    def leave_ImportFrom(self, original: cst.ImportFrom, updated: cst.ImportFrom):
        module = cst.Module([]).code_for_node(original.module) if original.module else ""
        return cst.RemoveFromParent() if module == "openai.openai_object" else updated

    def leave_SimpleStatementLine(self, original, updated):
        return updated if updated.body else cst.RemoveFromParent()

    def leave_Module(self, original: cst.Module, updated: cst.Module) -> cst.Module:
        return add_imports(updated, ["openai"]) if self.needs_openai else updated
