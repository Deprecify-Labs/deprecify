"""Layer 6: parameters, classes and their fields, and nested scopes."""

from __future__ import annotations

from tree_sitter import Node

from deprecify.scanner.java.bindings import Scope
from deprecify.scanner.java.syntax import named, node_text
from deprecify.scanner.java.values import Values


class Declarations(Values):
    def _bind_params(self, params: Node | None, scope: Scope) -> None:
        if params is not None and params.type == "identifier":  # lambda x -> ...
            scope.names[node_text(params)] = None
            return
        for param in named(params):
            name = param.child_by_field_name("name")
            if param.type == "spread_parameter":  # String... args
                declarator = next(
                    (c for c in named(param) if c.type == "variable_declarator"), None
                )
                name = declarator.child_by_field_name("name") if declarator else None
            if param.type == "identifier":  # lambda x -> ...
                scope.names[node_text(param)] = None
            elif name is not None:
                scope.names[node_text(name)] = self._declared_binding(
                    param.child_by_field_name("type")
                )

    def _class(self, node: Node) -> None:
        superclass = node.child_by_field_name("superclass")
        for type_node in named(superclass) + named(node.child_by_field_name("interfaces")):
            for candidate in [type_node, *named(type_node)]:
                resolved = self._type(candidate)
                if resolved is not None:  # class Client extends StripeClient
                    self._add(resolved.api, candidate, resolved.symbol, "reference")
                    break
        scope = Scope("class")
        self._bind_params(node.child_by_field_name("parameters"), scope)  # record components
        body = node.child_by_field_name("body")
        members = named(body)
        for member in list(members):
            if member.type == "enum_body_declarations":
                members.extend(named(member))
        for member in members:  # fields are visible in every method, wherever declared
            if member.type in ("field_declaration", "constant_declaration"):
                type_node = member.child_by_field_name("type")
                for declarator in named(member):
                    if declarator.type == "variable_declarator":
                        name = node_text(declarator.child_by_field_name("name"))
                        scope.names[name] = self._declared(
                            type_node, declarator.child_by_field_name("value")
                        )
        self.scopes.append(scope)
        for member in members:
            if member.type in ("field_declaration", "constant_declaration"):
                for declarator in named(member):
                    self.visit(declarator.child_by_field_name("value"))
            elif member.type != "enum_body_declarations":
                self.visit(member)
        self.scopes.pop()

    def _in_scope(self, kind: str, params: Node | None, *bodies: Node | None) -> None:
        scope = Scope(kind)
        self._bind_params(params, scope)
        self.scopes.append(scope)
        for body in bodies:
            self.visit(body)
        self.scopes.pop()
