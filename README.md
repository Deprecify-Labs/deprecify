<p align="center">
  <a href="https://deprecify.pages.dev"><img src="https://raw.githubusercontent.com/Deprecify-Labs/deprecify/main/docs/brand/png/deprecify-logo.png" alt="Deprecify" height="64"></a>
</p>

<p align="center">
  <a href="https://github.com/Deprecify-Labs/deprecify/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/Deprecify-Labs/deprecify/ci.yml?branch=main&label=CI" alt="CI"></a>
  <a href="https://codecov.io/gh/Deprecify-Labs/deprecify"><img src="https://img.shields.io/codecov/c/github/Deprecify-Labs/deprecify" alt="Coverage"></a>
  <a href="https://pypi.org/project/deprecify/"><img src="https://img.shields.io/pypi/v/deprecify" alt="PyPI"></a>
  <a href="https://pypi.org/project/deprecify/"><img src="https://img.shields.io/pypi/pyversions/deprecify" alt="Python versions"></a>
  <a href="https://github.com/Deprecify-Labs/deprecify/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-blue" alt="License: Apache 2.0"></a>
  <a href="https://deprecify.pages.dev"><img src="https://img.shields.io/badge/Website-deprecify.pages.dev-2b59ff" alt="Website"></a>
</p>

<p align="center">
  <b>Catch API changes before they break your app.</b>
  <br/>
  AI models and APIs are retired on fixed dates. Deprecify finds the code that still uses them,
  tells you how long you have, and rewrites the common cases, checked by your own tests.
</p>

<p align="center">
  <a href="#get-started-in-30-seconds"><b>Get started</b></a> &nbsp;&middot;&nbsp;
  <a href="https://github.com/Deprecify-Labs/deprecify/blob/main/docs/GUIDE.md">Guide</a> &nbsp;&middot;&nbsp;
  <a href="#how-it-works">How it works</a> &nbsp;&middot;&nbsp;
  <a href="https://github.com/Deprecify-Labs/deprecify/blob/main/docs/LIMITATIONS.md">Limitations</a> &nbsp;&middot;&nbsp;
  <a href="https://github.com/Deprecify-Labs/deprecify/blob/main/CHANGELOG.md">Changelog</a>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/Deprecify-Labs/deprecify/main/docs/images/readme-hero.jpg" alt="A terminal running deprecify check on a small project: two overdue deprecations and GPT-4o shutting down on 14 January 2027, beside a 3D tower of API calls at sunset" width="900">
</p>

Providers name shutdown dates all the time: a model retires, an endpoint goes, an SDK drops
the call your code makes. The code keeps working until that day, then it doesn't. Deprecify
reads your repository, finds every call, endpoint and model ID that a known deprecation reaches,
and sorts them by deadline.

- **It runs on your machine.** Your code is parsed into syntax trees, never run and never
  uploaded. The deprecation data ships with Deprecify, so a check needs no network and no account.
- **Every finding has a source.** Each of the 153 deprecations links to the provider's own
  notice, and says what replaces it and when it stops working.
- **Fixes are checked, never forced.** Tested recipes rewrite the common cases as a diff. With
  `--verify`, your tests run before and after, and a change that breaks one is never written.
  A person always merges.

---

## Get started in 30 seconds

Needs Python 3.12 or newer, and pipx or uv:

```bash
pipx install deprecify        # or: uv tool install deprecify
deprecify check .
```

**No pipx?** It doesn't come with Python. Install it once, then open a new terminal:

| System | Command |
|---|---|
| macOS | `brew install pipx && pipx ensurepath` |
| Ubuntu, Debian | `sudo apt install pipx && pipx ensurepath` |
| Windows | `py -m pip install --user pipx && py -m pipx ensurepath` |

