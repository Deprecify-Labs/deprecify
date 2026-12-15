"""`deprecify mcp`: Deprecify for AI coding assistants (Claude Code, Codex, Cursor, Antigravity).

* `tools`:      the answers: is this model or SDK call retired, and what affects this code
* `migrations`: plan a migration as a diff, and apply it only when asked
* `server`:     the MCP server (stdio) that offers them, with the `mcp` extra
* `setup`:      one-line setup for each assistant, and the instruction snippets that tell
  an assistant to check before it writes model or SDK calls
"""
