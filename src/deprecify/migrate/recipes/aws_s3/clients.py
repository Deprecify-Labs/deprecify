"""Making the client: `AmazonS3ClientBuilder.standard().withRegion(...).build()` ->
`S3Client.builder().region(...).build()`, `defaultClient()` -> `S3Client.create()`, and the
`new AmazonS3Client(...)` constructors, which AWS's own migration tool leaves to people:
those used us-east-1 when no region was set, where `S3Client.create()` would throw."""

from __future__ import annotations

from tree_sitter import Node

from deprecify.migrate.recipes.aws_s3 import names as n
from deprecify.migrate.recipes.aws_s3.credentials import arguments, credentials, made
from deprecify.migrate.recipes.aws_s3.imports import REGIONS
from deprecify.migrate.recipes.aws_s3.plan import Plan, declared_type
from deprecify.migrate.recipes.treeedits import descendants, text

REGION = n.IMPORTS["Region"]


def _setting(root: Node, name: str, args: list[Node], plan: Plan) -> str | None:
    """One `withX(...)` of the 1.x builder as its 2.x setter."""
    arg = args[0] if len(args) == 1 else None
    if name == "withRegion" and arg is not None:
        plan.needed.add(REGION)
        constant = text(arg.child_by_field_name("field")) if arg.type == "field_access" else ""
        if text(arg.child_by_field_name("object")) == "Regions" and constant != "DEFAULT_REGION":
            return f".region(Region.{REGIONS.get(constant, constant)})"
        if arg.type == "string_literal" or declared_type(root, text(arg)) == "String":
            return f".region(Region.of({text(arg)}))"
    if name == "withCredentials" and arg is not None:
        provider = credentials(arg, plan)
        return f".credentialsProvider({provider})" if provider else None
    if name == "withPathStyleAccessEnabled" and arg is not None:
        return f".forcePathStyle({text(arg)})"
    endpoint = (
        arguments(arg)
        if arg is not None and made(arg, "AwsClientBuilder.EndpointConfiguration")
        else []
    )
    if name == "withEndpointConfiguration" and len(endpoint) == 2:
        plan.needed |= {n.URI, REGION}
        url, region = (text(a) for a in endpoint)
        return f".endpointOverride(URI.create({url})).region(Region.of({region}))"
    return None


def rewrite(root: Node, plan: Plan) -> None:
    builder = "AmazonS3ClientBuilder" if "AmazonS3ClientBuilder" in plan.local else None
    for node in descendants(root):
        if plan.inside(node):
            continue
        if made(node, "AmazonS3Client") and "AmazonS3Client" in plan.local:
            args = arguments(node)
            provider = credentials(args[0], plan) if len(args) == 1 else None
            if args and provider is None:
                plan.fail(node, n.UNSUPPORTED.format(code=text(node)))
                continue
            plan.needed |= {n.IMPORTS["S3Client"], REGION}  # 1.x's constructors: us-east-1
            setting = f".credentialsProvider({provider})" if args else ""
            plan.put(node, f"S3Client.builder().region(Region.US_EAST_1){setting}.build()")
        obj = node.child_by_field_name("object") if node.type == "method_invocation" else None
        if builder is None or obj is None or text(obj) != builder:
            continue
        links, outer = [node], node  # the chain's calls, innermost first
        while (
            (up := outer.parent) is not None
            and up.type == "method_invocation"
            and (up.child_by_field_name("object") == outer)
        ):
            links.append(outer := up)
        plan.needed.add(n.IMPORTS["S3Client"])
        names = [text(link.child_by_field_name("name")) for link in links]
        if names == ["defaultClient"]:
            plan.put(outer, "S3Client.create()")
            continue
        settings = [
            _setting(root, name, arguments(link), plan)
            for name, link in zip(names, links, strict=True)
        ][1:-1]
        if names[0] != "standard" or names[-1] != "build" or None in settings:
            plan.fail(outer, n.UNSUPPORTED.format(code=" ".join(text(outer).split())))
            continue
        plan.put(node, "S3Client.builder()")  # each link in place, keeping the chain's layout
        for link, setting in zip(links[1:-1], settings, strict=True):
            plan.put(link, setting[1:], start=link.child_by_field_name("name").start_byte)  # type: ignore[index,union-attr]
