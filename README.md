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
  <b>Know what will break your app, and fix it first.</b>
  <br/>
  Deprecify checks your code for API shutdowns, unsafe packages, licence conflicts and risky lines.
  It runs on your own computer, and shows you every fix before anything changes.
</p>

<p align="center">
  <a href="#get-started-in-30-seconds"><b>Get started</b></a> &nbsp;&middot;&nbsp;
  <a href="https://deprecify.pages.dev/try">Try it in your browser</a> &nbsp;&middot;&nbsp;
  <a href="https://github.com/Deprecify-Labs/deprecify/blob/main/docs/GUIDE.md">Guide</a> &nbsp;&middot;&nbsp;
  <a href="https://github.com/Deprecify-Labs/deprecify/blob/main/docs/LIMITATIONS.md">Limitations</a> &nbsp;&middot;&nbsp;
  <a href="https://github.com/Deprecify-Labs/deprecify/blob/main/CHANGELOG.md">Changelog</a>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/Deprecify-Labs/deprecify/main/docs/images/readme-hero.jpg" alt="Know what will break your app, and fix it first. The Deprecify dashboard at sunset, with a health score of 50 out of 100" width="900">
</p>

---

## Why Deprecify

On 14 January 2027, OpenAI switches off GPT-4o, and every app that still asks for it gets an error.
Shutdowns like that have a date, but nobody tells you which of your lines they reach. The same is
true for the other things that go wrong quietly: a package with a new security problem, a licence
that asks for your source code, a key that somebody left in a file.

Deprecify finds them in your repository, puts the most urgent first, and helps you fix each one.

- **It runs on your computer.** Your code is read, never run and never uploaded. There is no account
  and no tracking.
- **Every problem says why.** Which lines, when it hurts, what fixes it, and a link to the page that
  says so.
- **You see every fix first.** It is made on a copy, tested with your own tests, and shown line by
  line. Then you decide.

---

## Get started in 30 seconds

You need Python 3.12 or newer, and pipx or uv:

```bash
pipx install deprecify        # or: uv tool install deprecify
```

Then, in your project's folder:

```bash
deprecify ui
```

