# Changelog

All notable changes to Deprecify. Versions follow [Semantic Versioning](https://semver.org/);
until 1.0, a minor version may change command options and output formats.

From 0.9.1, every merge to `main` that changes the package is released automatically, and
each release's notes are on the [GitHub Releases](https://github.com/Deprecify-Labs/deprecify/releases)
page. This file keeps the highlights.

## 0.9.0 (public beta)

The first release on PyPI. Everything below runs on your own machine or in your own CI; nothing
is sent to Deprecify.

### Find and check
- `deprecify scan`: the API SDK calls and raw HTTP calls in Python, JavaScript/TypeScript and
  Java code, for 108 providers, with the versions declared in 16 manifest and lockfile formats.
- `deprecify check`: 151 sourced deprecations from 19 providers, including 328 retired AI model
  IDs, grouped by deadline. Says whether your pinned version breaks now or on upgrade. Text,
  JSON, Markdown, SARIF and HTML output; `--fail-on` for CI.
- `deprecify diff OLD NEW`: breaking changes and deprecations between two OpenAPI specs, and
  with `--code`, the lines of your code each change reaches.

### Fix and verify
- `deprecify migrate`: 8 tested recipes (`model-ids`, `openai-python-v1`, `openai-node-v4`,
  `langchain-classic`, `pinecone-v3-client`, `slack-files-upload-v2`,
  `huggingface-repo-settings`, `aws-java-sdk-s3-v2`). A diff by default; `--apply` writes it.
- `--verify`: your tests before and after, in Docker with no network. Each change is labelled
  verified, needs review or breaks tests; changes that break tests are never written.
- `--allow-llm`: optional AI fixes with your own Anthropic key and spending caps, kept only when
  your tests pass and ran them.

### Where it runs
- A local dashboard (`deprecify ui`, the `ui` extra), on 127.0.0.1 only.
- A GitHub Action: code-scanning alerts and a pull request comment, or one migration pull request
  per recipe. It never merges anything.
- An MCP server for AI coding assistants (`deprecify mcp`, the `mcp` extra) and
  `deprecify assistants` to set it up.

### For API providers
- `deprecify agent-check`: whether AI agents can integrate an API from its docs, scored against
  a mock of the API in Docker.
- Migration kits (prototype): `deprecify kit init|check|action`, and `--kit` on `check` and
  `migrate`.

### Not verified yet
- The AI features (`--allow-llm`, `agent-check --agent claude`) are tested with a fake model and
  recorded runs only; no run against Anthropic's API has been made yet.
- Continuous integration runs on Linux only. macOS has been tested by hand; Windows has not.
- MCP setup is tested in Claude Code only, not yet in Codex, Cursor or Antigravity.
- Migration kits fix renames only.

See [ROADMAP.md](ROADMAP.md) and [V1_CHECKLIST.md](V1_CHECKLIST.md) for what comes before 1.0.
