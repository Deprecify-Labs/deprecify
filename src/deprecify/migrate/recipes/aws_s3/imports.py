"""1.x imports -> 2.x imports, and the 1.x class names in the code -> their 2.x names.

A file that imports any other 1.x class (another service, or S3 classes without a rewrite
here) stays on 1.x: catching 2.x exceptions there could miss 1.x ones.
"""

from __future__ import annotations

from tree_sitter import Node

from deprecify.migrate.recipes.aws_s3 import names as n
from deprecify.migrate.recipes.aws_s3.plan import Plan
from deprecify.migrate.recipes.treeedits import Edit, descendants, text

ENDPOINTS = "com.amazonaws.client.builder.AwsClientBuilder"  # for EndpointConfiguration
REGIONS = {"GovCloud": "US_GOV_WEST_1"}  # 1.x constants whose 2.x name differs


def read(root: Node, plan: Plan) -> list[Node]:
    """The file's 1.x imports, noting in `plan` the classes it can rename."""
    found = []
    for node in root.named_children:
        if node.type != "import_declaration":
            continue
        name = text(next((c for c in node.named_children if c.type == "scoped_identifier"), None))
        if not name.startswith("com.amazonaws"):
            continue
        found.append(node)
        whole = any(c.type in ("asterisk", "static") for c in node.children)
        if name in n.CLASSES and not whole:
            plan.local[name.rsplit(".", 1)[1]] = n.CLASSES[name][0]
        elif name == ENDPOINTS and not whole:
            plan.local["AwsClientBuilder"] = ""
        else:
            plan.fail(node, n.UNSUPPORTED.format(code=text(node).rstrip(";")))
    return found


def rename(root: Node, plan: Plan) -> None:
    """1.x class names in types and constants -> 2.x, outside what the other steps replaced."""
    for node in descendants(root):
        if plan.inside(node) or node.type not in ("type_identifier", "field_access"):
            continue
        if node.type == "type_identifier" and plan.local.get(text(node)):
            if node.parent is not None and node.parent.type != "scoped_type_identifier":
                plan.put(node, plan.local[text(node)])
                plan.needed.add(n.IMPORTS[plan.local[text(node)]])
        elif node.type == "field_access" and text(node.child_by_field_name("object")) == "Regions":
            constant = text(node.child_by_field_name("field"))
            if constant == "DEFAULT_REGION" or "Regions" not in plan.local:
                plan.fail(node, n.UNSUPPORTED.format(code=text(node)))
            else:
                plan.put(node, f"Region.{REGIONS.get(constant, constant)}")
                plan.needed.add(n.IMPORTS["Region"])


def finish(root: Node, found: list[Node], plan: Plan) -> None:
    """Replace the 1.x imports with the 2.x ones the new code uses."""
    source, wanted = root.text or b"", sorted(plan.needed)
    for index, node in enumerate(found):
        after = source[node.end_byte : node.end_byte + 2]  # the line's end, CRLF on Windows
        end = node.end_byte + (2 if after == b"\r\n" else 1 if after[:1] == b"\n" else 0)
        new = "".join(f"import {i};\n" for i in wanted) if index == 0 else ""
        plan.edits.append(Edit(node.start_byte, end, new))