That opens the dashboard in your browser. Nothing to set up. [Try it on an example
first](https://deprecify.pages.dev/try), without installing anything.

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

**Three languages, every system.** Python, JavaScript/TypeScript and Java, on macOS, Linux and
Windows. For AI fixes or your AI assistant, name the extras: `pipx install "deprecify[ai,mcp]"`.

---

## What it finds

| | What you see |
|---|---|
| **API shutdowns** | Calls, endpoints and AI models that have stopped, or have a date when they will. 153 announced changes from 19 providers, 330 model IDs |
| **Unsafe packages** | Known security problems in what you install, checked against a public list that is new every day. Harmful packages come first |
| **Risky code** | Secret keys in files, database queries built from what a user sends, certificate checks that are off, GitHub workflows that strangers can use |
| **Old packages** | How far behind you are, versions of Python, Node.js and Java without security updates, and which of your lines an upgrade breaks |
| **Licence conflicts** | What each licence lets you do and asks for, for the way your app is used, with your own rules |
| **Unused packages** | Installed, but your code never uses them, so you can take them out |

<p align="center">
  <img src="https://raw.githubusercontent.com/Deprecify-Labs/deprecify/main/docs/images/dashboard-problem.webp" alt="The Problems page: a list with the most urgent first, and beside it one problem, GPT-4o shutting down, with the lines that use it, the replacement and a Fix it button" width="900">
  <br/><em>One list, the most urgent first. Each problem shows the lines, the deadline and the fix.</em>
</p>

---

## Fix it

Click **Fix it**. Deprecify changes a copy of your last commit, updates the lockfile, runs your tests
before and after, and shows every changed file: removed lines in red, added lines in green.

<p align="center">
  <img src="https://raw.githubusercontent.com/Deprecify-Labs/deprecify/main/docs/images/dashboard-fix.webp" alt="The Fix it page for openai 0.x to 1.x: five changed files in red and green, and the project's 11 tests passing before and after" width="900">
  <br/><em>A real fix of the example project: five files, and its own 11 tests pass before and after.</em>
</p>

- **Your files stay as they are** until you click **Save to a new branch**. Your open branch and
  unsaved work aren't touched.
- **You open the pull request.** Copy the command, the title and the description. Deprecify never
  merges, and never needs your GitHub account.
- **It is honest about tests.** Without Docker, or when no test ran the changed lines, it says *not
  tested* or *needs review*, never *safe*.

The same fixes work in the terminal, for API shutdowns:

```bash
deprecify migrate . --verify            # show the change, checked by your tests
deprecify migrate . --verify --apply    # and write it
```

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

## Everything your app is built on

<p align="center">
  <img src="https://raw.githubusercontent.com/Deprecify-Labs/deprecify/main/docs/images/dashboard-packages.webp" alt="The Packages page: a ring chart with the app in the middle, the packages it chose and what they bring in, coloured by health" width="900">
  <br/><em>Your app in the middle, the packages you chose, and what they bring in.</em>
</p>

| Page | What it answers |
|---|---|
| **Overview** | How healthy is this project, and what is first? One score out of 100, with [how it is counted](https://github.com/Deprecify-Labs/deprecify/blob/main/docs/GUIDE.md#the-health-score) |
| **Problems** | What is wrong, where, and what fixes it? |
| **Code map** | Which files have the problems? Every file as a box, coloured by its worst one |
| **Packages** | What do we use, what does it bring in, and how old is it? As a chart, a graph or a list |
| **Licences** | What may we do with each package, and what do we owe? |
| **Fix plan** | In which order, and what is the score after each step? |
| **History** | What changed since the last scan, and why did the score move? |

**Share it:** one button makes the whole dashboard into one HTML file that opens anywhere, without
your code in it unless you choose that.

---

## In the terminal

`deprecify audit` finds everything the dashboard finds. This is the example project (a real run, on
25 December 2026, shortened):

```text
Read 16 files (14 Python, 2 TypeScript) in /home/you/support-bot

Health score: 50 of 100.

CRITICAL (5)
  …
  ✖ GPT-4o, GPT-4o mini, GPT-4.1 and GPT-4.1 mini shut down on the OpenAI API
    shutdown · OpenAI · 20 days left
    After 14 January 2027, these calls stop working.
    3 lines use it. That works until the day it goes.
    Use instead: gpt-6-luna.
    Source: https://developers.openai.com/api/docs/deprecations
      config.yaml:2  gpt-4o
      config.yaml:5  gpt-4o-mini
      support_bot/answers.py:22  gpt-4o
  ✖ Stripe key written in the code
    your code · support_bot/refunds.py · Change the key
    Anyone who can read this code can use the key. It stays in Git's history, also after somebody takes it out.
    Make a new key and switch this one off. Then keep the new one outside the code, such as in an environment variable.
      support_bot/refunds.py:5  sk_live_…
  …
```

| Command | What it does |
|---|---|
| `deprecify ui` | The dashboard |
| `deprecify audit .` | Everything at once, as text, JSON, HTML, Markdown or SARIF. `--fail-on high` stops a build |
| `deprecify check .` | Only API shutdowns, offline: which reach your code, how soon, and what replaces them |
| `deprecify scan .` | Which APIs the code uses, with versions, and where |
| `deprecify migrate . --verify --apply` | Fix what the recipes cover, and keep what your tests pass |
| `deprecify notices .` | The file of licences and copyrights to ship with your app |
| `deprecify diff OLD NEW --code .` | What changed between two OpenAPI specs, and where it reaches your code |

Every option, output format and exit code: [the command reference](https://github.com/Deprecify-Labs/deprecify/blob/main/docs/GUIDE.md#command-reference).

---

## On every pull request

```yaml
# .github/workflows/deprecify.yml
on:
  pull_request:
  schedule: [{cron: "17 6 * * *"}] # every morning too: security problems become known every day
permissions: {contents: read, pull-requests: write, security-events: write}
jobs:
  deprecify:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: Deprecify-Labs/deprecify@v2.0.0
        with: {audit: true, fail-on: high}
```

One comment says what is new, what is fixed and how the score moves. `fail-on` counts only what the
pull request adds, so old problems stop nobody's work. Without `audit: true`, the Action checks API
shutdowns alone, as in version 1, and `mode: migrate` opens one pull request for each fix.
**It never merges anything.** More: [the guide](https://github.com/Deprecify-Labs/deprecify/blob/main/docs/GUIDE.md#pull-requests-from-ci-github-action).

Any other CI: `deprecify audit . --fail-on high`, or `deprecify check . --fail-on soon`.

---

## With AI coding assistants

Assistants learned APIs from old code, so they still write `openai.ChatCompletion.create` and
retired model IDs. Deprecify is a tool they can ask first. It runs on your computer, with no account
and no key.

```bash
pipx install --force "deprecify[mcp]"
deprecify assistants                   # the setup for Claude Code, Codex, Cursor and Antigravity
deprecify assistants cursor --write    # or add it to this project, with a rule to ask first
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

## How it works

<p align="center">
  <img src="https://raw.githubusercontent.com/Deprecify-Labs/deprecify/main/docs/images/how-it-works.png" alt="How Deprecify works: your code, your packages and public data are read on your computer, in five steps (read, check, fix, test, save), and the results appear in the dashboard, the terminal, the GitHub Action and AI assistants" width="900">
</p>

1. **Read.** Each file becomes a syntax tree (Python's own `ast`, tree-sitter for JavaScript,
   TypeScript and Java), and every name is followed to the SDK it stands for. A name it can't
   resolve is skipped, never guessed. Versions come from 16 manifest and lockfile formats.
2. **Check.** What was found is compared with public data on your computer: the
   [deprecation data](https://github.com/Deprecify-Labs/deprecify/tree/main/src/deprecify/deprecations/data)
   that ships with Deprecify, a security list made every night from [OSV.dev](https://osv.dev), and
   what the package registries say about versions and licences.
3. **Fix.** Recipes rewrite code through [LibCST](https://github.com/Instagram/LibCST) and
   tree-sitter, so formatting and comments stay. For a package, the manifest and lockfile are
   updated by your own package manager.
4. **Test.** Two copies without secrets files run your tests in Docker, one before and one after the
   change, with no network, a read-only system and no admin rights.
5. **Save.** One commit on a new branch, only when you ask.

| Rule | In practice |
|---|---|
| **Read, never run** | Your code and your packages are read as text. Only your tests run, in a container |
| **Skip rather than guess** | A false alarm costs more trust than a miss, so unresolved names are left out |
| **95 of 100, or it doesn't ship** | Every new check was read by hand on public code before it was added |
| **"Unknown" is an answer** | It says when it can't tell, and never calls your code safe |
| **A person merges** | It never pushes to a default branch and never merges |
| **Every deprecation cites a source** | No entry loads without a link to the provider's own notice |

More: [docs/ARCHITECTURE.md](https://github.com/Deprecify-Labs/deprecify/blob/main/docs/ARCHITECTURE.md).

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

## Accuracy

| What was checked by hand, on public code | Right |
|---|---|
| Uses of an API found by the scanner, on 57 repositories (23,800 files) | **337 of 340 (99.1%)** |
| Database queries built from what a user sends | 210 of 212 |
| Certificate checks that are off | 231 of 241 |
| Unused packages, on 30 repositories | 76 of 76 |
| Known security problems, against OSV.dev's own answers | 5,459 of 5,460 packages |

The wrong ones led to fixes, so today's numbers are a little better. Method, every reviewed row and
how to run it again: **[benchmarks/RESULTS.md](https://github.com/Deprecify-Labs/deprecify/blob/main/benchmarks/RESULTS.md)**.

---

## Privacy

| | What uses the internet, and what is sent |
|---|---|
| `scan`, `check`, `migrate` | Nothing. They work offline |
| `audit` and the dashboard | One download a day of the security list, the same for everybody. And PyPI, npm and Maven Central are asked about your packages by name, as your package manager does. Private packages are skipped. `--offline` or Settings turns each off |
| Your tests, for a fix | Packages are installed with internet, then the tests run with none. Your secrets files stay out |
| AI fixes, off by default | The function being fixed goes to Anthropic with your own key. Each fix is priced before it is sent, and stops at a limit you set |

The dashboard answers only on `127.0.0.1`, with a new key each time it starts, and loads nothing from
the web. A secret key found in your code is never shown in full, saved in a report, or sent. No
telemetry, anywhere. The details: [SECURITY.md](https://github.com/Deprecify-Labs/deprecify/blob/main/SECURITY.md).

---

## For API providers

- **`deprecify agent-check`** asks an AI agent to integrate your API from your docs, runs what it
  writes against a mock of the API in Docker, and scores it: which attempts worked, which still
  called deprecated endpoints, and which invented ones.
- **Migration kits** (a prototype) package your deprecations with the renames that fix them, so
  your customers' `deprecify migrate --kit` opens the fix as a pull request.

Both are in [the guide](https://github.com/Deprecify-Labs/deprecify/blob/main/docs/GUIDE.md#can-ai-agents-still-integrate-your-api-deprecify-agent-check).

---

## Learn more

- **[The guide](https://github.com/Deprecify-Labs/deprecify/blob/main/docs/GUIDE.md)**: every command, the dashboard, licences, the Action,
  assistants, and the full lists.
- **[Known limitations](https://github.com/Deprecify-Labs/deprecify/blob/main/docs/LIMITATIONS.md)**: what it misses, so you know when to look for
  yourself.
- **[The website](https://deprecify.pages.dev)**: the example dashboard, and what stops next.
- **[Explore](https://deprecify.pages.dev/explore)**: the dashboard on twelve open-source AI projects,
  such as AutoGPT, mem0 and LLM, with every place linked to its line on GitHub.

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
