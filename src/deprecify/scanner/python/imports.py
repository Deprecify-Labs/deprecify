"""Layer 4: `import x`, `import x as y` and `from x import y`."""

from __future__ import annotations

import ast

from deprecify.known_apis import match_import
from deprecify.scanner.python.bind import Binder
from deprecify.scanner.python.bindings import Namespace, Scope, Sdk


class Importer(Binder):
    def _bind_import(self, node: ast.Import | ast.ImportFrom, scope: Scope, record: bool) -> None:
        if isinstance(node, ast.Import):
            for alias in node.names:
                api = match_import(alias.name)
                top = alias.name.split(".")[0]
                if api is None:
                    local = alias.asname or top
                    if not isinstance(scope.names.get(local), Namespace):
                        scope.names[local] = None
                    continue
                if record:
                    self._add(api, node.lineno, f"import {alias.name}", "import")
                if alias.asname:
                    scope.names[alias.asname] = Sdk(api, alias.name)
                elif match_import(top) is api:  # import stripe.checkout -> `stripe`
                    scope.names[top] = Sdk(api, top)
                else:  # import google.genai -> only `google.genai.*` is the SDK
                    namespace = scope.names.get(top)
                    if not isinstance(namespace, Namespace):
                        namespace = scope.names[top] = Namespace()
                    namespace.modules[api.import_name] = api
            return

        if node.module is None or node.level:  # relative import: the project's own code
            for alias in node.names:
                if alias.name != "*":
                    scope.names[alias.asname or alias.name] = None
            return
        module_api = match_import(node.module)
        for alias in node.names:
            if alias.name == "*":
                if module_api and record:
                    self._add(module_api, node.lineno, f"from {node.module} import *", "import")
                continue
            local = alias.asname or alias.name
            full = f"{node.module}.{alias.name}"
            api = module_api or match_import(full)  # from google import genai
            if api is None:
                scope.names[local] = None
                continue
            scope.names[local] = Sdk(api, full)
            if record:
                self._add(api, node.lineno, f"from {node.module} import {alias.name}", "import")

    def visit_Import(self, node: ast.Import) -> None:
        self._bind_import(node, self._scope, record=True)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        self._bind_import(node, self._scope, record=True)
