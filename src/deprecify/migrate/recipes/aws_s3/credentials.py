"""1.x credentials providers -> 2.x: `new AWSStaticCredentialsProvider(new
BasicAWSCredentials(id, secret))` -> `StaticCredentialsProvider.create(AwsBasicCredentials
.create(id, secret))`, and the default, environment and profile providers."""

from __future__ import annotations

from tree_sitter import Node

from deprecify.migrate.recipes.aws_s3 import names as n
from deprecify.migrate.recipes.aws_s3.plan import Plan
from deprecify.migrate.recipes.treeedits import text

SIMPLE = {"DefaultAWSCredentialsProviderChain": "DefaultCredentialsProvider",
          "EnvironmentVariableCredentialsProvider": "EnvironmentVariableCredentialsProvider",
          "ProfileCredentialsProvider": "ProfileCredentialsProvider"}  # fmt: skip


def arguments(node: Node) -> list[Node]:
    args = node.child_by_field_name("arguments")
    return [a for a in args.named_children if "comment" not in a.type] if args is not None else []


def made(node: Node, cls: str) -> bool:
    return (
        node.type == "object_creation_expression" and text(node.child_by_field_name("type")) == cls
    )


def credentials(node: Node, plan: Plan) -> str | None:
    """A 1.x credentials provider (or plain credentials) as a 2.x provider; None if unknown."""
    args, use = arguments(node), plan.needed.add
    if made(node, "AWSStaticCredentialsProvider") and len(args) == 1:
        node, args = args[0], arguments(args[0])
    if made(node, "BasicAWSCredentials") and len(args) == 2:
        use(n.IMPORTS["StaticCredentialsProvider"]), use(n.IMPORTS["AwsBasicCredentials"])
        keys = ", ".join(text(a) for a in args)
        return f"StaticCredentialsProvider.create(AwsBasicCredentials.create({keys}))"
    for old, new in SIMPLE.items():
        static = node.type == "method_invocation" and text(node) == f"{old}.getInstance()"
        if (made(node, old) and len(args) <= (old == "ProfileCredentialsProvider")) or static:
            use(n.IMPORTS[new])
            return f"{new}.create({', '.join(text(a) for a in args) if not static else ''})"
    return None
