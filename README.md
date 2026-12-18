<div align="center">

<img src="https://raw.githubusercontent.com/Deprecify-Labs/deprecify/main/docs/brand/png/deprecify-logo.png" alt="Deprecify" height="64">

### Deprecate your API without breaking your customers.

Deprecify finds every place your code depends on an external API, works out
which of those calls a breaking change or deprecation will hit, rewrites them
with tested recipes, **verifies the fix against your tests**, and opens a pull
request that a human merges.

The question it answers is not *"what changed in this API?"*
It is *"which lines of **my** code will break, when, and what's the tested fix?"*

<br />

[![CI](https://img.shields.io/github/actions/workflow/status/Deprecify-Labs/deprecify/ci.yml?branch=main&label=CI&logo=githubactions&style=flat-square)](https://github.com/Deprecify-Labs/deprecify/actions/workflows/ci.yml)
[![Coverage](https://codecov.io/gh/Deprecify-Labs/deprecify/graph/badge.svg)](https://codecov.io/gh/Deprecify-Labs/deprecify)
[![License](https://img.shields.io/badge/license-Apache%202.0-blue?style=flat-square)](https://github.com/Deprecify-Labs/deprecify/blob/main/LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%20%7C%203.13%20%7C%203.14-3776AB?style=flat-square&logo=python&logoColor=white)](https://github.com/Deprecify-Labs/deprecify/blob/main/pyproject.toml)
[![Status](https://img.shields.io/badge/status-beta-yellow?style=flat-square)](https://github.com/Deprecify-Labs/deprecify/blob/main/ROADMAP.md)
[![GitHub stars](https://img.shields.io/github/stars/Deprecify-Labs/deprecify?style=flat-square)](https://github.com/Deprecify-Labs/deprecify/stargazers)
[![GitHub issues](https://img.shields.io/github/issues/Deprecify-Labs/deprecify?style=flat-square)](https://github.com/Deprecify-Labs/deprecify/issues)
[![Last commit](https://img.shields.io/github/last-commit/Deprecify-Labs/deprecify?style=flat-square)](https://github.com/Deprecify-Labs/deprecify/commits/main)

<br />

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Typer](https://img.shields.io/badge/Typer-000000?style=for-the-badge&logo=typer&logoColor=white)
![uv](https://img.shields.io/badge/uv-DE5FE9?style=for-the-badge&logo=uv&logoColor=white)
![Ruff](https://img.shields.io/badge/Ruff-D7FF64?style=for-the-badge&logo=ruff&logoColor=black)
![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
![tree-sitter](https://img.shields.io/badge/tree--sitter-1F2937?style=for-the-badge)
![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)

<br />

**v0.9.0 beta** · Python, JavaScript/TypeScript and Java · 108 API providers · 153 tracked deprecations, every one sourced · 16 manifest and lockfile formats · raw HTTP detection · OpenAPI diff linked to your code · tested migration recipes, verified by your own tests · local dashboard · GitHub Action · MCP server for AI assistants · agent checks and migration kits for API providers · 99% precision on 57 open-source repos · 576 tests · Python 3.12+

</div>

---

## 📌 Overview

APIs change all the time. Endpoints get removed, fields get renamed, SDKs ship
major versions and AI models get retired. Every change breaks code somewhere,
and the cost lands on both sides:

- **Developers** find out when production fails, then spend days reading
  changelogs and rewriting calls by hand.
- **API companies** spend months emailing customers, extending sunset dates and
  running old versions, because they can't see who will break or help them fix it.

Deprecify connects the two. It reads your repository's syntax tree to find
every SDK call, matches those calls against known deprecations and spec
changes, and turns each hit into a migration that has been checked before
anyone sees it.

> **What exists today, and what doesn't.**
>
> **Built and tested** (merged on `main`, not yet released to PyPI):
>
> - **Find:** `deprecify scan` finds which of 108 API providers a **Python,
>   JavaScript/TypeScript or Java** repository uses: every SDK call, every raw HTTP
>   call to a known API, the version declared in your manifests and the version
>   pinned in your lockfile. It is [benchmarked on 57 open-source
>   repositories](https://github.com/Deprecify-Labs/deprecify/blob/main/benchmarks/RESULTS.md): 99.1% precision (337 of 340 sampled uses), and
>   an estimated 93–99% recall depending on the language.
> - **Check:** `deprecify check` matches that against a knowledge base of **153
>   deprecations from 19 providers**: removed SDK APIs, shut-down endpoints, 330
>   retired AI model IDs and SDKs past end of support. Every entry links to the
>   provider's own announcement, and each finding says how soon it breaks and what
>   replaces it. `deprecify diff` does the same from two versions of an OpenAPI spec,
>   down to the lines each change reaches.
> - **Fix:** `deprecify migrate` with 8 tested recipes, `--verify` with your own tests
>   in a Docker sandbox, and opt-in AI fixes with your own key, kept only when the
>   tests pass.
> - **Deliver:** text, JSON, Markdown, SARIF and HTML reports, a local dashboard
>   (`deprecify ui`), a GitHub Action that opens pull requests (never merged by it), and
>   an MCP server for AI coding assistants.
> - **For API providers:** `deprecify agent-check` and migration kits (a prototype).
>
> **Not done yet:** the Marketplace listing of the Action; a real run of
> the AI features against Anthropic's API (tested with recorded runs and a fake model
> so far); migration pull requests opened on real projects (17 prepared). See
> [ROADMAP.md](https://github.com/Deprecify-Labs/deprecify/blob/main/ROADMAP.md).

### Status at a glance

| | Capability | Command | Status |
|---|---|---|---|
| 🧩 | Find SDK calls, raw HTTP calls, declared and locked versions | `deprecify scan` | ✅ **Built** (v0.1, improved in v0.2) |
| 🌐 | Python, JavaScript/TypeScript and Java code, PyPI, npm and Maven/Gradle manifests | `deprecify scan` | ✅ **Built** (v0.2) |
| 📚 | Match calls, endpoints and model IDs against 153 sourced deprecations | `deprecify check` | ✅ **Built** (v0.3 in development) |
| 📄 | Text, JSON, Markdown, SARIF and self-contained HTML reports; `--fail-on` exit codes for CI | `deprecify check -f html -o report.html` | ✅ **Built** (v0.3 in development) |
| 🔢 | Say whether a removal breaks your pinned version now or on upgrade | `deprecify check` | ✅ **Built** (v0.3 in development) |
| ⚙️ | Find retired model IDs in `.env`, YAML, TOML, INI and properties files | `deprecify check` | ✅ **Built** (v0.3 in development) |
| 👀 | Watch providers' deprecation pages daily and open a pull request with what's new, with entries drafted | scheduled workflow | ✅ **Built** (v0.3 in development) |
| 🗂️ | List the 108 supported providers, their SDKs, hosts and changelogs | `deprecify apis` | ✅ **Built** (v0.3 in development) |
| 🔍 | Classify every change between two OpenAPI specs as breaking, deprecation or safe, with removal dates | `deprecify diff` | ✅ **Built** (v0.4 in development) |
| 🎯 | Point each breaking spec change at the lines it reaches: calls that send a removed field, or don't send a newly required one | `deprecify diff OLD NEW --code .` | ✅ **Built** (v0.4.1 in development) |
| 🖥️ | A dashboard on your own machine: APIs by risk, a deadline timeline, the code at every place | `deprecify ui` | ✅ **Built** (v0.4.1 in development) |
| 🛠️ | Rewrite affected Python code with tested recipes: OpenAI 0.x to 1.x, retired model IDs, LangChain 1.0 imports, Pinecone v3, Slack and huggingface_hub | `deprecify migrate` | ✅ **Built** (v0.5 in development) |
| ✅ | Run your tests before and after, in a container with no network, and label each change verified, needs review or breaks tests (pytest, Jest, Vitest, Mocha, `node --test`, Maven, Gradle); a mock of the API from its OpenAPI spec | `deprecify migrate --verify` | ✅ **Built** (v0.5.1; JavaScript and Java in v0.7) |
| 🤖 | Ask Claude to fix what no recipe covers: opt-in, your own key, priced before it's sent, kept only when your tests pass and ran it | `deprecify migrate --verify --allow-llm` | ✅ **Built** (v0.5.1 in development) |
| 📬 | Open a pull request per migration, never auto-merged | GitHub Action (`mode: migrate`) | ✅ **Built** (v0.6 in development) |
| 🔌 | Use Deprecify from Claude Code, Codex, Cursor and Antigravity: is this model or SDK call retired, and what replaces it? | `deprecify mcp`, `deprecify assistants` | ✅ **Built** (v0.6 in development) |
| 🟦 | Migrations for JavaScript/TypeScript and Java: OpenAI Node v3 to the current client, retired model IDs, and AWS SDK for Java 1.x to 2.x for S3 | `deprecify migrate` | ✅ **Built** (v0.7 in development) |
| 🤖 | Score whether AI agents can still integrate an API from its docs: run what they write against a mock of the API, and list the deprecated calls they still make | `deprecify agent-check SPEC` | ✅ **Built** (v0.8 in development; tested with recorded runs, no paid Claude run yet) |
| 📦 | Migration kits for API providers: draft one from two versions of your spec, and give customers a workflow that opens the fix as a pull request | `deprecify kit`, `--kit` | 🧪 **Prototype** (v0.8 in development) |

---

## 🧭 Where it fits

| Tool category | What it does | What it can't do alone |
|---|---|---|
| Dependabot, Renovate | Bumps dependency versions in a pull request | Rewrite the code that the new version breaks |
| OpenAPI diff tools | Lists what changed between two specs | Say which lines of *your* code are affected |
| Codemod frameworks | Apply a transform someone has written | Know what's deprecated, or verify the result |
| AI coding assistants | Rewrite code when asked | Know what's deprecated before it breaks, or prove the fix works |
| **Deprecify** | **Knows the change, finds your call sites, fixes them, verifies, opens the PR** | |

---

## 🏗️ High-level design (HLD)

```mermaid
flowchart LR
    subgraph IN["📥 Inputs"]
        REPO["Your repository<br/><small>source + manifests</small>"]
        SPEC["OpenAPI specs<br/><small>old and new</small>"]
        FEEDS["Changelogs and<br/>deprecation notices"]
    end

    subgraph CORE["🔄 Deprecify core"]
        SCAN["Scanner<br/><small>call sites + declared versions</small>"]
        KB[("Deprecation<br/>knowledge base")]
        DIFF["Spec diff<br/><small>breaking-change classifier</small>"]
        MATCH["Impact matcher<br/><small>change to call site</small>"]
        MIG["Migration engine<br/><small>tested LibCST recipes</small>"]
        VER["Verifier<br/><small>tests + mock API, sandboxed</small>"]
    end

    subgraph OUT["📤 Surfaces"]
        CLI["CLI<br/><small>text, JSON, Markdown, SARIF</small>"]
        UI["Dashboard<br/><small>deprecify ui, on 127.0.0.1</small>"]
        PR["Pull request<br/><small>never auto-merged</small>"]
        GHA["GitHub Action<br/><small>SARIF + PR comments</small>"]
        MCP["MCP server<br/><small>AI coding assistants</small>"]
        PROV["Provider reports<br/><small>agent integration checks</small>"]
    end

    REPO --> SCAN --> CLI
    FEEDS --> KB
    SPEC --> DIFF
    SCAN --> MATCH
    KB --> MATCH
    MATCH --> CLI
    MATCH --> UI
    DIFF --> MATCH
    MATCH --> MIG --> VER --> PR
    MIG --> CLI
    MATCH --> GHA
    SCAN --> MCP
    SPEC --> PROV

    classDef built fill:#d1fae5,stroke:#047857,stroke-width:2px,color:#064e3b
    class REPO,SCAN,CLI,UI,KB,MATCH,SPEC,DIFF,MIG,FEEDS,VER,PR,GHA,MCP,PROV built
```

**Every part of this diagram is built and tested.** The scanner is the
foundation: every later stage consumes its `ScanReport`. The knowledge base is
curated by hand from each provider's own pages; a daily changelog watcher reads 45
providers' deprecation pages and proposes updates as a pull request for a person to review.

### The migration lifecycle

A breaking change becomes a merged fix in five steps:

1. **Detect** the change, from the knowledge base or a spec diff.
2. **Locate** every affected call site, endpoint and model ID in your code.
3. **Fix** it with a tested recipe, or an opt-in LLM patch using your own key.
4. **Verify** the fix against your tests and a mock of the new API.
5. **Open a pull request** that a person reviews and merges. Without a verified fix,
   Deprecify reports the file, line, deadline and source instead.

### Design principles

| Principle | What it means in practice |
|---|---|
| **Read, never run** | The scanner parses source into a syntax tree. It never imports or executes your code. |
| **Skip rather than guess** | A name the scanner can't resolve is left out, not inferred. False positives cost trust faster than misses. |
| **Deterministic first, LLM last** | Known migrations are code transforms with fixture tests. An LLM is an opt-in fallback for what no recipe covers. |
| **Verify before suggesting** | No change is presented as a fix unless the repo's tests pass against it. |
| **A human always merges** | Deprecify opens pull requests. It never pushes to a default branch and never auto-merges. |
| **Every deprecation cites a source** | Knowledge-base entries require a link to the provider's changelog or notice. |
| **Your code stays local** | `scan` and `check` make no network calls: the knowledge base ships inside the package. The LLM fallback is off by default and uses your own key. |

---

## 🔬 Low-level design (LLD)

This section documents the code that exists today: about 14,700 lines in 238
Python modules, plus about 2,300 lines of knowledge-base data. Every Python module is at most 100 lines,
which a test enforces, so each file does one job.

### Repo flow

How the code in this repository fits together: a command reads the repository
through the scanner, matches it against the knowledge base and renders a report.

```mermaid
flowchart TB
    CLI["<b>cli/</b><br/>Typer app, one file per command<br/><small>scan, check, apis, deprecations</small>"]
    OUT["<b>output/</b><br/><small>text, Markdown, JSON, SARIF</small>"]
    CHK["<b>deprecations/</b><br/><small>check(), loader, validation,<br/>pattern and model-ID matching, deadlines</small>"]
    DATA[("<b>deprecations/data/*.toml</b><br/><small>153 entries, each with a source</small>")]
    SCAN["<b>scanner/</b><br/><small>core.scan, files.walk, dependencies</small>"]
    PY["<b>scanner/python/</b><br/><small>stdlib ast, 7-layer visitor</small>"]
    JS["<b>scanner/javascript/</b><br/><small>tree-sitter, 12-layer visitor</small>"]
    JV["<b>scanner/java/</b><br/><small>tree-sitter, 10-layer visitor</small>"]
    MF["<b>scanner/manifests/</b><br/><small>16 manifest and lockfile readers</small>"]
    KA["<b>known_apis/</b><br/><small>108 providers in 9 category files,<br/>matching by package, import and URL</small>"]
    MD["<b>models.py</b><br/><small>ScanReport, ApiUsage,<br/>Dependency, CallSite</small>"]

    CLI --> CHK
    CLI --> SCAN
    CLI --> OUT
    CHK --> SCAN
    CHK --> DATA
    SCAN --> PY
    SCAN --> JS
    SCAN --> JV
    SCAN --> MF
    PY --> KA
    JS --> KA
    JV --> KA
    MF --> MD
    CHK --> KA

    classDef entry fill:#dbeafe,stroke:#1d4ed8,stroke-width:2px,color:#172554
    classDef core fill:#d1fae5,stroke:#047857,stroke-width:2px,color:#064e3b
    classDef data fill:#fde68a,stroke:#b45309,stroke-width:2px,color:#451a03
    class CLI,OUT entry
    class CHK,SCAN,PY,JS,JV,MF core
    class KA,MD,DATA data
```

Each language scanner is one visitor class built in layers, one per file:
`base` (scopes, lookup, recording), then resolution, bindings, imports,
statements, definitions, calls and references. **Each layer only calls the
layers below it**, so a file can be read on its own. The only exception is the
`visit` dispatcher, which finds `_visit_<node type>` handlers by name.

`models.py` holds the shared types on purpose: the CLI, the GitHub Action, the
dashboard, the MCP server and any future hosted service all speak `ScanReport`.

### Data model

`ScanReport` holds one `ApiUsage` per provider and ecosystem. Each `ApiUsage` has
the `Dependency` a manifest declares, the one a lockfile pins, and its `CallSite`s
(file, line, symbol, kind). `KnownApi` is the registry entry that matched it.

`CallSite.kind` is `import`, `call`, `reference` (an SDK attribute, constant or
exception, such as `openai.api_key = ...` or `ChatModel.GPT_4O`) or `http` (a raw
HTTP call to a known API URL).

`ecosystem` is `pypi` (Python), `npm` (JavaScript/TypeScript) or `maven` (Java,
through Maven or Gradle). A repository that uses OpenAI from both Python and
TypeScript gets two `ApiUsage` entries, because each SDK has its own versions,
deprecations and migrations. Base URLs live once per provider in `BASE_URLS`,
so raw HTTP calls are found in every language.

### `deprecify scan`, step by step

1. Walk the repository, skipping `SKIP_DIRS` (`.git`, `node_modules`, `.venv`, build
   folders) and any `--exclude` globs.
2. Parse every `.py`, `.js`/`.ts` and `.java` file (Python's `ast`, tree-sitter for the
   rest) and visit it, matching imports, Java names and URLs against the registry.
   Unreadable files and Python syntax errors go to `report.errors`; tree-sitter recovers
   from errors, so broken JavaScript or Java still gives results.
3. Read manifests and lockfiles and attach declared and locked versions. Lockfile pins
   attach only to APIs the code uses or a manifest declares.
4. Print text (five places per API unless `--all`), JSON, Markdown or HTML.

### How a call site is resolved

All three scanners follow the same rules: track what each name stands for,
record a call only when its head resolves to an SDK, and skip anything that
can't be resolved rather than guess. The code is parsed, never imported or run.

#### Python

`_Visitor` walks the syntax tree with a stack of scopes (module, class,
function), keeping a map from local names to the fully qualified SDK symbol
they stand for. Function bodies are read after the code around them, the way
Python looks names up when a function runs, so a client defined below a
function is still found. A name rebound to something unknown stops counting
as an SDK object; anything that can't be resolved is skipped, never guessed.

| Pattern | Example | Resolved symbol |
|---|---|---|
| Plain import | `import stripe` then `stripe.Charge.create()` | `stripe.Charge.create` |
| Aliased import | `import openai as oa` then `oa.Completion.create()` | `openai.Completion.create` |
| From-import | `from stripe import Customer` then `Customer.retrieve()` | `stripe.Customer.retrieve` |
| Client variable | `client = OpenAI()` then `client.chat.completions.create()` | `openai.OpenAI().chat.completions.create` |
| Chained constructor | `OpenAI().models.list()` | `openai.OpenAI().models.list` |
| Client on `self` | `self.client = OpenAI()` in `__init__`, used in any method | `openai.OpenAI().chat.completions.create` |
| Dataclass field | `client: stripe.StripeClient` then `self.client.charges.create()` | `stripe.StripeClient().charges.create` |
| Annotated variable | `client: OpenAI = OpenAI()` | `openai.OpenAI()` |
| Annotated parameter | `def handler(c: Optional[OpenAI])` then `c.models.list()` | `openai.OpenAI().models.list` |
| Context manager | `async with anthropic.AsyncAnthropic() as c:` | `anthropic.AsyncAnthropic().messages.create` |
| Walrus and tuples | `if (sc := stripe.StripeClient(k)):` / `a, b = OpenAI(), Stripe()` | `stripe.StripeClient().customers.create` |
| Submodule SDK | `import google.genai` then `google.genai.Client()` | `google.genai.Client` |
| Submodule from-import | `from google import genai`, `from google.cloud import storage` | `google.genai.Client`, `google.cloud.storage.Client` |
| Namespace precision | `import google.genai` then `google.auth.default()` | ignored (not the Gen AI SDK) |
| SDK attribute | `openai.api_key = "..."` | `openai.api_key` (reference) |
| SDK exception | `except openai.error.RateLimitError:` | `openai.error.RateLimitError` (reference) |
| Static reference | `isinstance(x, stripe.Charge)`, `kinds = (openai.types.A, openai.types.B)` | `stripe.Charge` (reference) |
| Type annotation | `def f(part: genai.types.Part) -> openai.types.Completion` | both recorded as references |
| Raw HTTP call | `requests.post(f"{STRIPE}/refunds")` with `STRIPE = "https://api.stripe.com/v1"` | `POST https://api.stripe.com/v1/refunds` (http) |
| Rebound name | `client = OpenAI()` then `client = make_other()` | later calls ignored |
| `None` placeholder | `client = OpenAI()` then `client = None` | still followed (placeholders are common) |
| Relative import | `from .stripe import helper` | ignored (your own module) |
| Python built-ins | `error.__cause__ = e` on an SDK exception | ignored (the language, not the SDK) |

#### JavaScript and TypeScript

Parsed with tree-sitter's JavaScript, TypeScript and TSX grammars. A default
import, a namespace import and `require()` all stand for the package itself,
so `new OpenAI()` is `new openai` and calls on the client are
`openai().chat.completions.create`. A call chain is recorded once, as a whole;
`.then()`, `.catch()` and `.finally()` don't count as part of it.

| Pattern | Example | Resolved symbol |
|---|---|---|
| Default import | `import OpenAI from "openai"`, `client = new OpenAI()`, `client.chat.completions.create()` | `openai().chat.completions.create` |
| Named import | `import { S3Client } from "@aws-sdk/client-s3"` then `new S3Client({}).send(cmd)` | `@aws-sdk/client-s3.S3Client().send` |
| Namespace import | `import * as AWS from "aws-sdk"` then `new AWS.S3().getObject()` | `aws-sdk.S3().getObject` |
| CommonJS | `const { OpenAI } = require("openai")`, `require("x").default` | `openai.OpenAI`, the package |
| Dynamic import | `const { default: Groq } = await import("groq-sdk")` | `groq-sdk` |
| TypeScript import | `import Stripe = require("stripe")`, `import type { X } from "openai"` | recorded as imports |
| Re-export | `export { toFile } from "openai"` | recorded as an import |
| Class field | `client = new OpenAI()` then `this.client.files.list()` | `openai().files.list` |
| `this.x =` in any method | assigned in `constructor`, used in a method defined earlier | followed |
| Constructor local and getter | `const c = new OpenAI(); this._client = c;` and `get client() { return this._client }` | followed |
| Parameter property | `constructor(private readonly stripe: Stripe)` | `stripe().charges.create` |
| Type annotation | `function f(c: OpenAI \| null)` then `c?.models.list()` | `openai().models.list` |
| Arrow functions | `handler = async () => this.client.x()` keeps the class's `this` | followed |
| Static reference | `e instanceof Stripe.errors.StripeCardError`, `class X extends OpenAI` | reference |
| Qualified TypeScript type | `let event: Stripe.Event`, `type T = Anthropic.Beta.BetaMessage` | reference |
| Built-in properties | `err.name = "..."`, `S3Client.prototype` | `name` ignored; `prototype` counts as the class |
| Compiled TypeScript | `(0, openai_1.toFile)(buf)` | `openai.toFile` |
| Raw HTTP | ``fetch(`${BASE}/refunds`, { method: "POST" })``, `axios.create({ baseURL })`, `new URL(path, base)` | `POST https://api.stripe.com/v1/refunds` (http) |
| Shadowing | a parameter or variable reusing the name, or `client = makeOther()` | later calls ignored |

#### Java

Parsed with tree-sitter's Java grammar. Java declares types, so a variable's
declared type says what it is, and imports map simple class names to full ones.
Symbols use the full class name, with `()` marking an instance or a call result.

| Pattern | Example | Resolved symbol |
|---|---|---|
| Static call | `import com.stripe.model.Charge;` then `Charge.create(params)` | `com.stripe.model.Charge.create` |
| Builder chain | `ChatCompletionCreateParams.builder().model(m).build()` | `...ChatCompletionCreateParams.builder().model().build` (once) |
| Typed field or parameter | `private final OpenAIClient client;` then `client.chat().completions().create(p)` | `com.openai.client.OpenAIClient().chat().completions().create` |
| `var` | `var c = OpenAIOkHttpClient.fromEnv();` | `...OpenAIOkHttpClient.fromEnv()` |
| Declared types win | `String s = client.models().list().toString();` then `s.length()` | `s` is a String, not an SDK object |
| Other bindings | records, for-each, try-with-resources, `instanceof X x` patterns, anonymous classes | followed |
| Lambda on an SDK result | `client.getProperties().subscribe(r -> r.getBlobType())` | `...BlobAsyncClient().getProperties()[].getBlobType` (`[]`: the value it delivers) |
| Typed container | `List<EmbeddingMatch<TextSegment>> m;` then `m.forEach(x -> x.score())`, `m.get(0).score()` | `dev.langchain4j.store.embedding.EmbeddingMatch().score` |
| SDK callback | `s3.putObject(b -> b.bucket(name).key(key), body)` | `...S3Client().putObject(λ).bucket().key` |
| Plain Java on SDK values | `client.listBlobNames().forEach(n -> n.length())`, `future.join()`, `piece.array()` | not SDK uses; after `.map(...)` elements aren't followed |
| Wildcard import | `import com.stripe.model.*;` then `Charge.create(p)` | resolved only when unambiguous (one SDK wildcard; not a JDK, imported or repository class) |
| Same-package class | a sample in `package com.azure.storage.blob;` using `BlobClient` with no import | `com.azure.storage.blob.BlobClient` |
| Repository's own classes | `dev.langchain4j.example.Util`, declared in the scanned repository | ignored, even inside an SDK's namespace |
| `Object` / `Throwable` methods | `e.printStackTrace()`, `x.call().toString()` | not SDK uses (`x.call()` is recorded) |
| Fully qualified | `com.stripe.Stripe.apiKey = "..."` | `com.stripe.Stripe.apiKey` (reference) |
| Static import | `import static com.stripe.Stripe.apiKey;` | recorded and resolved |
| Constants and exceptions | `ChatModel.GPT_4O`, `catch (CardException e)`, `Charge::retrieve` | reference |
| Raw HTTP | `URI.create(BASE + "/charges")`, `rest.postForObject(url, ...)`, `webClient.post().uri(url)`, `new HttpGet(url)` | `POST https://api.openai.com/v1/...` (http) |
| Shadowing | a local or parameter with the same name as a field | the local wins |

### Manifest parsing

| File | What's read | Notes |
|---|---|---|
| `requirements*.txt`, `requirements/*.txt` | One PEP 508 requirement per line | Comments, `-r` / `-e` options and URL requirements are skipped. Extras and environment markers are stripped. |
| `pyproject.toml` | `[project]` dependencies and optional dependencies, `[dependency-groups]` | Parsed with the standard library's `tomllib`. |
| `pyproject.toml` | Poetry `dependencies`, `dev-dependencies` and groups | String and table forms; `python` is ignored. |
| `setup.cfg` | `install_requires`, `[options.extras_require]` | `configparser`, no interpolation. |
| `setup.py` | Literal `install_requires` and `extras_require` in `setup()` | **Read as a syntax tree, never executed.** |
| `Pipfile` | `[packages]`, `[dev-packages]` | `"*"` means no version constraint. |
| `uv.lock`, `poetry.lock`, `Pipfile.lock` | Every pinned package and version | Shown as `locked` next to what you declared. |
| `package.json` | `dependencies`, `devDependencies`, `peerDependencies`, `optionalDependencies` | Shown as `openai@^4.20.0`. |
| `package-lock.json`, `npm-shrinkwrap.json` | Every installed package (lockfile versions 1 to 3) | Nested `node_modules` paths are handled. |
| `yarn.lock` | Yarn 1 and Yarn Berry entries | Read line by line. |
| `pnpm-lock.yaml` | Package keys (lockfile versions 5 to 9) | No YAML library needed. |
| `pom.xml` | `<dependencies>`, `<dependencyManagement>` (BOMs), profiles | `${properties}` resolved. **Files with entity declarations are refused.** |
| `build.gradle`, `build.gradle.kts` | `"group:artifact:version"` strings and the `group:, name:, version:` form | **Read as text, never run.** Commented lines are skipped. |
| `gradle/libs.versions.toml` | `[libraries]`, with `version.ref` resolved | Gradle version catalogs. |
| `gradle.lockfile` | Every locked dependency | Shown as `locked`. |

Package names are compared the way each registry does: PEP 503 normalisation on
PyPI (so `Slack_SDK`, `slack.sdk` and `slack-sdk` match), case-insensitive names
on npm and Maven. Lockfile pins attach only to an SDK in the same ecosystem.

### `deprecify check`, step by step

1. Load the knowledge base: the TOML files shipped with Deprecify, plus any `--kb`
   files. A malformed file stops the run, naming the file and the entry.
2. Scan the repository as above, collecting quoted model IDs from every source file in
   the same pass, then from `.env`, YAML, TOML, INI and properties files.
3. Match SDK symbols, HTTP endpoints, whole SDKs past end of support, and model IDs
   (only in repositories that use an AI API). With a lockfile or an exact pin, say
   whether a removal breaks your version now or when you upgrade.
4. Sort findings most urgent first, print text, JSON, Markdown, SARIF or HTML, and exit
   with code 1 if `--fail-on` matches.

How an entry finds code:

| Entry field | Matches | Example |
|---|---|---|
| `symbols.pypi`, `.npm`, `.maven` | Call sites in that language, in the scanner's own notation. `*` is any text inside one dotted part, `**` any text at all. A pattern also matches longer paths (`openai.ChatCompletion` matches `openai.ChatCompletion.create`) but never a longer name (`files.upload` never matches `files.uploadV2`). Import statements count too. | `"openai.*.beta.assistants"`, `"com.openai**.beta().threads"` |
| `symbols.http` | Raw HTTP calls whose URL starts with the endpoint, in any language | `"https://api.openai.com/v1/assistants"` |
| `models` | Quoted model IDs in code, with or without the provider's own prefix (`"openai/gpt-4o"`, `"openai:gpt-4o"`, `"models/gemini-2.0-flash"`). Bedrock and Vertex IDs are left out: they retire on their own schedules. | `["gpt-4-32k", "gpt-4-32k-0613"]` |
| `sdks` | Every use of the provider's SDK in that ecosystem, or the manifest line that declares it | `["npm"]` for `aws-sdk` (v2) |
| `removed_in` | The SDK version that removed it. With the version your lockfile or an exact pin sets, the finding says whether your code fails now or when you upgrade | `removed_in.pypi = "1.0.0"` |
| `versions` | The SDK versions the entry is about. When the pinned version is outside them, the entry is skipped | `versions.pypi = ">=0.27, <1.0"` |

Model IDs are also looked for in configuration files: `.env`, YAML, TOML, INI,
`.cfg`, `.conf` and `.properties`. Comment lines and trailing comments, lockfiles,
recorded HTTP traffic (`cassettes`, `snapshots`), issue templates and files over
256 KB are skipped. JSON is skipped too: in repositories it is mostly data.

Deadlines are judged on `--as-of` (default: today) and grouped as **overdue**,
**within 30 days**, **within 90 days**, **later** or **no date set**.

### Knowledge-base entry format

One TOML file per provider in
[`src/deprecify/deprecations/data/`](https://github.com/Deprecify-Labs/deprecify/tree/main/src/deprecify/deprecations/data). TOML needs
no extra dependency, and its dates are real dates.

```toml
provider = "openai"

[[deprecation]]
id = "openai-assistants-api"
title = "The Assistants API shuts down"
kind = "shutdown"                 # shutdown, removal, end-of-support or deprecation
announced = 2025-08-26
sunset = 2026-08-26
replacement = "The Responses API and the Conversations API."
source = "https://developers.openai.com/api/docs/deprecations"   # required
symbols.pypi = ["openai.*.beta.assistants", "openai.*.beta.threads"]
symbols.npm = ["openai**.beta.assistants", "openai**.beta.threads"]
symbols.http = ["https://api.openai.com/v1/assistants", "https://api.openai.com/v1/threads"]
examples.pypi = '''
from openai import OpenAI
OpenAI().beta.assistants.create(model="gpt-4o")
'''
safe.pypi = '''
from openai import OpenAI
OpenAI().responses.create(model="gpt-4o", input="Hello")
'''
```

**Every entry is tested against real code.** The test suite runs each
`examples` snippet through the real scanner and requires the entry to be found,
runs each `safe` snippet and requires it not to be, and checks that every listed
model ID is found. Unknown keys, a missing `source`, a non-`https` link,
duplicate IDs and dates in the wrong order are rejected when the file loads.

### `deprecify diff`: what changed between two spec versions

`deprecify diff old.yaml new.yaml` compares two OpenAPI 3.0 or 3.1 documents (JSON or
YAML files, or https URLs) operation by operation, from a client's side:

- **Requests break** when they stop accepting something they used to: a removed
  property, parameter or enum value, a newly required field, a narrower type, a
  removed `oneOf` variant, a body that is now required.
- **Responses break** when they stop providing something: a removed property or
  success status, a property that may now be missing or `null`.
- **Deprecations** are operations, parameters or properties newly marked
  `deprecated: true`. The removal date is read from an `x-sunset` extension, a
  declared `Sunset` header, or a sentence in the description ("scheduled the
  shutdown ... for November 30, 2026").
- **Safe** changes are additions and relaxations. Renaming a path parameter or
  spelling `enum: [x]` as `const: x` isn't a change.

Checked against real history ([`benchmarks/openapi_history.py`](https://github.com/Deprecify-Labs/deprecify/blob/main/benchmarks/openapi_history.py)):
diffing commits of OpenAI's published spec reports the Evals API deprecation as 12
deprecated operations dated 30 November 2026 (the date on OpenAI's deprecations
page), the Local Shell removal as 33 requests that no longer accept it, a rewrite of
`enum` as `const` as no change, and the new Agents API as 49 safe additions.

### `deprecify diff --code`: which lines a spec change reaches

`deprecify diff old.json new.json --code .` scans the repository too, and lists the
places each breaking change or deprecation reaches. Given this `billing.py`:

```python
import stripe


def sign_up(email):
    return stripe.Customer.create(email=email, legacy_flag=True)


def guest():
    return stripe.Customer.create(description="guest")


def everyone(**filters):
    return stripe.Customer.list(**filters)
```

and a spec version that removes `legacy_flag`, makes `email` required and deprecates
listing customers, the end of the report reads:

```text
YOUR CODE: 3 changes reach 3 places in your code
  /home/you/shop
  POST /v1/customers
    ✖ request body: email: Now required.
        billing.py:9  doesn't send it
    ✖ request body: legacy_flag: Removed: requests that still send it may be rejected.
        billing.py:5  sends it
  GET /v1/customers
    △ operation: Marked deprecated.
        billing.py:13  calls it
  Linked 3 of 3 calls (stripe SDK and HTTP calls) to operations in the specs.
```

- **Raw HTTP calls** are matched by method and URL to a path template, after taking
  off the spec's server path (`https://api.openai.com/v1`).
- **SDK calls** are matched by name, which generated SDKs share with their paths:
  `client.chat.completions.create` is `POST /chat/completions`,
  `stripe.Customer.retrieve` is `GET /v1/customers/{customer}`, and
  `PaymentIntent.confirm` is `POST /v1/payment_intents/{intent}/confirm`. A call is
  linked only when exactly one operation fits. Whose SDK to look at comes from the
  spec's `servers`, or `--provider`.
- **Fields** are read from what the call writes out: keyword arguments, `json={...}`,
  object literals and `JSON.stringify({...})`. A removed field points at the calls
  that send it; a newly required one at those that don't. When part of a request is
  built elsewhere, the place is reported as "may send it" rather than skipped.

Checked on real code ([`benchmarks/spec_links.py`](https://github.com/Deprecify-Labs/deprecify/blob/main/benchmarks/spec_links.py)): four
pinned repositories, in Python, JavaScript and Java, against pinned versions of
OpenAI's and Stripe's published specs. Each SDK method linked goes to the right
operation; webhook helpers and endpoints Stripe has since removed stay unlinked.

### `deprecify ui`: a dashboard on your machine

`deprecify ui` starts a server on `127.0.0.1:8787` and opens your browser. The page
appears at once and fills in when the scan finishes (a few seconds for a repository
of 1,000 files). It has four screens:

- **Overview:** deadline counts and every API, most urgent first.
- **API detail:** the deprecations that affect one API, and every place your code
  uses it, with the code around each place.
- **Deadlines:** a timeline of every dated deprecation, with today marked.
- **Settings:** folders to ignore, applied with a rescan.

It is built to be safe to leave running:

- It listens on `127.0.0.1` only. A new access token is printed each time, in
  the part of the address after `#`, so browsers don't send it to servers or keep it
  in logs. Every data request needs it in an `Authorization` header, never a cookie,
  so other sites open in the same browser can't use it.
- Requests for any other host name are refused, which stops DNS rebinding. A
  strict Content Security Policy allows only the page's own script and styles,
  and every value from your code is shown as text, never as HTML.
- Code is only shown around the places the scan reported. In `.env` and other
  settings files, only the matching line is shown, so a key on the next line stays
  hidden.
- Nothing is sent anywhere: no telemetry, no AI calls, no fonts or scripts from
  the web.

To share it with your team, run it with `--host 0.0.0.0` and a password of 12
characters or more, behind HTTPS. The [`Dockerfile`](https://github.com/Deprecify-Labs/deprecify/blob/main/Dockerfile) does this for a
mounted repository, as a non-root user with the locked dependencies:

```bash
docker build -t deprecify .
docker run --rm -p 127.0.0.1:8787:8787 -e DEPRECIFY_UI_PASSWORD -v "$PWD:/repo:ro" deprecify
```

### `deprecify migrate`: fix it, with tested recipes

`deprecify migrate .` shows, as a unified diff, what each recipe would change in the code
that `check` flags, and lists what it left for a person to decide. `--apply` writes the
changes. Python rewrites go through [LibCST](https://github.com/Instagram/LibCST), and
JavaScript, TypeScript and Java ones edit tree-sitter's tree in place, so formatting and
comments stay as they were. A JavaScript or Java file is moved as a whole or not at all: if
something in it has no rewrite, it stays as it was, and the notes say what.

| Recipe | What it changes |
|---|---|
| `openai-python-v1` | openai 0.x to 1.x. `openai.ChatCompletion.create(...)` becomes `client.chat.completions.create(...)`, with one client per file made from the module settings 0.x used. `resp["choices"][0]["message"]` becomes `resp.choices[0].message` for names that hold a response, streams included. `openai.error.*` moves to the top level under its new names (`Timeout` is `APITimeoutError`), keeping local aliases. Per-call `api_key=` becomes `client.with_options(...)`, and `request_timeout` becomes `timeout`. Tests follow: `patch("app.openai.ChatCompletion.create")` patches the 1.x resource class, and fake responses are built with `openai.types` classes. The requirement moves to `openai>=1,<2.34`: from 2.34 on, a client can't be made without a key, and the recipe makes one when the module is imported (so tests that mock the calls run without a key). Azure configurations, `acreate` with runtime settings and removed endpoints are reported, not guessed |
| `openai-node-v4` | openai (Node) v3 to the current client. `new OpenAIApi(new Configuration({ apiKey }))` becomes `new OpenAI({ apiKey })` (`basePath` is `baseURL`), in ESM and CommonJS; `openai.createChatCompletion(req)` becomes `openai.chat.completions.create(req)`, and the positional methods (`createTranscription(file, model)`) get one request object. v3 returned axios responses: `res.data.choices` becomes `res.choices` and `const { data } = await ...` becomes `const data = await ...`. In the `catch` around them, `error.response.status` becomes `error.status` and `if (error.response)` becomes `error instanceof OpenAI.APIError`. v3's types (`ChatCompletionRequestMessage`) become `OpenAI.Chat.*`. The requirement moves to `openai@^6.0.0` (7 needs Node.js 22). Removed endpoints, axios options, mocks of v3's classes and the client's new need for a key at construction are noted |
| `aws-java-sdk-s3-v2` | AWS SDK for Java 1.x to 2.x, for S3: the client (`AmazonS3ClientBuilder` chains, `defaultClient()`, and the `new AmazonS3Client(...)` constructors AWS's own tool leaves, kept on us-east-1 as in 1.x), credentials providers, `putObject`, `getObjectAsString`, deletes, copies, listings and their getters, and the S3 and service exception types and getters. The dependency moves to `software.amazon.awssdk:s3` in `pom.xml` or Gradle, and 1.x stays alongside while any file still uses it |
| `model-ids` | A retired model ID becomes the one its provider names, wherever code or settings choose a model (`model="gpt-4o"`, `"model": ...`, `.model("gpt-4o")` in Java builders, `OPENAI_MODEL=` in `.env`), in any language. Only where the provider's notice names exactly one replacement (125 mappings, each checked against the notice's own text). Price tables and test expectations that merely mention a model are left alone |
| `langchain-classic` | LangChain 1.0: imports from the modules that moved (chains, retrievers, the hub and others) come from `langchain_classic` |
| `pinecone-v3-client` | `pinecone.init(...)` becomes a `Pinecone` client, and `pinecone.Index(...)` uses it |
| `slack-files-upload-v2` | `files_upload` becomes `files_upload_v2`, where it posts to one channel |
| `huggingface-repo-settings` | `update_repo_visibility` becomes `update_repo_settings` |

Each recipe names the knowledge-base entries it fixes and ships with fixtures in
[`tests/recipes/`](https://github.com/Deprecify-Labs/deprecify/tree/main/tests/recipes): a small repository before and after, and the notes
it should leave. The OpenAI fixture's own tests are then run against the real openai
1.x SDK, with no API key. The Node fixture runs on openai 6 and 7 against a mock of
OpenAI's published API and type-checks with `tsc --strict`, and the AWS fixtures compile
against SDK 2.x and run against an S3 mock (opt-in tests).

Checked on a real project ([`benchmarks/migrate_real.py`](https://github.com/Deprecify-Labs/deprecify/blob/main/benchmarks/migrate_real.py)):
scrapeghost, an open-source scraper whose maintainer moved it to openai 1.x by hand in
November 2023 and then needed six commits of fixes. At its last commit on 0.x, all 37 of
its own tests pass on openai 0.27.10; after `deprecify migrate`, with no edits by hand, all
37 pass on openai 1.109.1, with no API key set.

### `deprecify migrate --verify`: does it still work?

`--verify` runs the project's own tests before and after the migration, and only shows
and writes the changes that broke nothing:

1. It copies the repository twice to a temporary folder, without `.git`, virtual
   environments or secrets files (`.env`, `.netrc`, `.pypirc`), and migrates one copy.
2. It installs each copy in a Docker container, with network access, so dependencies
   can download: uv for Python; npm, Yarn or pnpm from the lockfile for JavaScript; Maven
   or Gradle for Java, which also fetch their test runners without running any test.
3. It runs the tests in a container with **no network**, no host environment variables,
   a read-only system and a non-root user: pytest under coverage.py; Jest, Vitest, Mocha
   or `node --test` with their own reports and coverage; JUnit under Maven or Gradle with
   JaCoCo's agent. The toolchain is the one most changed files are written in.
4. It compares the tests one by one. A test that passed before and fails after is new;
   tests that already failed don't count against the change.
5. If anything fails that passed before, it tests each recipe on its own, leaves out the
   ones that broke tests, and runs the tests again without them.

Every change it keeps gets a label:

| Label | Meaning |
|---|---|
| ✔ verified | nothing newly fails, and passing tests ran every changed function (coverage records which test ran each line). For JavaScript and Java, the tests ran every changed line that is code (coverage for the whole run) |
| ? needs review | nothing newly fails, but no passing test ran some of the change, no test passes at all, or the project has no tests |
| ✖ breaks tests | tests that passed before fail with it: not shown, not written, and the command exits with code 1 |

Tests that call the real API can run with `--mock openai=openapi.yaml` (Python projects, so
far): a mock server
built from the spec answers inside the container, and the OpenAI or Anthropic SDK is
pointed at it, so no key or network is needed. The real `openai` 1.x SDK parses its
answers to OpenAI's published spec into proper response objects. Run in Docker against
that spec, on projects whose tests call the API with nothing mocked in the test, a
migration that reads the response where it calls the API is *verified*, and one that
passes the response to a helper reading it as a dict is *breaks tests*.

Checked in Docker on small projects built for it: a migration that turns a test's fake
response into a 1.x object, which a helper then reads as a dict, is labelled *breaks
tests* and nothing is kept; with two recipes, only the one that broke a test is left out;
and a change no test calls is *needs review*, not *verified*.

### `--allow-llm`: AI fixes for what no recipe covers

With `--verify --allow-llm`, Deprecify asks Claude to rewrite the function around each
finding that no recipe handles, such as a call to the retired Assistants API. Each fix is
then tested like a recipe, on top of the recipe changes already kept, and applied only
when nothing newly fails *and* passing tests ran it. Everything else is reported with the
reason, never applied.

- **Your key, your bill.** Sign in with `ant auth login`, or set `ANTHROPIC_API_KEY`, or
  save a key in this machine's keychain with `deprecify key set` (or the dashboard's
  Settings page). The request goes from your machine to Anthropic's API, never through
  Deprecify, and the key is never printed or written to a file.
- **Priced first.** Each fix is priced at its most before it is sent, from a free token
  count: "up to $0.41" for a typical function, which assumes the longest possible reply at
  the dearest rates. What it actually cost is recorded. Limits: $2 per run and $20 per
  month by default (`--max-cost`, `--monthly-cap`).
- **Narrow.** One function per file per run, Python only, and never a model retirement:
  which model to move to is your choice.
- **Nothing without it.** Scanning, checking, recipe fixes and verification all work with
  no key.

### Your AI assistant asks first (MCP)

Coding assistants learned APIs from old code, so they still write `openai.ChatCompletion.create`
and retired model IDs. `deprecify mcp` is an MCP server they can ask before they write:

| Tool | What it answers | Writes? |
|---|---|---|
| `is_retired` | Is this model ID, SDK call or endpoint deprecated or retired? When, what replaces it, and the provider's notice | No |
| `check_code` | What in this repository (or one file) is affected, and where | No |
| `list_recipes` | Which migrations Deprecify can make | No |
| `plan_migration` | The diff a recipe would make, and what to check by hand | No |
| `apply_migration` | Make it. With `verify`, the project's tests run before and after in Docker, and only changes that broke no test are written | Yes |

It runs on your machine over stdio: no account, no key, nothing sent anywhere. Set it up:

```bash
pipx install "deprecify[mcp]"
deprecify assistants                    # prints the setup for Claude Code, Codex, Cursor and Antigravity
deprecify assistants cursor --write     # or add it to this project: .cursor/mcp.json and a rule
```

`--write` adds the server to the client's project config (`.mcp.json`, `.codex/config.toml`,
`.cursor/mcp.json`, `.agents/mcp_config.json`), keeps what is already there, leaves a file it
can't parse alone, and adds one rule to `CLAUDE.md`, `AGENTS.md` or the client's rules folder:
ask `is_retired` before adding or changing a model ID or SDK call. Running it twice changes nothing.
For Claude Code alone:

```bash
claude mcp add --scope project deprecify -- uvx --from "deprecify[mcp]" deprecify mcp
```

Tested with the MCP SDK's own client in the test suite, and in Claude Code (`claude mcp list`:
connected). Codex, Cursor and Antigravity read the same server; their setup follows each
client's documented format but hasn't been run in those clients yet.

### Pull requests from CI (GitHub Action)

```yaml
# .github/workflows/deprecify.yml
on:
  pull_request:
  schedule: [{cron: "0 6 * * 1"}]     # Mondays: open migration pull requests
permissions: {contents: write, pull-requests: write, security-events: write}
jobs:
  check:
    if: github.event_name == 'pull_request'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: Deprecify-Labs/deprecify@v0.9.3   # a release tag: see the Releases page
        with: {fail-on: overdue}
  migrate:
    if: github.event_name == 'schedule'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: Deprecify-Labs/deprecify@v0.9.3
        with: {mode: migrate}
```

- **`mode: check`** (default) uploads SARIF to code scanning, writes a job summary, and keeps one
  comment on the pull request up to date. `fail-on` (`overdue`, `soon`, `any`) fails the job.
- **`mode: migrate`** opens one pull request per recipe, on a `deprecify/<recipe>` branch, and
  updates it on the next run. The description comes from `deprecify migrate --format markdown`:
  what changed, the provider's notice, the test results before and after, and what to check by
  hand. With `verify: true` (the default) a change that breaks a test is left out. **It never
  merges anything.** Repositories must allow Actions to create pull requests (Settings → Actions).

The same description is available anywhere: `deprecify migrate --verify -f markdown -o pr.md`.

On the GitHub Marketplace the Action is `Deprecify-Labs/deprecify-action`, which installs a PyPI
release of Deprecify; this repository's `action.yml` installs from its own checkout. The two share
the same inputs and the same scripts in `action/`.

---

### Can AI agents still integrate your API? (`deprecify agent-check`)

More and more integrations are written by AI coding agents. If your docs still show a
retired endpoint, or don't make a required field obvious, agents will keep writing code
that breaks. `agent-check` measures it:

```bash
deprecify agent-check openapi.json --docs docs/ --agent claude -f html -o agent-check.html
```

1. **Tasks.** One per operation in the spec (`--limit`, default 5), or your own in a TOML
   file (`--tasks`): a prompt and the operations a correct program calls.
2. **The agent** gets only your docs and the spec, through two tools (list the files, read
   one a page at a time), and submits one program per attempt (`--attempts`, default 3).
3. **Each program runs in Docker against a mock of your API**, built from the spec, with no
   network. The mock answers like your API, records every request, and returns 400 when a
   required parameter or body field is missing.
4. **The score**: an attempt works when it calls what the task expects, with nothing
   missing, and exits cleanly. The report lists the deprecated operations attempts still
   called, the deprecated SDK calls and retired model IDs in their code (from
   `deprecify check`), and the endpoints they invented.

Three recorded attempts at one task, run against OpenAI's published spec:

```text
1 of 3 attempts worked (33%) · cost $0.00

chat: 1 of 3 worked
  ✔ attempt 1
  ✖ attempt 2: never called POST /chat/completions; the program exited with 1
      deprecated in its code: Module-level API classes such as openai.ChatCompletion were removed in openai 1.0 (line 5, 6)
      deprecated in its code: GPT-4o, GPT-4o mini, GPT-4.1 and GPT-4.1 mini shut down on the OpenAI API (line 6)
  ✖ attempt 3: called POST /chat/completions, but it lacked body field 'messages'; the program exited with 1
```

- **Agents.** `--agent claude` uses your own Anthropic key (as for `--allow-llm`), with the
  same per-run and monthly limits; each turn's cost is estimated at its most before it is sent.
  `--agent recorded --recorded runs.json` replays attempts saved with `--record`, for free:
  to rerun the scoring after you change your docs' examples, or to compare agents.
- **Docker only.** The programs are written by an AI, so they never run on your machine.
- **Reports** in text, JSON and a self-contained HTML page to share.

### Migration kits for API providers

A provider that deprecates an endpoint can give its customers' Deprecify the knowledge to
find and fix it. A kit is one TOML file: knowledge-base entries in the usual format, plus
**renames** that fix the code.

```bash
deprecify kit init old-openapi.json new-openapi.json -p stripe \
  --source https://stripe.com/docs/upgrades -o kit.toml   # a first draft, to complete
deprecify kit check kit.toml                              # does it load?
deprecify check . --kit kit.toml                          # customers: what's affected
deprecify migrate . --kit kit.toml --verify               # customers: fix it, tested
deprecify kit action https://example.com/kit.toml -p Stripe -o deprecify-stripe.yml
```

- **`kit init`** compares two versions of the spec. Removed and newly deprecated operations
  become entries; an operation that kept its `operationId` but moved path becomes a URL
  rename. What a spec can't say, such as the SDK calls that reach an endpoint or what
  replaces a removal, is left as comments to fill in.
- **Renames** are `url = ["/v1/charges/{charge}/capture", "/v2/payments/{charge}/capture"]`
  (whatever the code puts where `{charge}` is moves along) or `call = ["old_name",
  "new_name"]`, in any language, only on lines the scan tied to one of the kit's entries.
  A flagged line no rename fits is left and listed to check by hand.
- **`kit action`** writes the workflow customers copy into `.github/workflows/`. It runs
  the Action with `kit:` set to where you publish the kit (https only), and opens a pull
  request with the fix, checked by their tests. It never merges anything.

This is a prototype: kits fix renames only, and a kit's entries match code like any other
entry, so `--kit` changes nothing for code that doesn't use your API.

---

## 🧰 Tech stack

```mermaid
flowchart LR
    subgraph RUN["Runs on your machine: uv tool install deprecify"]
        TY["Typer<br/><small>CLI: scan, check, diff, migrate, ui, ...</small>"]
        AST["Python ast<br/><small>Python code</small>"]
        TS["tree-sitter<br/><small>JavaScript, TypeScript, Java</small>"]
        STD["tomllib, json, xml.etree, configparser<br/><small>16 manifest formats, knowledge base</small>"]
        OUT["Reports<br/><small>text, JSON, Markdown, SARIF, HTML</small>"]
    end
    subgraph DEV["Builds and checks it"]
        UV["uv + hatchling<br/><small>locked installs, builds</small>"]
        QA["Ruff, pytest + coverage,<br/>codespell, gitleaks"]
        CI["GitHub Actions<br/><small>pre-commit, tests on 3.12 and 3.14,<br/>Codecov, daily watcher, PyPI release</small>"]
    end
    TY --> AST
    TY --> TS
    TY --> STD
    AST --> OUT
    TS --> OUT
    STD --> OUT
    UV --> QA --> CI

    classDef run fill:#d1fae5,stroke:#047857,stroke-width:2px,color:#064e3b
    classDef dev fill:#dbeafe,stroke:#1d4ed8,stroke-width:2px,color:#172554
    class TY,AST,TS,STD,OUT run
    class UV,QA,CI dev
```


| Layer | Built today | Planned (phase) |
|---|---|---|
| Language | Python 3.12+. Scans Python, JavaScript/TypeScript and Java | Kotlin, Go, C# and Ruby (after 31 January) |
| CLI | [Typer](https://typer.tiangolo.com/): `scan`, `check`, `diff`, `migrate`, `ui`, `apis`, `deprecations`, `mcp`, `assistants`, `key`, `agent-check`, `kit` | A first paid `agent-check --agent claude` run (9) |
| Dashboard | [Starlette](https://www.starlette.io/) and [uvicorn](https://www.uvicorn.org/), in the optional `ui` extra. The page is plain HTML, CSS and JavaScript: no build step, no Node, nothing loaded from the web | The landing page's branding (2); publishing the Docker image to a registry |
| Knowledge base | TOML read with the standard library's `tomllib`; 153 entries, each with a source and tested examples. A daily workflow watches 45 providers' deprecation pages and opens a pull request with new dates, model IDs and API paths. API providers' migration kits add their own entries (`--kit`) | API versions selected at runtime, such as Stripe's (2) |
| Code analysis | Standard-library `ast` for Python; [tree-sitter](https://tree-sitter.github.io/) with the JavaScript, TypeScript and Java grammars, across files for JavaScript modules and Java's own factory methods; [LibCST](https://github.com/Instagram/LibCST) for Python rewrites, and edits to tree-sitter's tree for JavaScript, TypeScript and Java, both keeping formatting and comments | More recipes per language |
| Manifests | `tomllib`, `json`, `configparser`, `xml.etree`, `ast` and a PEP 508 parser: 16 formats across PyPI, npm and Maven/Gradle, including 7 lockfiles | More ecosystems after 31 January |
| API specs | OpenAPI 3.0 / 3.1 in JSON or YAML ([PyYAML](https://pyyaml.org/), C loader), `$ref` resolution, a client-side diff of operations, parameters, bodies, responses and authentication. Changes are linked to call sites: raw HTTP calls by URL, SDK calls by method name, and request fields written out in the call | External `$ref` files and Swagger 2.0 |
| Verification | [Docker](https://www.docker.com/) with the pinned [uv](https://docs.astral.sh/uv/) images: a read-only container, no added privileges, a non-root user, no host environment, and no network for the tests. [pytest](https://pytest.org/) under [coverage.py](https://coverage.readthedocs.io/) with per-test contexts. Node (`node:*-bookworm-slim`), Maven and Gradle images for JavaScript and Java, with Jest/Vitest/Istanbul, lcov and [JaCoCo](https://www.jacoco.org/) coverage. A mock API server built from an OpenAPI spec, standard library only | Mocks for JavaScript and Java projects |
| LLM fallback | Claude (`claude-opus-5-5`) through the [Anthropic SDK](https://github.com/anthropics/anthropic-sdk-python), in the optional `ai` extra; your own key or `ant auth login`; [keyring](https://github.com/jaraco/keyring) for a saved key | Fixes for JavaScript/TypeScript and Java code (8) |
| Integrations | SARIF 2.1.0 for GitHub code scanning, Markdown for PR comments and descriptions, `--fail-on` exit codes. A composite GitHub Action (`action.yml`). An MCP server on the official [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk), in the optional `mcp` extra | GitHub Marketplace and MCP directory listings (7) |
| Packaging | [hatchling](https://hatch.pypa.io/), [uv](https://docs.astral.sh/uv/), release workflow with PyPI trusted publishing | First PyPI release (1) |
| Quality | [Ruff](https://docs.astral.sh/ruff/) lint + format, [pytest](https://pytest.org/) with coverage on [Codecov](https://codecov.io/gh/Deprecify-Labs/deprecify), [codespell](https://github.com/codespell-project/codespell), [pre-commit](https://pre-commit.com/) hooks (tests on push), [accuracy benchmark](https://github.com/Deprecify-Labs/deprecify/blob/main/benchmarks/RESULTS.md) on 57 open-source repos | More independent applications in the benchmark (10) |
| CI | GitHub Actions: every pre-commit hook plus a secret scan of the whole git history, tests on Python 3.12 and 3.14 (the oldest and newest supported), tag-triggered release | Marketplace listing (7) |
| Security | [gitleaks](https://github.com/gitleaks/gitleaks) on every commit and over the whole history in CI, private vulnerability reporting; a project's tests run in a sandbox, without its secrets files | Signed releases (10) |
| Docs | Markdown and website | [deprecify.pages.dev](https://deprecify.pages.dev): static React site on Cloudflare Pages; custom domain not configured |

Runtime dependencies: **Typer**, **PyYAML**, **LibCST** and **tree-sitter** with its JavaScript,
TypeScript and Java grammars. All ship prebuilt wheels, so nothing is compiled
on install. The dashboard's server, **Starlette** and **uvicorn**, comes only with the
`ui` extra. AI fixes need the `ai` extra: the **Anthropic SDK** and **keyring**. The
Anthropic SDK depends on the OpenTelemetry API package, which records and sends nothing
unless a program sets up tracing; Deprecify doesn't.

---

## ⚡ Quick start

Install from PyPI (Python 3.12 or newer):

```bash
pipx install deprecify        # or: uv tool install deprecify
```

Both make `deprecify` available in every folder. With pip, install it inside a virtual
environment; outside one, Homebrew, Debian and Ubuntu stop pip with
`externally-managed-environment`:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install deprecify
```

The dashboard (`ui`), AI fixes (`ai`) and the MCP server (`mcp`) are optional extras. Name every
one you want, because uv and pipx replace the whole install:

```bash
uv tool install "deprecify[ui,ai,mcp]"
pipx install --force "deprecify[ui,ai,mcp]"        # --force: if it's already installed
python -m pip install "deprecify[ui,ai,mcp]"       # in the virtual environment
```

Scan a repository:

```bash
deprecify scan .
```

```text
Scanned 3 files (1 Java, 1 Python, 1 TypeScript) in /home/you/acme

● openai (JS/TS)  [openai@^4.20.0 (web/package.json)]  1 use
    web/src/checkout.ts:2  import "openai"
    web/src/checkout.ts:9  openai().responses.create
● openai (Python)  [openai>=1.0 (requirements.txt), locked 1.54.0 (uv.lock)]  2 uses
    api/chat.py:1  from openai import OpenAI
    api/chat.py:5  openai.OpenAI
    api/chat.py:8  openai.OpenAI().chat.completions.create
● stripe (Java)  [com.stripe:stripe-java:24.0.0 (billing/pom.xml)]  2 uses
    billing/src/main/java/app/Refunds.java:3  import com.stripe.exception.StripeException
    billing/src/main/java/app/Refunds.java:4  import com.stripe.model.Refund
    billing/src/main/java/app/Refunds.java:5  import com.stripe.param.RefundCreateParams
    billing/src/main/java/app/Refunds.java:9  com.stripe.param.RefundCreateParams.builder().setCharge().build
    billing/src/main/java/app/Refunds.java:10  com.stripe.model.Refund.create
● stripe (JS/TS)  [stripe@^14.0.0 (web/package.json)]  1 use
    web/src/checkout.ts:1  import "stripe"
    web/src/checkout.ts:8  stripe().paymentIntents.create
```

One repository, three languages. In Python the OpenAI client lives on
`self.client`; in TypeScript both clients are injected as
`constructor(private readonly stripe: Stripe, private readonly ai: OpenAI)`;
in Java the Stripe calls go through a builder. All are found. Imports are
listed but not counted as uses.

Check it against the knowledge base:

```bash
deprecify check .
```

```text
Checked 3 files (1 Java, 1 Python, 1 TypeScript) in /home/you/acme
against 151 deprecations, as of 13 Dec 2026.

OVERDUE (6)
  ✖ Module-level API classes such as openai.ChatCompletion were removed in openai 1.0
    openai · removed 6 Nov 2023 (1133 days ago)
    Replace with: Create a client and call its resources: client = OpenAI(); client.chat.completions.create(...).
    Source: https://github.com/openai/openai-python/discussions/742
      api/chat.py:8  openai.ChatCompletion.create
  ✖ The AWS SDK for JavaScript v2 (aws-sdk) reached end of support
    aws-sdk-js-v2 · end of support 8 Sep 2025 (461 days ago)
    Replace with: The AWS SDK for JavaScript v3: modular @aws-sdk/client-* packages.
    Source: https://aws.amazon.com/blogs/developer/announcing-end-of-support-for-aws-sdk-for-javascript-v2/
      web/package.json:4  aws-sdk
  ✖ The Assistants API shuts down
    openai · shutdown 26 Aug 2026 (109 days ago)
    Replace with: The Responses API and the Conversations API.
    Source: https://developers.openai.com/api/docs/deprecations
      api/chat.py:12  openai.OpenAI().beta.assistants.create
      api/chat.py:13  openai.OpenAI().beta.threads.create
  ✖ Claude Sonnet 4.5 retires on the Claude API
    anthropic · shutdown 30 Nov 2026 (13 days ago)
    Replace with: claude-sonnet-5-5.
    Source: https://platform.claude.com/docs/en/about-claude/model-deprecations
      web/src/agent.ts:7  claude-sonnet-4-5
  … (two more overdue findings: the AWS SDK for Java 1.x and gpt-3.5-turbo)

WITHIN 90 DAYS (1)
  △ GPT-4o, GPT-4o mini, GPT-4.1 and GPT-4.1 mini shut down on the OpenAI API
    openai · shutdown 14 Jan 2027 (in 32 days)
    Replace with: gpt-6-luna.
    Source: https://developers.openai.com/api/docs/deprecations
      api/chat.py:12  gpt-4o

7 deprecations affect this code: 6 overdue, 1 within 90 days.
```

In CI, fail the build and upload the results to GitHub code scanning:

```bash
deprecify check . --fail-on soon --format sarif --output deprecify.sarif
```

The dashboard needs the `ui` extra:

```bash
pipx install "deprecify[ui]"
```

```bash
deprecify ui
```

### CLI reference

| Command | What it does |
|---|---|
| `deprecify scan [PATH]` | Which API SDKs a repository uses, and where (default: current directory) |
| `deprecify check [PATH]` | Which deprecations affect it, how soon, what replaces them, and the source |
| `deprecify apis [NAME]` | The 108 supported providers: SDK packages, API hosts, changelog pages |
| `deprecify diff OLD NEW` | What changed between two versions of an OpenAPI spec (files or https URLs), for clients. With `--code PATH`, the places each change reaches |
| `deprecify migrate [PATH]` | Show the fixes the recipes would make, as a diff; `--apply` writes them |
| `deprecify ui [PATH]` | Open the dashboard in your browser, served from 127.0.0.1. Needs the `ui` extra |
| `deprecify mcp` | Run the MCP server over stdio, for AI assistants. Needs the `mcp` extra |
| `deprecify assistants [CLIENT...]` | Print the MCP setup for Claude Code, Codex, Cursor and Antigravity; `--write` adds it to the project at `--path` |
| `deprecify agent-check SPEC` | Ask an AI agent to integrate the API from its docs, run the programs against a mock in Docker, and score them |
| `deprecify kit init\|check\|action` | Migration kits for API providers: draft one from two specs, check it, write the workflow for customers |
| `deprecify key set\|status\|forget` | Keep an Anthropic API key in this machine's keychain, for AI fixes. Never printed |
| `deprecify deprecations` | Every deprecation in the knowledge base, most urgent first |
| `deprecify --version` | Show the installed version |

| Option | Commands | What it does |
|---|---|---|
| `--format`, `-f` | all | `text` (default), `json`, `markdown`; `html` for `scan` and `check`; `sarif` for `check`; `migrate` takes `text`, `json` or `markdown` (a pull request's description) |
| `--json` | `scan`, `check`, `diff`, `migrate` | Same as `--format json` |
| `--apply` | `migrate` | Write the changes: all of them or none. A file edited since the scan read it stops the write; a failed write puts back what it wrote |
| `--recipe`, `-r` | `migrate` | Run only this recipe. Repeatable. `--list` shows them all |
| `--verify` | `migrate` | Run the project's tests before and after, and label each change. Only changes that broke no test are shown and written |
| `--sandbox` | `migrate` | Where `--verify` runs the tests: `docker` (default), or `local`, on this machine, with network and no container |
| `--mock PROVIDER=SPEC` | `migrate` | During `--verify`, answer `openai` or `anthropic` requests from an OpenAPI spec. Repeatable |
| `--allow-llm` | `migrate` | With `--verify`: ask Claude to fix what no recipe covers, and keep a fix only when the tests pass and ran it |
| `--max-cost`, `--monthly-cap`, `--max-fixes` | `migrate` (the first two also `agent-check`) | Limits for AI fixes: dollars this run (default 2), dollars this month (default 20, or `DEPRECIFY_MONTHLY_CAP`), and how many fixes (default 5) |
| `--timeout` | `migrate`, `agent-check` | Seconds each install and test run may take (default 900) |
| `--output`, `-o FILE` | all | Write the report to a file instead of printing it |
| `--all` | `scan`, `check` | Show every place instead of the first five |
| `--ecosystem`, `-e` | `scan`, `check`, `apis` | Only `python`, `js` or `java`. Repeatable |
| `--provider`, `-p` | `scan`, `check`, `deprecations` | Only this provider, such as `openai`. Repeatable |
| `--exclude`, `-x GLOB` | `scan`, `check`, `migrate`, `ui`, `diff --code` | Skip matching folders or files, such as `tests` or `*.spec.ts`. Repeatable |
| `--code PATH` | `diff` | Scan this repository and list the places each breaking change or deprecation reaches |
| `--provider`, `-p` | `diff` | Whose API the spec describes, such as `stripe`, when its `servers` don't say. Needed to link SDK calls |
| `--port` | `ui` | Port to listen on (default 8787, or the next free one) |
| `--host` | `ui` | Address to listen on (default `127.0.0.1`). Any other address needs `--password` |
| `--password` | `ui` | Password for the page, 12 characters or more. Prefer the `DEPRECIFY_UI_PASSWORD` variable |
| `--no-browser` | `ui` | Print the address instead of opening it |
| `--fail-on` | `check` | Exit with code 1 when anything is `overdue`, due within 90 days (`soon`), or at all (`any`) |
| `--fail-on` | `diff` | Exit with code 1 on `breaking` changes, or on `deprecation`s too. With `--code`, only changes that reach your code count |
| `--as-of DATE` | `check` | Judge deadlines on another day, such as your next release date |
| `--kb PATH` | `check`, `deprecations` | Add your own knowledge-base TOML file or folder |
| `--kit PATH` | `check`, `migrate` | Add a provider's migration kit: its deprecations, and for `migrate` the `provider-kit` recipe |
| `--docs`, `--tasks`, `--limit` | `agent-check` | The API's docs folder; your own tasks (TOML), or how many to derive from the spec (default 5) |
| `--agent`, `--recorded`, `--record` | `agent-check` | `claude` (your key) or `recorded` (replay a saved file); save attempts to replay later |
| `--attempts` | `agent-check` | Attempts per task (default 3) |
| `--category`, `-c` | `apis` | Only categories containing this text, such as `payments` |

| Exit code | Meaning |
|---|---|
| `0` | Completed (unreadable files are listed, not fatal) |
| `1` | `check --fail-on` or `diff --fail-on` matched at least one finding, or `migrate --verify` found a recipe that breaks tests |
| `2` | Bad input: the path is not a directory, an option is invalid, or a knowledge-base file is malformed |

### JSON output

```json
{
  "root": "/home/you/acme",
  "files_scanned": 3,
  "languages": { "Java": 1, "Python": 1, "TypeScript": 1 },
  "apis": [
    {
      "provider": "openai",
      "package": "openai",
      "ecosystem": "pypi",
      "declared": { "name": "openai", "specifier": ">=1.0", "source": "requirements.txt", "locked": false, "ecosystem": "pypi" },
      "locked": { "name": "openai", "specifier": "==1.54.0", "source": "uv.lock", "locked": true, "ecosystem": "pypi" },
      "call_sites": [
        { "file": "api/chat.py", "line": 1, "symbol": "from openai import OpenAI", "kind": "import" },
        { "file": "api/chat.py", "line": 5, "symbol": "openai.OpenAI", "kind": "call" },
        { "file": "api/chat.py", "line": 8, "symbol": "openai.OpenAI().chat.completions.create", "kind": "call" }
      ]
    }
  ],
  "errors": []
}
```

(The other three APIs are left out above.) `declared` is `null` when an SDK is
used but not listed in any manifest. That's often a sign of an unpinned,
transitive dependency. `locked` is `null` when no lockfile pins it. Locked
specifiers are always written `==version`, in every ecosystem.

---

## 🔌 Supported APIs

**108 API providers, 241 SDK packages**, in Python (PyPI), JavaScript/TypeScript
(npm) and Java (Maven and Gradle). "Raw HTTP" means calls made without the SDK
are found too, for the 74 providers whose API host is known: `requests`, `httpx`,
`aiohttp` or `urllib` in Python; `fetch`, `axios`, `got`, `ky` or `new URL()` in
JavaScript; `URI.create`, `HttpRequest`, `RestTemplate`, `WebClient`, OkHttp or
Apache `HttpGet`/`HttpPost` in Java.

| Category | Providers |
|---|---|
| AI models (15) | Anthropic, OpenAI, Google Gemini API, Google Generative AI SDK (legacy), Google Vertex AI, Azure OpenAI, Mistral AI, Cohere, Groq, xAI, DeepSeek, Together AI, Fireworks AI, Perplexity, OpenRouter |
| AI speech, images and embeddings (7) | Hugging Face, Replicate, Stability AI, Voyage AI, ElevenLabs, AssemblyAI, Deepgram |
| AI frameworks and vector databases (14) | LangChain (core, community, OpenAI), LangChain4j, LlamaIndex, LiteLLM, Spring AI, Semantic Kernel, Vercel AI SDK, Pinecone, Weaviate, Qdrant, Chroma |
| Payments and commerce (14) | Stripe, Plaid, PayPal (and its legacy REST and Checkout SDKs), Shopify, Braintree, Adyen, Square, Razorpay, GoCardless, Mollie, Paddle, Checkout.com |
| Messaging and email (12) | Twilio, Twilio SendGrid, Resend, Slack, Vonage, Mailgun, Postmark, Mailchimp, Discord, Telegram Bot API, Pusher, OneSignal |
| Developer platforms (6) | GitHub, GitLab, Atlassian (Jira, Confluence), Linear, Datadog, PagerDuty |
| CRM, productivity and documents (11) | HubSpot, Salesforce, Notion, Airtable, Asana, Intercom, Zendesk, Docusign, Dropbox, Xero, Contentful |
| Identity, analytics, maps and social (12) | Auth0, Okta, Clerk, Mixpanel, Segment, Google Maps Platform, Mapbox, Google Ads API, Google APIs, Meta Graph API, X (Twitter), Reddit |
| Cloud (17) | AWS (and the end-of-support JavaScript v2 and Java 1.x SDKs), Google Cloud Storage, BigQuery, Pub/Sub, Firestore, Firebase Admin, Azure Blob Storage, Cosmos DB, Service Bus, Key Vault, Cloudflare, Supabase, Vercel, DigitalOcean, Heroku |

`deprecify apis` lists each provider's packages, API hosts and the page where it
announces deprecations (45 providers have one recorded); `--format json` gives
all of it. Adding an API is a two-line change in its category file in
[`src/deprecify/known_apis/`](https://github.com/Deprecify-Labs/deprecify/tree/main/src/deprecify/known_apis). See
[CONTRIBUTING.md](https://github.com/Deprecify-Labs/deprecify/blob/main/CONTRIBUTING.md), or
[request one](https://github.com/Deprecify-Labs/deprecify/issues/new?template=api_request.yml).

---

## 📚 What `deprecify check` knows

153 entries from 19 providers, checked on 13 December 2026 against each
provider's own deprecation page, changelog or migration guide. `deprecify
deprecations` lists them all.

| Provider | Entries | Covers |
|---|---|---|
| OpenAI | 40 | 146 retired or retiring model IDs (GPT-3 to GPT-5, o-series, realtime, audio, image, Sora); the Assistants API; the Realtime beta; Edits, Fine-tunes, Engines, Prompts, Evals and audio translations endpoints; self-serve fine-tuning; the Python 1.0 and Node 4 SDK removals |
| Google | 35 | 57 Gemini API model IDs; the end of support for `google-generativeai` and `@google/generative-ai`; the Vertex AI SDK's generative modules (removed after 24 June 2026) |
| Groq | 24 | 39 model IDs |
| Mistral AI | 20 | 51 model IDs |
| Anthropic | 11 | 23 Claude model IDs |
| Cohere | 4 | 12 model IDs; the deprecated Generate, Summarize, Classify and Connectors endpoints |
| HubSpot | 3 | OAuth v1 (shuts down 16 February 2027), Contact Lists v1, HubDB v2 |
| PayPal | 3 | The legacy Python and Node.js REST SDKs and the Checkout Node.js SDK |
| AWS | 2 | End of support for the SDK for JavaScript v2 and the SDK for Java 1.x |
| Hugging Face | 2 | `huggingface_hub` 1.0 removals (`Repository`, Keras 2 and TensorFlow helpers); `InferenceApi` |
| LangChain | 2 | LangChain 1.0 moving chains, retrievers, the hub and older modules to `langchain-classic`, in Python and JavaScript |
| Pinecone | 2 | `pinecone.init()` (Python SDK v3) and the legacy `PineconeClient` (Node.js) |
| LangChain4j | 1 | `ChatLanguageModel` renamed to `ChatModel` in 1.0 |
| Slack | 1 | `files.upload` (sunset 12 November 2025) |
| Stripe | 1 | The Sources API |

Your own deprecations, such as an internal API's sunset or a provider notice not
covered yet, go in a TOML file passed with `--kb`. API providers can ship theirs, with
the fixes, as a [migration kit](#migration-kits-for-api-providers) (`--kit`).

---

## 📏 Accuracy

Measured on 38 open-source repositories (20,810 files) pinned to exact commits:
LibreChat, AnythingLLM, pydantic-ai, the OpenAI Agents SDK, Netflix Dispatch, Saleor,
Home Assistant, and the official AWS, Google Cloud, Azure, Stripe, Twilio, OpenAI,
Anthropic and LangChain4j samples. On 15 December, 19 more were added, so 25 are mainly
TypeScript or JavaScript and 15 mainly Java (57 in all, 23,800 files): precision on them
was 40 of 40 for Java and, after a fix the sample led to, 39 of 40 for JavaScript and
TypeScript ([details](https://github.com/Deprecify-Labs/deprecify/blob/main/benchmarks/RESULTS.md#typescript-and-java-at-scale-15-december-2026)).

| | Python | JavaScript / TypeScript | Java |
|---|---|---|---|
| Precision (sampled uses that are real SDK uses) | 99 / 100 | 80 / 80 | 79 / 80 |
| Import recall | 100% | 100% | 100% |
| Recall of uses (estimated) | 92.9% | 99.1% | 97.3% |

The benchmark found 13 problems, now fixed and covered by tests, and led to Java lambda
parameters being followed. Method, confidence
intervals, every reviewed row and the per-repository results:
**[benchmarks/RESULTS.md](https://github.com/Deprecify-Labs/deprecify/blob/main/benchmarks/RESULTS.md)**. To rerun it:
`uv run python benchmarks/run.py --workdir ~/deprecify-bench`.

`deprecify check` on the same 38 repositories (as of 13 December 2026) found
**347 deprecations affecting 24 of them**, at 11,255 places, in about a minute in all.
In a random sample of 40 places, **39 were real uses** of a retired model or a
deprecated API. The other was a model name inside a Python docstring. Three of the 39 are in
Azure OpenAI configuration, where Azure's own retirement dates apply rather than
OpenAI's. In configuration files it found 17 places, all real settings, such as
`langchain4j.open-ai.chat-model.model-name=gpt-4o-mini` and `MEM0_DEFAULT_LLM_MODEL=gpt-5-mini`.
Details are in [benchmarks/RESULTS.md](https://github.com/Deprecify-Labs/deprecify/blob/main/benchmarks/RESULTS.md#deprecify-check-on-the-corpus).

---

## 🚧 Known limitations

Phase 1 fixed the v0.1 gaps (clients on `self`, annotations, `with` blocks,
scopes and reassignment, namespace packages, lockfiles and the small registry)
and added JavaScript/TypeScript and Java. What's left:

| Limitation | Consequence |
|---|---|
| **No cross-module tracking** | A client created in `clients.py` (or `client.ts`) and imported elsewhere is found where it's created, but calls through it in other files are missed unless they're typed (`def f(client: OpenAI)`, `f(client: OpenAI)`, `OpenAIClient client`). |
| **Factories aren't followed** | `client = make_client()` hides the name unless the result is typed where it's used. In Java, a declared type is enough. |
| **Untyped parameters** | `def f(container): container.query_items()` isn't followed: the parameter's type isn't written down. Java lambda parameters are followed when the receiver is known (see below). |
| **Unresolved Java receivers** | A lambda is only followed when the object it's passed to resolves. With a factory method (`getEc2AsyncClient().createVpc(...).thenCompose(r -> ...)`) or an ambiguous wildcard, neither is followed. After `.map(...)` the element type is unknown. |
| **Wrappers and dynamic imports** | `instructor.from_openai(client)`, `pytest.importorskip("google.genai")` and lazy `import()` helpers hide the SDK. |
| **Source order, not control flow** | Within a scope, the last assignment above a line wins. Different branches of an `if` aren't told apart. |
| **HTTP detection needs a static URL** | URLs built at runtime (from config files or environment variables) aren't matched. Constants, f-strings, template literals, `+`, `urljoin`, and `??` / `\|\|` fallbacks are. |
| **Ambiguous Java wildcards** | With two SDK wildcard imports, or one plus a non-JDK wildcard, names aren't guessed. |
| **Newest Python syntax** | Python files are parsed by the Python running Deprecify, so Python 3.14 syntax (`except A, B:`) needs Deprecify on Python 3.14. Such files are listed as errors. |
| **Generated and bundled code** | `.d.ts`, `*.min.js`, files over 2 MB and build folders (`dist`, `build`, `target`, `.next`, `node_modules`) are skipped. |
| **Three languages** | Kotlin files aren't scanned (their Gradle manifests are read). Go, C# and Ruby come after 31 January. |
| **Versions need a lockfile or an exact pin** | `check` reads the version from a lockfile or `==1.2.3`-style pin. A range such as `openai>=1.0` doesn't say which version runs, so the finding doesn't claim one. API versions (Stripe, Google Ads) aren't tracked yet. |
| **Model IDs in code strings and settings files** | IDs built at runtime, or kept in JSON, aren't found. Text that merely mentions a model inside a string or docstring is. |
| **One schedule per model ID** | A model ID is matched to its maker's API. Azure OpenAI deployments, and the same open model on another host, retire on their own dates. |
| **`-latest` aliases are skipped** | Mistral's `-latest` aliases move to newer models, so only fixed IDs are reported. Cohere's bare `command` ID is skipped too, because the word is common in code. |
| **SDK calls are linked to spec operations by name** | `client.chat.completions.create` is linked to `POST /chat/completions` because the names match, as they do in generated SDKs (OpenAI, Anthropic, Stripe and most others). A method whose name differs from its path, such as `images.generate` for `/images/generations`, isn't linked; `--code` says how many calls it linked. |
| **Request fields are read from literals** | `create(model=..., functions=[...])`, `json={...}` and `JSON.stringify({...})` say which fields a call sends. A request built elsewhere, `**kwargs` or a spread is reported as "may send it". Fields in Java calls aren't read yet. |
| **Six recipes, Python only** | `migrate` fixes OpenAI 0.x to 1.x, retired model IDs, LangChain 1.0 imports, Pinecone v3, Slack's file upload and huggingface_hub's repo settings. JavaScript/TypeScript and Java rewrites come in Phase 8. Anything a recipe can't decide safely is listed under "To check by hand" |
| **Verification runs pytest, in Docker** | `--verify` needs pytest tests and Docker; `--sandbox local` runs them on this machine instead, where they can reach the network. A change is only as checked as the tests that run it: a test that mocks the API with a plain dict can pass even when real 1.x responses wouldn't, which is what `--mock` is for |
| **AI fixes are narrow on purpose** | One function per file per run, Python only, never for model retirements (choosing the next model is yours), and only kept when passing tests ran the change |
| **The knowledge base is curated** | 153 entries from 19 providers, checked by hand on 13 December 2026. A provider notice that isn't in it isn't reported; `--kb` adds your own. |

---

## 🗺️ Roadmap

Ten phases from 13 December 2026 to 31 January 2027. Full deliverables, exit
criteria and targets are in **[ROADMAP.md](https://github.com/Deprecify-Labs/deprecify/blob/main/ROADMAP.md)**.

```mermaid
gantt
    title Deprecify roadmap to 31 January 2027
    dateFormat YYYY-MM-DD
    axisFormat %d %b

    section Foundation
    v0.1 scanner shipped               :milestone, m0, 2026-12-13, 0d
    P1 Production-grade scanner, v0.2  :done, p1, 2026-12-13, 5d
    P2 Knowledge base and check, v0.3  :active, p2, 2026-12-13, 10d

    section Detection
    P3 OpenAPI spec diff, v0.4         :done, p3, 2026-12-14, 1d
    P4 Dashboard, spec changes to code :done, p4, 2026-12-14, 1d

    section Migration
    P5 Migration engine and recipes    :done, p5, 2026-12-14, 1d
    P6 Verification and LLM fallback   :done, p6, 2026-12-15, 1d
    P7 AI assistants, Action, PRs, v0.6 :done, p7, 2026-12-15, 1d

    section Reach
    P8 JS/TS and Java checks, v0.7     :done, p8, 2026-12-15, 1d
    P9 Provider side and agent checks  :active, p9, 2026-12-15, 1d
    P10 Launch                         :p10, 2027-01-27, 5d
```

---

## 📂 Repository structure

```text
src/deprecify/                 Every Python module is at most 100 lines (a test checks)
  models.py                    ScanReport, ApiUsage, Dependency, CallSite
  cli/                         Typer app: one file per command, plus shared options
  output/                      Text, Markdown, JSON and SARIF renderers
  known_apis/                  108 providers: model.py, one file per category, matching
  deprecations/                check(), loader, validation, matching, deadlines
  openapi/                     diff(): load specs, resolve $ref, compare from a client's side
  links/                       link(): which calls each spec change reaches, and the fields they send
  migrate/                     migrate(): the engine, manifests, and recipes/ (Python with LibCST;
                               openai_node/ and aws_s3/ edit tree-sitter's tree: treeedits.py)
  verify/                      verify(): copy, install, run the tests before and after, label each change;
                               one toolchain each for Python, Node and Java (Maven, Gradle)
  ai/                          AI fixes: the model, limits, keys, the prompt, splicing the reply in
  mock/                        A mock API from an OpenAPI spec, standard library only: answers, checks
                               required fields, logs requests
  agentcheck/                  agent-check: tasks, docs, agents (Claude, recorded), runs, scoring
  kit/                         Migration kits: loading, the rename recipe, drafts from two specs, the workflow
  assistants/                  The MCP server, its tools, and setup for each AI assistant
  textfile.py                  Read and write files in their own encoding (UTF-8, UTF-16)
  ui/                          deprecify ui: the server, its token check, and the page in static/
  dates.py                     Dates written in prose, shared by diff and the watcher
    data/*.toml                153 knowledge-base entries, one file per provider
  scanner/
    core.py, files.py          scan(): walk the repo, read each file once, call hooks
    dependencies.py            Attach declared and locked versions to what was found
    python/                    stdlib ast visitor, built in 7 layers
    javascript/                tree-sitter visitor for JS/TS, built in 12 layers
    java/                      tree-sitter visitor for Java, built in 10 layers
    manifests/                 PyPI, npm and Maven/Gradle manifests and lockfiles
tests/
  test_python_scanner.py      Python imports, scopes, clients, references, raw HTTP
  test_javascript_scanner.py  ES modules, CommonJS, classes, TypeScript types, raw HTTP
  test_java_scanner.py        Imports, typed names, builders, lambdas, raw HTTP
  test_manifests.py           All 16 manifest and lockfile formats
  test_scan_and_cli.py        End-to-end scans (including a mixed-language repo), CLI, JSON
  test_knowledge_base.py      Every entry's examples, safe code and model IDs, run for real
  test_check.py               Matching rules, deadlines, entry validation, check CLI and SARIF
  test_reports_versions_configs.py  HTML reports, pinned versions, model IDs in config files
  test_changelog_watch.py     Facts from a page, what counts as news, a full offline run
  test_openapi_diff.py        Every diff rule on small specs, loading, the diff command
  test_spec_links.py          Linking calls to operations, fields sent, diff --code
  test_recipes.py             Every recipe against its fixtures, and a migrated app run on openai 1.x
  test_migrate.py             The engine, manifests, model replacements and the migrate command
  test_verify.py              Verification with a fake sandbox: labels, blame, coverage, the sandboxes
  test_ai.py                  The prompt, splicing, limits, the model wrapper, keys and the proposer
  test_mock_and_options.py    The mock server, --mock, --allow-llm, the dashboard's key setting
  test_verify_docker.py       --verify for real in Docker (opt in: DEPRECIFY_DOCKER_TESTS=1)
  recipes/                    Fixtures: a small repository before and after each recipe
  test_dashboard.py           The dashboard's data, token, host and file checks, the real server
  test_registry_and_layout.py Registry consistency and the 100-line rule
  test_assistants.py          The MCP server over stdio, its tools, setup files, PR text, the Action's scripts
  test_agentcheck.py          Tasks, docs, Claude's loop (fake client), the mock's checks, scoring, reports;
                              recorded programs in Docker (opt in)
  test_kit.py                 Drafting, loading and checking kits, renames, check and migrate with --kit
.github/
  workflows/ci.yml       Every pre-commit hook, a history secret scan, tests on 3.12 and 3.14, the Action on a fixture
  workflows/release.yml  Tag-triggered build and PyPI publish (trusted publishing)
  workflows/watch-changelogs.yml  Daily: compare providers' deprecation pages, open a PR
  ISSUE_TEMPLATE/        Bug report and API request forms
tools/changelog_watch/   Read deprecation pages, keep their facts, report what's new
watch/facts/             Dates, model IDs and API paths last seen on each page
benchmarks/
  corpus.toml            57 repositories pinned to exact commits
  run.py, review.py      Fetch, scan and build review sheets (code is parsed, never run)
  RESULTS.md, review/    Precision and recall, with every reviewed row
  openapi_history.py     deprecify diff on four pinned changes to OpenAI's published spec
  spec_links.py          Calls in four pinned repos linked to OpenAI's and Stripe's specs
  migrate_real.py        scrapeghost migrated from openai 0.x to 1.x, its tests run before and after
action.yml, action/        The GitHub Action: check (SARIF, summary, comment) and migrate (pull requests)
Dockerfile               The dashboard for a team server (password required)
ROADMAP.md               Ten-phase plan to 31 January 2027
CONTRIBUTING.md          Setup, adding an API, pre-PR checks
SECURITY.md              Private vulnerability reporting
LICENSE, NOTICE          Apache 2.0
```

---

## 🧪 Development and testing

```bash
git clone https://github.com/Deprecify-Labs/deprecify.git
cd deprecify
uv sync
uv run pytest
```

The suite has 479 tests (and 8 you opt into, with Docker or Node.js): the scanners, the manifests, every knowledge-base entry
run against real code, the spec diff and its links to code, the dashboard (including
a real server started and timed), the CLI and its formats, and a check that no Python
module in `src/` grows past 100 lines.

Optional pre-commit hooks. On commit: file hygiene, YAML/TOML/JSON checks, `uv.lock`
in sync with `pyproject.toml`, Ruff lint and format, spelling (codespell) and secret
scanning (gitleaks). On push: the test suite.

```bash
uv tool install pre-commit
pre-commit install            # installs the commit and push hooks
pre-commit run --all-files    # run every hook on every file
```

### Quality gates

Every push to `main` and every pull request runs two jobs. A newer push to the
same pull request cancels the older run.

| Job | Gate | Command |
|---|---|---|
| `pre-commit` | Every commit hook on every file: whitespace and line endings; YAML/TOML/JSON; merge markers, large files and private keys; `uv.lock` in sync; Ruff lint (pycodestyle, pyflakes, isort, bugbear, pyupgrade, simplify) and format; spelling | `uvx pre-commit run --all-files` |
| `pre-commit` | Secrets anywhere in the git history (the commit hook only sees staged changes) | `uvx pre-commit run gitleaks-history --hook-stage manual --all-files` |
| `test (3.12)`, `test (3.14)` | Locked install, then the test suite on the oldest and newest supported Python, with coverage uploaded to Codecov | `uv sync --locked`, `uv run pytest -q --cov` |

Deprecify supports Python 3.12 and later. The tests run on the two ends of that
range, 3.12 and 3.14, because the Python scanner parses code with the running
interpreter's `ast`, and differences between versions show up at the ends. CI
pins uv to the version the `uv-lock` hook uses, so the lockfile is checked the
same way everywhere. The workflow runs with read-only repository
permissions. Pushing a `v*` tag
runs the same checks, confirms the tag matches the package version, builds the
package and publishes it to PyPI through trusted publishing, with no stored token.

---

## 🤝 Contributing

The most useful contribution right now is telling us **which API change broke
your code**. [Open an API request](https://github.com/Deprecify-Labs/deprecify/issues/new?template=api_request.yml)
with a link to the changelog.

```bash
git checkout -b feature/my-change
uv run ruff check . && uv run ruff format . && uv run pytest
```

See [`CONTRIBUTING.md`](https://github.com/Deprecify-Labs/deprecify/blob/main/CONTRIBUTING.md) · [`SECURITY.md`](https://github.com/Deprecify-Labs/deprecify/blob/main/SECURITY.md)

---

## 📄 License

Apache 2.0. See [`LICENSE`](https://github.com/Deprecify-Labs/deprecify/blob/main/LICENSE) and [`NOTICE`](https://github.com/Deprecify-Labs/deprecify/blob/main/NOTICE).
Copyright 2026 Deprecify Labs.

## 👤 Maintainer

**Shivam Shashank**, founder of Deprecify Labs. 🐙 [@shivamshashank](https://github.com/shivamshashank)

---

<div align="center">

### ⭐ Building in public. Star the repository to follow along.

</div>
