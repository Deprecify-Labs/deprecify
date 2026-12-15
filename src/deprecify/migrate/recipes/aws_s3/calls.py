"""S3 calls -> 2.x where the scan resolved a 1.x client: `s3.getObjectAsString(b, k)` ->
`s3.getObjectAsBytes(r -> r.bucket(b).key(k)).asUtf8String()`, `putObject(b, k, text)` with a
RequestBody, listings, and getters (`summary.getKey()` -> `summary.key()`). A call whose 2.x
return type differs, where the value is used, isn't changed."""

from __future__ import annotations

from tree_sitter import Node

from deprecify.migrate.recipes.aws_s3 import names as n
from deprecify.migrate.recipes.aws_s3.credentials import arguments
from deprecify.migrate.recipes.aws_s3.plan import Plan
from deprecify.migrate.recipes.aws_s3.requests import body as request_body
from deprecify.migrate.recipes.aws_s3.requests import rename, wrap
from deprecify.migrate.recipes.treeedits import descendants, text

CLIENTS = ("AmazonS3().", "AmazonS3Client().")


def _call(root: Node, node: Node, method: str, plan: Plan) -> bool:
    """Rewrite one S3 call; False when there's no rewrite for it."""
    args = arguments(node)
    used = node.parent is not None and node.parent.type != "expression_statement"
    if method in n.CALLS:
        new, setters, after = n.CALLS[method]
        if len(args) != len(setters) or (used and not after):
            return False
        rename(node, new, plan)
        wrap(node, setters, args, plan)
        if after:
            plan.edit(node.end_byte, node.end_byte, after)
    elif method == "putObject" and len(args) == 3 and not used:
        body = request_body(root, args[2])
        if body is None:
            return False
        plan.needed.add(n.REQUEST_BODY)
        wrap(node, ("bucket", "key"), args, plan)
        plan.edit(args[1].end_byte, args[2].start_byte, f", RequestBody.{body}(")
        plan.edit(args[2].end_byte, args[2].end_byte, ")")
    elif method == "listBuckets" and not args:
        plan.edit(node.end_byte, node.end_byte, ".buckets()")
    else:
        return False
    return True


def _listing(node: Node, inner: Node, plan: Plan) -> None:
    """`s3.listObjectsV2(b).getObjectSummaries()` -> `...listObjectsV2(r -> ...).contents()`."""
    args = arguments(inner)
    if len(args) != 1:
        return plan.fail(node, n.UNSUPPORTED.format(code=text(node)))
    pair = (text(inner.child_by_field_name("name")), text(node.child_by_field_name("name")))
    rename(inner, "listObjectsV2", plan)
    wrap(inner, ("bucket",), args, plan)
    plan.put(node, f"{n.LISTINGS[pair]}()", start=node.child_by_field_name("name").start_byte)  # type: ignore[union-attr]


def _getter(node: Node, method: str, plan: Plan) -> None:
    for kind, getters in n.GETTERS.items():
        if plan.resolved(node, f".{kind}().{method}"):
            if method not in getters:
                plan.fail(node, n.UNSUPPORTED.format(code=text(node)))
            elif getters[method] != f"{method}()":
                name = node.child_by_field_name("name")
                plan.put(node, getters[method], start=name.start_byte if name else None)
            return


def rewrite(root: Node, plan: Plan) -> None:
    for node in descendants(root):
        if node.type != "method_invocation" or plan.inside(node):
            continue
        method, inner = text(node.child_by_field_name("name")), node.child_by_field_name("object")
        first = (
            text(inner.child_by_field_name("name"))
            if inner and inner.type == "method_invocation"
            else ""
        )
        if (first, method) in n.LISTINGS and any(
            plan.resolved(node, f"{c}{first}().{method}") for c in CLIENTS
        ):
            _listing(node, inner, plan)  # type: ignore[arg-type]
        elif any(plan.resolved(node, c + method) for c in CLIENTS):
            if not _call(root, node, method, plan):
                plan.fail(node, n.UNSUPPORTED.format(code=" ".join(text(node).split())))
        else:
            _getter(node, method, plan)
