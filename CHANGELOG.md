# Changelog

All notable changes to Deprecify. Versions follow [Semantic Versioning](https://semver.org/).
What scripts and workflows rely on stays stable until 3.0: the
[guide](docs/GUIDE.md#what-20-promises) says exactly what that covers.

From 0.9.1, every merge to `main` that changes the package is released automatically, and
each release's notes are on the [GitHub Releases](https://github.com/Deprecify-Labs/deprecify/releases)
page. This file keeps the highlights.

## 2.0.0

Deprecify now audits your code, and everything it finds is in one dashboard on your own computer.
Free, with no account, and your code never leaves your machine. Nothing that 1.0 promised changes: your
scripts and workflows keep working.

- **A new dashboard** (`deprecify ui`), now part of every install: a health score out of 100, every
  problem in one list with the code beside it, the services your code talks to, every deadline, and
  search with ⌘K. Light and night colours.
- **Security problems** in your packages, checked on your computer against a list that is downloaded
  once a day: how serious each is, the version that fixes it, which files import the package, what
  brings it in, and whether the upgrade breaks something we know of. Harmful packages are always
  critical. The download says nothing about you or your code, and Settings can turn it off.
- **Your own code**: secret keys written in a file (never shown in full), database queries built from
  what a user sends, certificate checks that are switched off, and GitHub workflows that strangers can
  use or that run code which can change. Each check was right at least 95 times in 100 on public code.
- **Code map**: every file as a box, coloured by its worst problem.
- **Licences**: what each one lets you do and asks of you, for the way your app is used, with your own
  rules in `deprecify.toml`. `deprecify notices` writes the notices file to ship with an app.
- **Every package in one chart**: rings with your app in the middle, the packages you chose and what
  they bring in, coloured by health or by licence. Also as a graph and a list.
- **Old and unused packages**, and versions of Python, Node.js and Java that get no more security
  updates.
- **Will it break?** compares two versions of a package and names the lines of your code that use
  something the new one no longer has. The packages are read, never run.
- **Fix it**: one click makes the change on a copy of your last commit, updates the lockfile, runs
  your tests before and after in a container, and shows every file in red and green. Save it to a new
  branch and copy the pull request's title and description. Your own files and branch aren't touched.
- **Fix plan**: what to fix first, and your score after each step.
- **`deprecify audit`**: everything the dashboard finds, in the terminal, as JSON, SARIF, Markdown or
  HTML, with `--fail-on` for CI. `--since` compares with an earlier report and counts only what is new.
- **Share**: the whole dashboard as one HTML file that opens anywhere and loads nothing from the web,
  without code in it unless you choose that.
- **GitHub Action**: `audit: true` checks everything, on every pull request and every morning, with one
  comment that says what is new and what is fixed. Off unless you ask for it.
- **AI assistants** can ask for the whole audit (`audit_repository`), and about a package before they add
  it (`check_package`): whether it exists, is harmful, is unsafe, and its licence.
- **The Docker image** keeps the history in `/data`.
- **History**: how the score moved, and which problems are new, gone or more serious.
- **Ignore a problem** for a while or until it changes, with a reason. It is saved in
  `deprecify.toml`, in your repository, so your team shares it.
- HTML reports have the same look as the dashboard.
- **A new website**, in the same look: the [whole dashboard on an example](https://deprecify.pages.dev/try)
  with nothing to install, twelve open-source projects in it, checked every week, and the whole guide.
- An app without a build system can be tested: only what it needs is installed, as uv does it. Before,
  `migrate --verify` stopped when such an app had two folders of code.
- A test run says *Not tested* when it can't reach the change: Python tests for an npm package, or a
  package that wasn't there while the tests ran.
- When a provider names several new models for a retired one, the dashboard lets you choose.
- The openai 0.x to 1.x recipe writes a client that also starts without an API key, as 0.x did. The
  newest openai versions refuse an empty one.
- `migrate` finds requirements with a dash in the name, such as `slack-sdk`, however they are
  spelled. In the AWS SDK for Java recipe, files that share a client move together or not at all. A
  file that isn't UTF-8 text is left alone.
- `migrate --format markdown` says why again when it replaces a model, and names only what it
  changed.

## 1.0.0

Deprecify is stable. Nothing that worked in 0.10.0 changes; this release makes promises about it.

- **What 1.0 promises:** commands, options, exit codes, JSON and SARIF fields, the Action's
  inputs and outputs, and the `--kb` format stay compatible until 2.0. AI fixes,
  `agent-check --agent claude`, migration kits, `--mock` and the MCP server stay experimental.
  See [the guide](docs/GUIDE.md#what-20-promises).
- **Easier to install:** the README, the guide and the website say how to get pipx on macOS,
  Linux and Windows, or how to run it with `uvx` and nothing installed, and why plain `pip`
  usually fails outside a virtual environment.
- `python -m deprecify` works, for when the `deprecify` command isn't on PATH.
- PyPI now describes it as it is: "Catch API changes before they break your app."
- The GitHub Action examples pin `@v1.0.0`.
- CI runs one job per system (6 instead of 20), so a shortage of macOS runners can't hold up a
  change.

## 0.10.0

### Fresher data
- 153 deprecations from 19 providers, 330 model IDs. Google moved three Gemini TTS models'
  shutdown from 18 December 2026 to 30 January 2027 (0.9.3 still says 18 December); Cohere
  `parse-v5.0` (15 February 2027) and `gemini-embedding-001` (14 May 2028) are new.
- `check` says how old its data is ("data from …"), and suggests upgrading after 30 days. The MCP
  server's answers say it too.
- The watcher that proposes new entries runs daily, reads every provider's page again (0 left
  unreadable, from 6), drafts the entry with its source sentence, and opens an issue when a page
  can't be read.

### Windows and macOS
- Tested on Linux, macOS and Windows, with Python 3.12 and 3.14, and installed there with pip,
  pipx and uv, on every change.
- Fixed for Windows: text is read and written as UTF-8 everywhere, paths are shown with `/`,
  CRLF files keep their line endings when fixed, and `--sandbox local` explains that it needs `sh`.

### Safer migrations
- `migrate --apply` writes all of the changes or none. A file edited since it was read stops the
  whole write; a failed write, or Ctrl+C, puts back what was written. It never writes through a
  symbolic link.
- `check`, `migrate` and the dashboard name files and folders they couldn't read, with a plain
  reason, instead of saying nothing was found. An empty folder is "No code here to check".
- A model ID in a Python comment or docstring ("e.g. gpt-4o") is no longer reported: it
  describes the model rather than using it.

### Docs and website
- A shorter README with real output and pictures; the detail moved to `docs/GUIDE.md`,
  `docs/ARCHITECTURE.md` and `docs/LIMITATIONS.md`, which also lists what is experimental.
- The website's Explore page: twelve open-source AI projects checked, line by line. The Pricing
  page is gone: nothing is for sale.
- A new icon, the Sunset D.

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
