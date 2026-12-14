"""openai.error is gone in 1.x: its classes live at the top level, some under new names,
and the ones answering an HTTP status are built from a response."""

from __future__ import annotations

import libcst as cst

from deprecify.migrate.recipes.openai_v1.names import ERRORS, TOP_LEVEL_ERRORS
from deprecify.migrate.recipes.pytools import add_imports, dotted, expr, names

REQUEST = 'httpx.Request("POST", "https://api.openai.com/v1")'


def old_error(qualified: set[str]) -> str | None:
    """ "RateLimitError" for openai.error.RateLimitError (and 0.x's top-level few)."""
    for name in qualified:
        head, _, last = name.rpartition(".")
        if (head == "openai.error" and last in ERRORS) or (
            head == "openai" and last in TOP_LEVEL_ERRORS
        ):
            return last
    return None


class Errors(cst.CSTTransformer):
    METADATA_DEPENDENCIES = (cst.metadata.QualifiedNameProvider,)

    def __init__(self, context) -> None:
        super().__init__()
        self.context, self.needs, self.plain = context, set(), False

    def visit_Module(self, node: cst.Module) -> None:
        self.plain = "\nimport openai\n" in "\n" + node.code

    def leave_Attribute(self, original: cst.Attribute, updated: cst.Attribute):
        """openai.error.X -> openai.Y, and oe.X -> oe.Y where oe was openai.error."""
        old = old_error(names(self, original))
        base = dotted(original.value)
        if old is None or base is None:
            return updated
        base = base.removesuffix(".error") if base.endswith(".error") else base
        return expr(f"{base}.{ERRORS[old][0]}")

    def leave_ImportFrom(self, original: cst.ImportFrom, updated: cst.ImportFrom):
        module = dotted(original.module)
        if module not in ("openai.error", "openai") or isinstance(original.names, cst.ImportStar):
            return updated
        aliases = []
        for alias in updated.names:
            name = dotted(alias.name) or ""
            new = ERRORS.get(name, (None,))[0]
            if module == "openai" and name not in TOP_LEVEL_ERRORS:
                aliases.append(alias)
            elif new is None:
                self.context.note(original, f"openai.error.{name} has no 1.x counterpart")
                return updated
            else:
                local = alias.asname.name.value if alias.asname else name
                asname = None if local == new else cst.AsName(cst.Name(local))
                aliases.append(alias.with_changes(name=cst.Name(new), asname=asname))
        if module == "openai" and aliases == list(updated.names):
            return updated
        aliases[-1] = aliases[-1].with_changes(comma=cst.MaybeSentinel.DEFAULT)
        return updated.with_changes(module=cst.Name("openai"), names=aliases)

    def leave_Import(self, original: cst.Import, updated: cst.Import):
        """`import openai.error` -> `import openai` (dropped if that's there already)."""
        aliases = []
        for alias in updated.names:
            if dotted(alias.name) != "openai.error":
                aliases.append(alias)
            elif alias.asname or not self.plain:
                aliases.append(alias.with_changes(name=cst.Name("openai")))
        if not aliases:
            return cst.RemoveFromParent()
        aliases[-1] = aliases[-1].with_changes(comma=cst.MaybeSentinel.DEFAULT)
        return updated.with_changes(names=aliases)

    def leave_SimpleStatementLine(self, original, updated):
        return updated if updated.body else cst.RemoveFromParent()

    def leave_Call(self, original: cst.Call, updated: cst.Call):
        """Raising one: 1.x errors need the request or response they came from."""
        old = old_error(names(self, original.func))
        if old is None or old == "OpenAIError":
            return updated
        new, status = ERRORS[old]
        message = updated.args[0].value if updated.args and not updated.args[0].keyword else None
        text = cst.Module([]).code_for_node(message) if message is not None else '""'
        func = cst.Module([]).code_for_node(updated.func)
        if status is not None:
            self.needs.add("httpx")
            response = f"httpx.Response({status}, request={REQUEST})"
            return expr(f"{func}({text}, response={response}, body=None)")
        if new == "APIError":
            return expr(f"{func}({text}, request=None, body=None)")
        return expr(f"{func}(request=None)")  # APITimeoutError, APIConnectionError

    def leave_Module(self, original: cst.Module, updated: cst.Module) -> cst.Module:
        return add_imports(updated, sorted(self.needs))
