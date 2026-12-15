"""The MCP server: Deprecify's answers as tools an AI coding assistant can call.

Runs over stdio, started by the assistant (`deprecify mcp`). Every tool reads the
repository the assistant opened; only `apply_migration` writes, and only when called.
"""

from __future__ import annotations

from typing import Any

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

from deprecify import __version__
from deprecify.assistants import migrations, tools

INSTRUCTIONS = """Deprecify knows which AI models, SDK calls and API endpoints are retired or
deprecated, when, and what replaces them, from each provider's own notice. Before you add
or change a model ID or an SDK call, ask `is_retired`. To find what is already affected in
this repository, call `check_code`. To fix it, show the user `plan_migration` first, and call
`apply_migration` only when they agree (with verify=true when Docker is available)."""
READ = ToolAnnotations(read_only_hint=True, destructive_hint=False, open_world_hint=False)
WRITE = ToolAnnotations(read_only_hint=False, destructive_hint=False, open_world_hint=False)


def build() -> MCPServer:
    server = MCPServer("deprecify", instructions=INSTRUCTIONS, version=__version__)

    @server.tool(annotations=READ, structured_output=True)
    def is_retired(name: str) -> dict[str, Any]:
        """Is this model ID (such as "gpt-4o"), SDK call (such as
        "openai.ChatCompletion.create") or API URL retired or deprecated? Gives the date,
        the replacement the provider names, and the provider's notice."""
        return tools.is_retired(name)

    @server.tool(annotations=READ, structured_output=True)
    def check_code(path: str = ".", file: str | None = None) -> dict[str, Any]:
        """Retired models, removed SDK calls and shut-down endpoints in this repository (or
        in one of its files), most urgent first, with the places that use them."""
        return tools.check_code(path, file)

    @server.tool(annotations=READ, structured_output=True)
    def list_recipes() -> list[dict[str, Any]]:
        """The tested migrations Deprecify can apply, and what each fixes."""
        return migrations.recipes()

    @server.tool(annotations=READ, structured_output=True)
    def plan_migration(path: str = ".", recipe: list[str] | None = None) -> dict[str, Any]:
        """The changes the recipes would make, as unified diffs, and what to check by hand.
        Writes nothing: show this to the user before applying."""
        return migrations.plan(path, recipe)

    @server.tool(annotations=WRITE, structured_output=True)
    def apply_migration(path: str = ".", recipe: list[str] | None = None,
                        verify: bool = False) -> dict[str, Any]:  # fmt: skip
        """Write the recipes' changes. With verify, run the project's tests before and after
        in Docker and write only changes that broke no test. Ask the user first."""
        sandbox = None
        if verify:
            from deprecify.cli.verify_options import cache
            from deprecify.verify import Docker

            if not Docker.available():
                return {"error": "verify needs Docker running; start it or apply without it"}
            sandbox = Docker(cache())
        return migrations.run(path, recipe, verify, sandbox)

    return server
