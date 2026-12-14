"""Pinecone's Python SDK v3 replaced pinecone.init() with a client:
pinecone.init(api_key=K, environment=E) -> pc = pinecone.Pinecone(api_key=K), and
pinecone.Index(...) -> pc.Index(...) in the same file. Only a top-level init() is moved:
the client has to be in scope wherever the old module functions were called."""

from __future__ import annotations

import libcst as cst

from deprecify.migrate.recipe import PythonRecipe
from deprecify.migrate.recipes.pytools import dotted, expr, names

MOVED = {"Index", "list_indexes", "delete_index", "describe_index", "configure_index"}
NOTE = ("Install pinecone-client 3 or later (since v6 the package is `pinecone`). "
        "create_index now needs a spec: ServerlessSpec or PodSpec")  # fmt: skip


class Client(cst.CSTTransformer):
    METADATA_DEPENDENCIES = (cst.metadata.QualifiedNameProvider,)

    def __init__(self, context) -> None:
        super().__init__()
        self.context, self.client, self.depth = context, None, 0

    def visit_Module(self, node: cst.Module) -> None:
        self.client = "pc" if "pc" not in node.code.split() else "pinecone_client"

    def visit_FunctionDef(self, node) -> None:
        self.depth += 1

    def leave_FunctionDef(self, original, updated):
        self.depth -= 1
        return updated

    def leave_Expr(self, original: cst.Expr, updated: cst.Expr):
        call = original.value
        if not isinstance(call, cst.Call) or "pinecone.init" not in names(self, call.func):
            return updated
        if self.depth:
            self.context.note(original, "Not changed: pinecone.init() runs inside a function; "
                              "make one Pinecone client where its users can reach it")  # fmt: skip
            self.client = None
            return updated
        keep = [
            a for a in updated.value.args if not (a.keyword and a.keyword.value == "environment")
        ]
        if keep:
            keep[-1] = keep[-1].with_changes(comma=cst.MaybeSentinel.DEFAULT)
        made = updated.value.with_changes(func=expr("pinecone.Pinecone"), args=keep)
        self.context.note(original, NOTE)
        return cst.Assign([cst.AssignTarget(cst.Name(self.client))], made)

    def leave_Call(self, original: cst.Call, updated: cst.Call):
        found = {
            q.split(".", 1)[1] for q in names(self, original.func) if q.startswith("pinecone.")
        }
        method = next(iter(found & MOVED), None)
        if method is None or self.client is None or dotted(original.func) is None:
            return updated
        call = updated.with_changes(func=expr(f"{self.client}.{method}"))
        if method == "list_indexes":  # v3 returns an IndexList; names() gives the old list
            return cst.Call(cst.Attribute(call, cst.Name("names")))
        return call


class PineconeV3(PythonRecipe):
    id = "pinecone-v3-client"
    title = "Pinecone v3: pinecone.init() to a Pinecone client"
    entries = ("pinecone-python-init-removed",)

    def wants(self, text: str) -> bool:
        return "pinecone" in text

    def transformers(self):
        return [Client]