Or skip installing with [uv](https://docs.astral.sh/uv/getting-started/installation/), which
also fetches Python 3.12+ if you don't have it: `uvx deprecify check .`

Plain `pip install deprecify` usually fails outside a virtual environment: Homebrew, Debian and
Ubuntu stop it with `externally-managed-environment`, and macOS's own Python is too old.

That's it. Here it is on a small support bot that still calls OpenAI the 0.x way with `gpt-4o`,
and uses Claude Sonnet 4.5 (a real run, on 18 December 2026):

```text
Checked 2 files (2 Python) in /home/you/support-bot
against 153 deprecations, as of 18 Dec 2026.

OVERDUE (2)
  ✖ Module-level API classes such as openai.ChatCompletion were removed in openai 1.0
    openai · removed 6 Nov 2023 (1138 days ago)
    Your version: openai 0.28.1 (requirements.txt): works with the version you pin, and breaks when you upgrade to 1.0.0 or later
    Replace with: Create a client and call its resources: client = OpenAI(); client.chat.completions.create(...).
    Source: https://github.com/openai/openai-python/discussions/742
      app/reply.py:5  openai.ChatCompletion.create
  ✖ Claude Sonnet 4.5 retires on the Claude API
    anthropic · shutdown 30 Nov 2026 (18 days ago)
    Replace with: claude-sonnet-5-5.
    Source: https://platform.claude.com/docs/en/about-claude/model-deprecations
      app/summary.py:8  claude-sonnet-4-5

WITHIN 30 DAYS (1)
  ▲ GPT-4o, GPT-4o mini, GPT-4.1 and GPT-4.1 mini shut down on the OpenAI API
    openai · shutdown 14 Jan 2027 (in 27 days)
    Replace with: gpt-6-luna.
    Source: https://developers.openai.com/api/docs/deprecations
      app/reply.py:6  gpt-4o

3 deprecations affect this code: 2 overdue, 1 within 30 days.
```

**One install, three languages, every OS.** Python, JavaScript/TypeScript and Java, in one
repository or many, on macOS, Linux and Windows. Want AI fixes or the MCP server too? Name
the extras: `pipx install "deprecify[ai,mcp]"`.

---

## Fix it

```bash
deprecify migrate .
```

```diff
--- a/app/reply.py
+++ b/app/reply.py
@@ -1,9 +1,11 @@
+import os
 import openai
+client = openai.OpenAI(api_key=openai.api_key or os.environ.get("OPENAI_API_KEY", ""))


 def draft_reply(ticket: str) -> str:
-    resp = openai.ChatCompletion.create(
-        model="gpt-4o",
+    resp = client.chat.completions.create(
+        model="gpt-6-luna",
         messages=[{"role": "user", "content": f"Draft a reply to: {ticket}"}],
     )
-    return resp["choices"][0]["message"]["content"]
+    return resp.choices[0].message.content

--- a/requirements.txt
+++ b/requirements.txt
@@ -1,2 +1,2 @@
-openai==0.28.1
+openai>=1,<2.34
 anthropic==0.40.0
```

It also moves `claude-sonnet-4-5` to `claude-sonnet-5-5`, and lists both model changes under
"To check by hand", because a new model can answer differently. Nothing is written until you add
`--apply`, and then all of it or none: if a file changed since it was read, or a write fails,
nothing is left half done.

Add `--verify` and your own tests run before and after the change, in a Docker container with
no network. Each change gets a label:

| Label | Meaning |
|---|---|
| ✔ **verified** | Nothing newly fails, and passing tests ran the changed code |
| ? **needs review** | Nothing newly fails, but no test ran some of the change |
| ✖ **breaks tests** | A test that passed before fails with it: not shown, not written |

Eight recipes, each tested on a small repository before and after: OpenAI 0.x to 1.x (Python),
OpenAI v3 to the current client (Node), retired model IDs in any language, LangChain 1.0
imports, Pinecone v3, Slack's file upload, Hugging Face's repo settings, and the AWS SDK for
Java 1.x to 2.x for S3. On a real project, [scrapeghost](https://github.com/jamesturk/scrapeghost)
at its last openai 0.x commit, `migrate` moved it to openai 1.x with no edits by hand, and all
37 of its own tests passed before and after.

---

## See it in the dashboard

`deprecify ui` opens a dashboard on your own machine, at `127.0.0.1` only. These screenshots
are a demo project built from Deprecify's test fixtures: an assistant on openai 0.x, a Node app
on the v3 client, a Java service on the AWS SDK 1.x, and a few more.

<p align="center">
  <img src="https://raw.githubusercontent.com/Deprecify-Labs/deprecify/main/docs/images/dashboard-overview.jpg" alt="Dashboard overview: 11 deprecations past their sunset, the next deadline (GPT-4o on 14 January 2027), counts by urgency, and a tower of the overdue ones" width="900">
  <br/><em>Overview: what is past its sunset, the next deadline, and every API by risk.</em>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/Deprecify-Labs/deprecify/main/docs/images/dashboard-api.jpg" alt="One API: the deprecation, the version pinned, the provider's notice, and the code around one place it is used" width="900">
  <br/><em>One API: what affects it, the version you pin, the provider's notice, and the code at each place.</em>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/Deprecify-Labs/deprecify/main/docs/images/dashboard-deadlines.jpg" alt="Deadlines: a timeline of each deprecation that affects the code, earliest first, with what replaces it" width="900">
  <br/><em>Deadlines: every dated deprecation that affects your code, earliest first.</em>
</p>

It sends nothing anywhere: no telemetry, no AI calls, no fonts or scripts from the web. A new
access token is printed each time it starts.

---

## What it does

| Capability | What you get |
|---|---|
| **Find** | Every SDK call, raw HTTP call and model ID, in code and in settings files (`.env`, YAML, TOML, properties), in Python, JavaScript/TypeScript and Java. 108 providers known |
| **Versions** | What your manifests ask for and your lockfile pins, from 16 formats (pip, Poetry, uv, npm, Yarn, pnpm, Maven, Gradle) |
| **Check** | 153 deprecations from 19 providers, including 330 retired or retiring AI model IDs, sorted by deadline, each with its source |
| **Breaks now or later?** | With a lockfile or exact pin, whether a removal breaks your version today or when you upgrade |
| **Fix** | 8 tested recipes, as a diff first; `--apply` writes all of it or none |
| **Verify** | Your tests before and after in Docker: pytest, Jest, Vitest, Mocha, `node --test`, Maven, Gradle |
| **Spec changes** | `deprecify diff OLD NEW --code .`: what changed between two OpenAPI specs, and which of your lines it reaches |
| **Reports** | Text, JSON, Markdown, SARIF for GitHub code scanning, and a self-contained HTML page |
| **Everywhere you work** | The terminal, a local dashboard, a GitHub Action, and an MCP server for AI coding assistants |

---

## When to reach for it

| Situation | What to run |
|---|---|
| A provider announces a shutdown date | `deprecify check . --provider openai` |
| Before you upgrade an SDK | `deprecify check .`: says what breaks at the new version |
| On every pull request | The [GitHub Action](#in-ci), or `deprecify check . --fail-on soon` |
| You want the fix, not just the list | `deprecify migrate . --verify`, then `--apply` |
| Your AI assistant is about to write `gpt-4o` | Its [MCP server](#with-ai-coding-assistants) answers "is this retired?" first |
| An API you call publishes a new spec | `deprecify diff old.yaml new.yaml --code .` |
| You run an API and are retiring part of it | [`agent-check` and migration kits](#for-api-providers) |

---

## How it works

<p align="center">
  <img src="https://raw.githubusercontent.com/Deprecify-Labs/deprecify/main/docs/images/how-it-works.png" alt="How Deprecify works: your code, the deprecation data and optional API specs go into four steps on your machine (scan, check, migrate, verify), and the results appear in the terminal and reports, the dashboard, the GitHub Action and the MCP server" width="900">
</p>

1. **Scan.** Each file is parsed into a syntax tree (Python's own `ast`, tree-sitter for
   JavaScript, TypeScript and Java) and every name is followed to the SDK it stands for: a client
   made in `__init__` and used in another method, an injected TypeScript constructor parameter,
   a Java builder chain. A name it can't resolve is skipped, never guessed.
2. **Check.** The calls, endpoints and model IDs found are matched against the deprecation data,
   which is plain TOML in [`src/deprecify/deprecations/data/`](https://github.com/Deprecify-Labs/deprecify/tree/main/src/deprecify/deprecations/data).
   Entries carry example code that must be found and safe code that must not be, and the test
   suite runs both through the real scanner. An entry without a source link doesn't load.
3. **Migrate.** Recipes rewrite code through [LibCST](https://github.com/Instagram/LibCST) for
   Python and edits to tree-sitter's tree for the rest, so formatting and comments stay as they were.
4. **Verify.** The repository is copied twice without `.git` or secrets files, one copy is
   migrated, and both run their tests in Docker with no network, a read-only system and a non-root
   user. Tests are compared one by one.

The rules it is built on:

| Rule | In practice |
|---|---|
| **Read, never run** | Your code is parsed, never imported or executed |
| **Skip rather than guess** | A false alarm costs more trust than a miss, so unresolved names are left out |
| **Deterministic first** | Known migrations are code transforms with fixture tests. AI is an opt-in fallback |
| **Verify before suggesting** | A change is only called verified when tests that pass ran it |
| **A person merges** | It opens pull requests. It never pushes to a default branch or merges |
| **Every deprecation cites a source** | No entry loads without a link to the provider's own notice |

More: the design, the data model and the code are in
[docs/ARCHITECTURE.md](https://github.com/Deprecify-Labs/deprecify/blob/main/docs/ARCHITECTURE.md).

---

## What it knows

153 deprecations from 19 providers, each checked by hand against the provider's own page. A daily
job reads those pages and proposes changes for a person to review, and `deprecify check` says
how old its data is.

| Provider | Entries | Covers |
|---|---|---|
| OpenAI | 40 | 146 retired or retiring model IDs; the Assistants API; Edits, Fine-tunes, Engines and other endpoints; the Python 1.0 and Node 4 SDK removals |
| Google | 36 | 58 Gemini model IDs; end of support for `google-generativeai` and `@google/generative-ai`; the Vertex AI SDK's generative modules |
| Groq · Mistral AI · Anthropic · Cohere | 60 | 126 model IDs; Cohere's Generate, Summarize and Classify endpoints |
| HubSpot · PayPal · AWS · Hugging Face · LangChain · Pinecone · LangChain4j · Slack · Stripe | 17 | OAuth v1, retired SDKs, the AWS SDK for JavaScript v2 and Java 1.x, LangChain 1.0, `pinecone.init()`, `files.upload`, the Sources API, and more |

Run `deprecify deprecations` for all of them. Your own, such as an internal API's sunset, go in a
TOML file passed with `--kb`. The full table, and the 108 providers `scan` recognises, are in
[the guide](https://github.com/Deprecify-Labs/deprecify/blob/main/docs/GUIDE.md#what-deprecify-check-knows).

---

## Accuracy: 99.1% precision on 57 open-source repositories

| Benchmark | Python | JavaScript / TypeScript | Java | All |
|---|---|---|---|---|
| Precision: sampled uses that are real SDK uses | 99 / 100 | 119 / 120 | 119 / 120 | **337 / 340 = 99.1%** |
| Import recall | 100% | 100% | 100% | 100% |
| Recall of uses (estimated, first 38 repositories) | 92.9% | 99.1% | 97.3% | |

Measured on 57 repositories pinned to exact commits (23,800 files), including LibreChat,
pydantic-ai, the OpenAI Agents SDK, Saleor, Home Assistant, and the official AWS, Google Cloud,
Azure, Stripe, OpenAI, Anthropic and LangChain4j samples. On 38 of them (13 December 2026), `check` found 347
deprecations affecting 24 projects; in a random sample of 40 places, 39 were real. Method, every
reviewed row and how to rerun it: **[benchmarks/RESULTS.md](https://github.com/Deprecify-Labs/deprecify/blob/main/benchmarks/RESULTS.md)**.

---

## In CI

```yaml
# .github/workflows/deprecify.yml
on: [pull_request]
permissions: {contents: read, pull-requests: write, security-events: write}
jobs:
  deprecify:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: Deprecify-Labs/deprecify@v1.0.0
        with: {fail-on: overdue}
```

- **`mode: check`** (the default) puts findings in code scanning, writes a job summary, and keeps
  one comment on the pull request up to date. `fail-on` (`overdue`, `soon`, `any`) fails the job.
- **`mode: migrate`**, on a schedule, opens one pull request per fix, with the test results before
  and after in its description. **It never merges anything.**
- **`audit: true`** looks for everything the dashboard finds: security problems, secret keys, licences
  and more. On a pull request, only what is new counts, so old problems stop nobody.
  [An example for every morning and every pull request](https://github.com/Deprecify-Labs/deprecify/blob/main/docs/GUIDE.md#everything-on-every-pull-request).

Any other CI: `deprecify check . --fail-on soon --format sarif --output deprecify.sarif`.

---

## With AI coding assistants

Assistants learned APIs from old code, so they still write `openai.ChatCompletion.create` and
retired model IDs. `deprecify mcp` is an MCP server they can ask first. It runs on your machine
over stdio, with no account and no key, and your code is sent nowhere.

```bash
pipx install "deprecify[mcp]"
deprecify assistants                   # prints the setup for Claude Code, Codex, Cursor and Antigravity
deprecify assistants cursor --write    # or adds it to this project, with a rule to ask first
```

| Tool | What it answers | Writes? |
|---|---|---|
| `is_retired` | Is this model ID, SDK call or endpoint deprecated? When, what replaces it, and the notice | No |
| `check_code` | What in this repository, or one file, is affected, and where | No |
| `audit_repository` | Everything that `deprecify audit` finds, with the health score | No |
| `check_package` | Before a package is added: does it exist, is it harmful, its security problems and its licence | No |
| `list_recipes` | Which migrations Deprecify can make | No |
| `plan_migration` | The diff a recipe would make, and what to check by hand | No |
| `apply_migration` | Make it; with `verify`, only changes that broke no test are written | Yes |

---

## For API providers

- **`deprecify agent-check`** asks an AI agent to integrate your API from your docs, runs what it
  writes against a mock of the API in Docker, and scores it: which attempts worked, which still
  called deprecated endpoints, and which invented ones.
- **Migration kits** (a prototype) package your deprecations with the renames that fix them, so
  your customers' `deprecify migrate --kit` opens the fix as a pull request.

Both are in [the guide](https://github.com/Deprecify-Labs/deprecify/blob/main/docs/GUIDE.md#can-ai-agents-still-integrate-your-api-deprecify-agent-check).

---

## Common commands

| Command | What it does |
|---|---|
| `deprecify scan .` | Which APIs the code uses, with versions, and where |
| `deprecify check .` | Which deprecations affect it, how soon, and what replaces them |
| `deprecify audit .` | Everything at once: shutdowns, security, your own code, licences, old and unused packages, and a health score |
| `deprecify migrate . --verify --apply` | Fix what the recipes cover, keep what your tests pass |
| `deprecify ui` | The dashboard: a health score, every problem, and what to fix first |
| `deprecify diff OLD NEW --code .` | What changed between two OpenAPI specs, and where it reaches your code |
| `deprecify deprecations` | Every deprecation it knows, most urgent first |
| `deprecify apis` | The 108 providers it recognises |

Every option, output format and exit code: [the command reference](https://github.com/Deprecify-Labs/deprecify/blob/main/docs/GUIDE.md#command-reference).

---

## Privacy

- `scan`, `check` and `migrate` make no network calls. The deprecation data ships inside the
  package.
- `audit` and the dashboard download a public list of known security problems once a day, and ask
  PyPI, npm and Maven Central about your packages by name, as your package manager does. Private
  packages are skipped, and one switch or `--offline` turns each off.
- The dashboard listens on `127.0.0.1` only, needs a fresh token each run, and loads nothing
  from the web. Code is shown only around the places found; in `.env` files, only the matching line.
- `--verify` copies your repository without `.git` or secrets files (`.env`, `.netrc`,
  `.pypirc`). Dependencies install with network access; your tests then run with none.
- AI fixes (`--allow-llm`) are off by default and use your own Anthropic key, priced before each
  request and capped per run and per month. They go from your machine to Anthropic, never
  through Deprecify.
- No telemetry, anywhere.

---

## Learn more

- **[The guide](https://github.com/Deprecify-Labs/deprecify/blob/main/docs/GUIDE.md)**: every
  command, the dashboard, verification, AI fixes, the Action, the MCP server, and the full lists.
- **[Known limitations](https://github.com/Deprecify-Labs/deprecify/blob/main/docs/LIMITATIONS.md)**:
  what it misses, so you know when to look for yourself.
- **[How it works](https://github.com/Deprecify-Labs/deprecify/blob/main/docs/ARCHITECTURE.md)**:
  the design and the code, for contributors.
- **[The website](https://deprecify.pages.dev)**: docs, and a tower of every shutdown it knows.
- **[Explore](https://deprecify.pages.dev/explore)**: Deprecify run on twelve open-source AI
  projects, such as AutoGPT, mem0 and LLM, with every place linked to its line on GitHub.

---

## Contributing

The most useful contribution is telling us **which API change broke your code**:
[request an API or a deprecation](https://github.com/Deprecify-Labs/deprecify/issues/new?template=api_request.yml)
with a link to the provider's notice. To work on the code, see
[CONTRIBUTING.md](https://github.com/Deprecify-Labs/deprecify/blob/main/CONTRIBUTING.md); everyone
here follows the [code of conduct](https://github.com/Deprecify-Labs/deprecify/blob/main/CODE_OF_CONDUCT.md).
Report security problems privately: [SECURITY.md](https://github.com/Deprecify-Labs/deprecify/blob/main/SECURITY.md).

## License

Apache 2.0. See [LICENSE](https://github.com/Deprecify-Labs/deprecify/blob/main/LICENSE) and
[NOTICE](https://github.com/Deprecify-Labs/deprecify/blob/main/NOTICE). Copyright 2026 Deprecify Labs.

<p align="center">
  Made by <a href="https://github.com/Deprecify-Labs">Deprecify Labs</a>.
</p>
