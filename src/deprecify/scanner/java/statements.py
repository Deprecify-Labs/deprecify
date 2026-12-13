"""Layer 8: methods, blocks, local variables, try, for-each and catch."""

from __future__ import annotations

from tree_sitter import Node

from deprecify.scanner.java.bindings import Scope, Sdk, instance
from deprecify.scanner.java.lambdas import Lambdas
from deprecify.scanner.java.syntax import named, node_text


class Statements(Lambdas):
    def _visit_method_declaration(self, node: Node) -> None:
        self._in_scope(
            "method", node.child_by_field_name("parameters"), node.child_by_field_name("body")
        )

    _visit_constructor_declaration = _visit_method_declaration
    _visit_compact_constructor_declaration = _visit_method_declaration

    def _visit_block(self, node: Node) -> None:
        self._in_scope("block", None, *named(node))

    _visit_constructor_body = _visit_block
    _visit_switch_block = _visit_block

    def _visit_local_variable_declaration(self, node: Node) -> None:
        type_node = node.child_by_field_name("type")
        for declarator in named(node):
            if declarator.type != "variable_declarator":
                continue
            value = declarator.child_by_field_name("value")
            self.visit(value)
            name = node_text(declarator.child_by_field_name("name"))
            self.scopes[-1].names[name] = self._declared(type_node, value)

    def _visit_resource(self, node: Node) -> None:  # try (var c = ...)
        value = node.child_by_field_name("value")
        self.visit(value)
        name = node.child_by_field_name("name")
        if name is not None:
            self.scopes[-1].names[node_text(name)] = self._declared(
                node.child_by_field_name("type"), value
            )
        else:
            for child in named(node):
                self.visit(child)

    def _visit_try_with_resources_statement(self, node: Node) -> None:
        self._in_scope("block", None, *named(node))

    def _visit_enhanced_for_statement(self, node: Node) -> None:
        value = node.child_by_field_name("value")
        self.visit(value)
        scope = Scope("block")
        name = node.child_by_field_name("name")
        type_node = node.child_by_field_name("type")
        if name is not None:  # for (var m : matches) takes the element type
            scope.names[node_text(name)] = (
                self._element_of(value)
                if node_text(type_node) == "var"
                else self._declared_binding(type_node)
            )
        self.scopes.append(scope)
        self.visit(node.child_by_field_name("body"))
        self.scopes.pop()

    def _visit_catch_clause(self, node: Node) -> None:
        scope = Scope("block")
        for param in named(node):
            if param.type != "catch_formal_parameter":
                continue
            caught: Sdk | None = None
            for catch_type in named(param):
                if catch_type.type != "catch_type":
                    continue
                for type_node in named(catch_type):
                    resolved = self._type(type_node)
                    if resolved is not None:  # catch (StripeException e)
                        self._add(resolved.api, type_node, resolved.symbol, "reference")
                        caught = caught or resolved
            name = param.child_by_field_name("name")
            if name is not None:
                scope.names[node_text(name)] = instance(caught)
        self.scopes.append(scope)
        self.visit(node.child_by_field_name("body"))
        self.scopes.pop()
