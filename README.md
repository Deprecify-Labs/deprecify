<div align="center">

# 🔄 Deprecify

### Deprecate your API without breaking your customers.

Deprecify finds every place your code depends on an external API, works out
which of those calls a breaking change or deprecation will hit, and (on the
roadmap) rewrites them, **verifies the fix against your tests**, and opens a
pull request that a human merges.

The question it answers is not *"what changed in this API?"*
It is *"which lines of **my** code will break, when, and what's the tested fix?"*

<br />

[![CI](https://img.shields.io/github/actions/workflow/status/Deprecify-Labs/deprecify/ci.yml?branch=main&label=CI&logo=githubactions&style=flat-square)](https://github.com/Deprecify-Labs/deprecify/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-Apache%202.0-blue?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%20%7C%203.13%20%7C%203.14-3776AB?style=flat-square&logo=python&logoColor=white)](pyproject.toml)
[![Status](https://img.shields.io/badge/status-pre--alpha-orange?style=flat-square)](ROADMAP.md)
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

**v0.2 in development** · Python, JavaScript/TypeScript and Java · 108 API providers · 151 tracked deprecations, every one sourced · 16 manifest and lockfile formats · raw HTTP detection · 99% precision on 38 open-source repos · 307 tests · Python 3.12+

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
> **Built today: the scanner and the deprecation check.**
>
> - `deprecify scan` finds which of 108 API providers a **Python,
>   JavaScript/TypeScript or Java** repository uses: every SDK call, every raw HTTP
>   call to a known API, the version declared in your manifests and the version
>   pinned in your lockfile. It is [benchmarked on 38 open-source
>   repositories](benchmarks/RESULTS.md): 99.2% precision, and an estimated 93–99%
>   recall depending on the language.
> - `deprecify check` matches that against a knowledge base of **151 deprecations
>   from 19 providers**: removed SDK APIs, shut-down endpoints, 328 retired AI model
>   IDs and SDKs past end of support. Every entry links to the provider's own
>   announcement, and each finding says how soon it breaks and what replaces it.
>   It writes text, JSON, Markdown or SARIF, and `--fail-on` turns it into a CI gate.
>
> **Planned, not built:** OpenAPI diff, migrations, verification, pull requests,
> the GitHub Action and agent checks, scheduled in [ROADMAP.md](ROADMAP.md).
> Diagrams in this README draw built parts with **solid** lines and planned parts
> with **dashed** lines.

### Status at a glance

| | Capability | Command | Status |
|---|---|---|---|
| 🧩 | Find SDK calls, raw HTTP calls, declared and locked versions | `deprecify scan` | ✅ **Built** (v0.1, improved in v0.2) |
| 🌐 | Python, JavaScript/TypeScript and Java code, PyPI, npm and Maven/Gradle manifests | `deprecify scan` | ✅ **Built** (v0.2) |
| 📚 | Match calls, endpoints and model IDs against 151 sourced deprecations | `deprecify check` | ✅ **Built** (v0.3 in development) |
| 📄 | Text, JSON, Markdown, SARIF and self-contained HTML reports; `--fail-on` exit codes for CI | `deprecify check -f html -o report.html` | ✅ **Built** (v0.3 in development) |
| 🔢 | Say whether a removal breaks your pinned version now or on upgrade | `deprecify check` | ✅ **Built** (v0.3 in development) |
| ⚙️ | Find retired model IDs in `.env`, YAML, TOML, INI and properties files | `deprecify check` | ✅ **Built** (v0.3 in development) |
| 👀 | Watch providers' deprecation pages weekly and open a pull request with what's new | scheduled workflow | ✅ **Built** (v0.3 in development) |
| 🗂️ | List the 108 supported providers, their SDKs, hosts and changelogs | `deprecify apis` | ✅ **Built** (v0.3 in development) |
| 🔍 | Classify breaking changes between two OpenAPI specs | `deprecify diff` | 🔨 Planned (v0.4) |
| 🛠️ | Rewrite affected calls: recipes first, LLM only as a fallback | `deprecify migrate` | 🔨 Planned (v0.5) |
| ✅ | Verify each fix against your tests and a mock of the new API | `deprecify migrate --verify` | 🔨 Planned (v0.5) |
| 📬 | Open a pull request per migration, never auto-merged | GitHub Action | 🔨 Planned (v0.6) |
| 🔌 | Expose all of the above to AI coding assistants | `deprecify mcp` | 🔨 Planned (v0.6) |
| 🟦 | Migrations for JavaScript/TypeScript and Java (checks already work in all three) | `migrate` | 🔨 Planned (v0.7) |
| 🤖 | Score whether AI agents can still integrate an API correctly | `deprecify agent-check` | 🔨 Planned (v0.8) |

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
        MIG["Migration engine<br/><small>recipes first, LLM fallback</small>"]
        VER["Verifier<br/><small>tests + mock API, sandboxed</small>"]
    end

    subgraph OUT["📤 Surfaces"]
        CLI["CLI<br/><small>text, JSON, Markdown, SARIF</small>"]
        PR["Pull request<br/><small>never auto-merged</small>"]
        GHA["GitHub Action<br/><small>SARIF + PR comments</small>"]
        MCP["MCP server<br/><small>AI coding assistants</small>"]
        PROV["Provider reports<br/><small>agent integration checks</small>"]
    end

    REPO --> SCAN --> CLI
    FEEDS -.-> KB
    SPEC -.-> DIFF
    SCAN --> MATCH
    KB --> MATCH
    MATCH --> CLI
    DIFF -.-> MATCH
    MATCH -.-> MIG -.-> VER -.-> PR
    MATCH -.-> GHA
    SCAN -.-> MCP
    DIFF -.-> PROV

    classDef built fill:#d1fae5,stroke:#047857,stroke-width:2px,color:#064e3b
    classDef planned fill:#f3f4f6,stroke:#9ca3af,stroke-width:1px,stroke-dasharray:5 5,color:#374151
    class REPO,SCAN,CLI,KB,MATCH built
    class SPEC,FEEDS,DIFF,MIG,VER,PR,GHA,MCP,PROV planned
```

**Green is built and tested. Grey dashed is planned.** The scanner is the
foundation: every later stage consumes its `ScanReport`. The knowledge base is
curated by hand today, from each provider's own pages; changelog watchers that
propose updates come later in Phase 2.

### The migration lifecycle

How a breaking change becomes a merged fix once the pipeline is complete:

```mermaid
flowchart TB
    A["API ships a change<br/><small>SDK major, removed endpoint, retired model</small>"] --> B["Detect<br/><small>knowledge base or spec diff</small>"]
    B --> C["Locate<br/><small>scanner finds affected call sites</small>"]
    C --> D{"Recipe exists?"}
    D -->|"yes"| E["Deterministic rewrite<br/><small>LibCST, keeps formatting</small>"]
    D -->|"no, and LLM allowed"| F["LLM proposes a patch<br/><small>opt-in, your own key</small>"]
    D -->|"no"| R["Report only<br/><small>file, line, deadline, docs link</small>"]
    E --> G["Verify<br/><small>tests before and after, mock of new API</small>"]
    F --> G
    G -->|"pass"| H["Open pull request<br/><small>plain-English why + changelog link</small>"]
    G -->|"fail"| R
    H --> I["Human reviews and merges"]

    classDef built fill:#d1fae5,stroke:#047857,stroke-width:2px,color:#064e3b
    classDef planned fill:#f3f4f6,stroke:#9ca3af,stroke-dasharray:5 5,color:#374151
    classDef human fill:#fde68a,stroke:#b45309,stroke-width:2px,color:#451a03
    class B,C,R built
    class A,D,E,F,G,H planned
    class I human
```

### Design principles

| Principle | What it means in practice |
|---|---|
| **Read, never run** | The scanner parses source into a syntax tree. It never imports or executes your code. |
| **Skip rather than guess** | A name the scanner can't resolve is left out, not inferred. False positives cost trust faster than misses. |
| **Deterministic first, LLM last** | Known migrations are code transforms with fixture tests. An LLM is an opt-in fallback for what no recipe covers. |
| **Verify before suggesting** | No change is presented as a fix unless the repo's tests pass against it. |
| **A human always merges** | Deprecify opens pull requests. It never pushes to a default branch and never auto-merges. |
| **Every deprecation cites a source** | Knowledge-base entries require a link to the provider's changelog or notice. |
| **Your code stays local** | `scan` and `check` make no network calls: the knowledge base ships inside the package. The planned LLM fallback is off by default and uses your own key. |

---

## 🔬 Low-level design (LLD)

This section documents the code that exists today: about 5,600 lines in 96
Python modules, plus about 2,000 lines of knowledge-base data. Every Python module is at most 100 lines,
which a test enforces, so each file does one job.

### Module map

```mermaid
flowchart TB
    CLI["<b>cli/</b><br/>Typer app, one file per command<br/><small>scan, check, apis, deprecations</small>"]
    OUT["<b>output/</b><br/><small>text, Markdown, JSON, SARIF</small>"]
    CHK["<b>deprecations/</b><br/><small>check(), loader, validation,<br/>pattern and model-ID matching, deadlines</small>"]
    DATA[("<b>deprecations/data/*.toml</b><br/><small>151 entries, each with a source</small>")]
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

`models.py` holds the shared types on purpose: the CLI, the planned GitHub
Action and any hosted service all speak `ScanReport`.

### Data model

```mermaid
classDiagram
    class ScanReport {
        +str root
        +int files_scanned
        +dict languages
        +list~ApiUsage~ apis
        +list~str~ errors
        +to_dict() dict
    }
    class ApiUsage {
        +str provider
        +str package
        +str ecosystem
        +Optional~Dependency~ declared
        +Optional~Dependency~ locked
        +list~CallSite~ call_sites
    }
    class Dependency {
        <<frozen>>
        +str name
        +str specifier
        +str source
        +bool locked
        +str ecosystem
    }
    class CallSite {
        <<frozen>>
        +str file
        +int line
        +str symbol
        +str kind
    }
    class KnownApi {
        <<frozen>>
        +str provider
        +str package
        +str import_name
        +str ecosystem
        +tuple aliases
    }
    ScanReport "1" *-- "many" ApiUsage : apis
    ApiUsage "1" o-- "0..1" Dependency : declared
    ApiUsage "1" o-- "0..1" Dependency : locked
    ApiUsage "1" *-- "many" CallSite : call_sites
    ApiUsage ..> KnownApi : one per provider and ecosystem
```

`CallSite.kind` is `import`, `call`, `reference` (an SDK attribute, constant or
exception, such as `openai.api_key = ...` or `ChatModel.GPT_4O`) or `http` (a raw
HTTP call to a known API URL).

`ecosystem` is `pypi` (Python), `npm` (JavaScript/TypeScript) or `maven` (Java,
through Maven or Gradle). A repository that uses OpenAI from both Python and
TypeScript gets two `ApiUsage` entries, because each SDK has its own versions,
deprecations and migrations. Base URLs live once per provider in `BASE_URLS`,
so raw HTTP calls are found in every language.

### `deprecify scan`, step by step

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer
    participant CLI as cli.scan_command
    participant S as scanner.core.scan
    participant W as files.walk
    participant SRC as python / javascript / java
    participant MF as manifests.read_manifests
    participant REG as known_apis

    Dev->>CLI: deprecify scan . [--format json] [--all] [--exclude tests]
    CLI->>S: scan(path, exclude=...)
    S->>W: walk the tree, pruning SKIP_DIRS and --exclude globs
    W-->>S: sorted source files and manifests
    loop every .py, .js/.ts and .java file
        S->>SRC: parse (ast for Python, tree-sitter otherwise), then visit
        SRC->>REG: match_import / match_npm_import / match_java, match_url
        REG-->>SRC: KnownApi or None
        SRC-->>S: (KnownApi, CallSite) pairs
    end
    Note over S,SRC: Python syntax errors and unreadable files go to report.errors.<br/>tree-sitter recovers from errors, so broken JS/Java still gives results
    S->>MF: read manifests and lockfiles
    MF-->>S: Dependency list (with ecosystem) and errors
    S->>REG: match_package(name, ecosystem)
    Note over S,REG: Lockfile pins attach only to APIs the code uses<br/>or a manifest declares, never to unused transitive packages
    S-->>CLI: ScanReport, APIs sorted by provider and ecosystem
    alt --format json or markdown
        CLI-->>Dev: full JSON report, or a Markdown table
    else default
        CLI-->>Dev: text grouped by API, 5 call sites each unless --all
    end
```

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

```mermaid
flowchart TB
    N["AST node"] --> T{"Node type"}
    T -->|"Import / ImportFrom"| I["match_import(module)"]
    I -->|"known SDK"| B["Bind local name to qualified symbol<br/><small>oa to openai, Charge to stripe.Charge</small>"]
    B --> R1["Record the import as a call site"]
    I -->|"unknown"| X1["Ignore"]
    T -->|"Assign, with, walrus,<br/>annotation, self.x ="| A["Resolve the value or type"]
    A -->|"resolves"| C["Bind target to symbol()<br/><small>client to openai.OpenAI()</small>"]
    A -->|"unknown"| X3["Hide the name<br/><small>it is no longer an SDK object</small>"]
    T -->|"Call"| D["_dotted(func)<br/><small>client.chat.completions.create</small>"]
    D --> E{"Head name bound?"}
    E -->|"yes"| R2["Record CallSite<br/><small>openai.OpenAI().chat.completions.create</small>"]
    E -->|"no"| H{"Known API URL<br/>in the arguments?"}
    H -->|"yes"| R3["Record HTTP call<br/><small>POST https://api.stripe.com/v1/refunds</small>"]
    H -->|"no"| X2["Skip, never guess"]

    classDef rec fill:#d1fae5,stroke:#047857,stroke-width:2px,color:#064e3b
    classDef skip fill:#f3f4f6,stroke:#9ca3af,color:#374151
    class R1,R2,R3,C,B rec
    class X1,X2,X3 skip
```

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

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer or CI
    participant CLI as cli.check_command
    participant KB as deprecations.load
    participant S as scanner.scan
    participant LIT as LiteralFinder
    participant M as deprecations.match
    participant OUT as output

    Dev->>CLI: deprecify check . [--fail-on soon] [-f sarif] [--kb extra.toml]
    CLI->>KB: shipped TOML files plus any --kb files
    KB-->>CLI: validated entries (a bad file stops with its name and entry)
    CLI->>S: scan(path, on_source=LiteralFinder)
    loop every source file, in the same single pass
        S->>LIT: file text: collect quoted model IDs
    end
    S-->>CLI: ScanReport
    CLI->>M: report, entries, model literals, as-of date
    Note over M: SDK symbols, HTTP endpoints, whole SDKs past end of support,<br/>model IDs (only in repositories that use an AI API)
    M-->>CLI: findings, most urgent first
    CLI->>OUT: text, JSON, Markdown or SARIF
    OUT-->>Dev: report, then exit 1 if --fail-on matched
```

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
[`src/deprecify/deprecations/data/`](src/deprecify/deprecations/data). TOML needs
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

### Planned: migration and verification (Phases 5–7)

The sequence the next stages will follow. `deprecify check` exists; the rest is
not built yet.

```mermaid
sequenceDiagram
    autonumber
    participant GHA as GitHub Action
    participant CHK as deprecify check
    participant KB as Knowledge base
    participant MIG as deprecify migrate
    participant SBX as Sandbox
    participant GH as GitHub

    GHA->>CHK: scheduled run or pull request
    CHK->>KB: deprecations for the declared versions
    KB-->>CHK: affected symbols, sunset dates, sources
    CHK->>MIG: affected call sites
    alt a recipe matches
        MIG->>MIG: LibCST rewrite
    else no recipe and --allow-llm
        MIG->>MIG: LLM proposes a patch
    end
    MIG->>SBX: run tests before and after, against a mock of the new API
    SBX-->>MIG: pass or fail
    alt verified
        MIG->>GH: open a pull request with the explanation and changelog link
    else not verified
        MIG-->>GHA: report only, no pull request
    end
```

---

## 🧰 Tech stack

| Layer | Built today | Planned (phase) |
|---|---|---|
| Language | Python 3.12+. Scans Python, JavaScript/TypeScript and Java | Kotlin, Go, C# and Ruby (after 31 January) |
| CLI | [Typer](https://typer.tiangolo.com/): `scan`, `check`, `apis`, `deprecations` | `diff`, `migrate`, `mcp`, `agent-check` commands (3–9) |
| Knowledge base | TOML read with the standard library's `tomllib`; 151 entries, each with a source and tested examples. A weekly workflow watches 45 providers' deprecation pages and opens a pull request with new dates, model IDs and API paths | Provider-submitted entries (9) |
| Code analysis | Standard-library `ast` for Python; [tree-sitter](https://tree-sitter.github.io/) with the JavaScript, TypeScript and Java grammars | [LibCST](https://github.com/Instagram/LibCST) for Python rewrites (5), tree-sitter based rewrites for JS/TS and Java (8) |
| Manifests | `tomllib`, `json`, `configparser`, `xml.etree`, `ast` and a PEP 508 parser: 16 formats across PyPI, npm and Maven/Gradle, including 7 lockfiles | More ecosystems after 31 January |
| API specs | none | OpenAPI 3.0 / 3.1 parsing and diff (3) |
| Verification | none | Container sandbox, mock server generated from OpenAPI (6) |
| LLM fallback | none | Claude API, opt-in, bring your own key (6) |
| Integrations | SARIF 2.1.0 for GitHub code scanning, Markdown for PR comments, `--fail-on` exit codes | GitHub Action, MCP server (7) |
| Packaging | [hatchling](https://hatch.pypa.io/), [uv](https://docs.astral.sh/uv/), release workflow with PyPI trusted publishing | First PyPI release (1) |
| Quality | [Ruff](https://docs.astral.sh/ruff/) lint + format, [pytest](https://pytest.org/), [codespell](https://github.com/codespell-project/codespell), [pre-commit](https://pre-commit.com/) hooks (tests on push), [accuracy benchmark](benchmarks/RESULTS.md) on 38 open-source repos | More independent applications in the benchmark (10) |
| CI | GitHub Actions: every pre-commit hook plus a secret scan of the whole git history, tests on Python 3.12 and 3.14 (the oldest and newest supported), tag-triggered release | Marketplace listing (7) |
| Security | [gitleaks](https://github.com/gitleaks/gitleaks) on every commit and over the whole history in CI, private vulnerability reporting | Sandboxed execution of user tests (6) |
| Docs | Markdown | MkDocs site on deprecify.dev (9) |

Runtime dependencies: **Typer** and **tree-sitter** with its JavaScript,
TypeScript and Java grammars. All ship prebuilt wheels, so nothing is compiled
on install.

---

## ⚡ Quick start

Install from GitHub (a PyPI release is planned for Phase 1):

```bash
uv tool install git+https://github.com/Deprecify-Labs/deprecify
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

### CLI reference

| Command | What it does |
|---|---|
| `deprecify scan [PATH]` | Which API SDKs a repository uses, and where (default: current directory) |
| `deprecify check [PATH]` | Which deprecations affect it, how soon, what replaces them, and the source |
| `deprecify apis [NAME]` | The 108 supported providers: SDK packages, API hosts, changelog pages |
| `deprecify deprecations` | Every deprecation in the knowledge base, most urgent first |
| `deprecify --version` | Show the installed version |

| Option | Commands | What it does |
|---|---|---|
| `--format`, `-f` | all | `text` (default), `json`, `markdown`; `html` for `scan` and `check`; `sarif` for `check` |
| `--json` | `scan`, `check` | Same as `--format json` |
| `--output`, `-o FILE` | all | Write the report to a file instead of printing it |
| `--all` | `scan`, `check` | Show every place instead of the first five |
| `--ecosystem`, `-e` | `scan`, `check`, `apis` | Only `python`, `js` or `java`. Repeatable |
| `--provider`, `-p` | `scan`, `check`, `deprecations` | Only this provider, such as `openai`. Repeatable |
| `--exclude`, `-x GLOB` | `scan`, `check` | Skip matching folders or files, such as `tests` or `*.spec.ts`. Repeatable |
| `--fail-on` | `check` | Exit with code 1 when anything is `overdue`, due within 90 days (`soon`), or at all (`any`) |
| `--as-of DATE` | `check` | Judge deadlines on another day, such as your next release date |
| `--kb PATH` | `check`, `deprecations` | Add your own knowledge-base TOML file or folder |
| `--category`, `-c` | `apis` | Only categories containing this text, such as `payments` |

| Exit code | Meaning |
|---|---|
| `0` | Completed (unreadable files are listed, not fatal) |
| `1` | `check --fail-on` matched at least one finding |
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
[`src/deprecify/known_apis/`](src/deprecify/known_apis). See
[CONTRIBUTING.md](CONTRIBUTING.md), or
[request one](https://github.com/Deprecify-Labs/deprecify/issues/new?template=api_request.yml).

---

## 📚 What `deprecify check` knows

151 entries from 19 providers, checked on 13 December 2026 against each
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
covered yet, go in a TOML file passed with `--kb`. API providers can ship one to
their customers the same way.

---

## 📏 Accuracy

Measured on 38 open-source repositories (20,810 files) pinned to exact commits:
LibreChat, AnythingLLM, pydantic-ai, the OpenAI Agents SDK, Netflix Dispatch, Saleor,
Home Assistant, and the official AWS, Google Cloud, Azure, Stripe, Twilio, OpenAI,
Anthropic and LangChain4j samples.

| | Python | JavaScript / TypeScript | Java |
|---|---|---|---|
| Precision (sampled uses that are real SDK uses) | 99 / 100 | 80 / 80 | 79 / 80 |
| Import recall | 100% | 100% | 100% |
| Recall of uses (estimated) | 92.9% | 99.1% | 97.3% |

The benchmark found 13 problems, now fixed and covered by tests, and led to Java lambda
parameters being followed. Method, confidence
intervals, every reviewed row and the per-repository results:
**[benchmarks/RESULTS.md](benchmarks/RESULTS.md)**. To rerun it:
`uv run python benchmarks/run.py --workdir ~/deprecify-bench`.

`deprecify check` on the same 38 repositories (as of 13 December 2026) found
**347 deprecations affecting 24 of them**, at 11,255 places, in about a minute in all.
In a random sample of 40 places, **39 were real uses** of a retired model or a
deprecated API. The other was a model name inside a Python docstring. Three of the 39 are in
Azure OpenAI configuration, where Azure's own retirement dates apply rather than
OpenAI's. In configuration files it found 17 places, all real settings, such as
`langchain4j.open-ai.chat-model.model-name=gpt-4o-mini` and `MEM0_DEFAULT_LLM_MODEL=gpt-5-mini`.
Details are in [benchmarks/RESULTS.md](benchmarks/RESULTS.md#deprecify-check-on-the-corpus).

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
| **The knowledge base is curated** | 151 entries from 19 providers, checked by hand on 13 December 2026. A provider notice that isn't in it isn't reported; `--kb` adds your own. |

---

## 🗺️ Roadmap

Ten phases from 13 December 2026 to 31 January 2027. Full deliverables, exit
criteria and targets are in **[ROADMAP.md](ROADMAP.md)**.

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
    P3 OpenAPI spec diff, v0.4         :p3, 2026-12-23, 5d
    P4 Link spec changes to code       :p4, 2026-12-28, 5d

    section Migration
    P5 Migration engine and recipes    :p5, 2027-01-02, 5d
    P6 Verification and LLM fallback   :p6, 2027-01-07, 5d
    P7 GitHub Action, PRs, MCP, v0.6   :p7, 2027-01-12, 5d

    section Reach
    P8 JS/TS and Java checks, v0.7     :p8, 2027-01-17, 5d
    P9 Provider side and agent checks  :p9, 2027-01-22, 5d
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
    data/*.toml                151 knowledge-base entries, one file per provider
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
  test_registry_and_layout.py Registry consistency and the 100-line rule
.github/
  workflows/ci.yml       Every pre-commit hook, a history secret scan, tests on Python 3.12 and 3.14
  workflows/release.yml  Tag-triggered build and PyPI publish (trusted publishing)
  workflows/watch-changelogs.yml  Weekly: compare providers' deprecation pages, open a PR
  ISSUE_TEMPLATE/        Bug report and API request forms
tools/changelog_watch/   Read deprecation pages, keep their facts, report what's new
watch/facts/             Dates, model IDs and API paths last seen on each page
benchmarks/
  corpus.toml            38 repositories pinned to exact commits
  run.py, review.py      Fetch, scan and build review sheets (code is parsed, never run)
  RESULTS.md, review/    Precision and recall, with every reviewed row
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

The suite has 307 tests: the scanners, the manifests, every knowledge-base entry
run against real code, the CLI and its formats, and a check that no Python module
in `src/` grows past 100 lines.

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
| `test (3.12)`, `test (3.14)` | Locked install, then the test suite on the oldest and newest supported Python | `uv sync --locked`, `uv run pytest -q` |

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

See [`CONTRIBUTING.md`](CONTRIBUTING.md) · [`SECURITY.md`](SECURITY.md)

---

## 📄 License

Apache 2.0. See [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE).
Copyright 2026 Deprecify Labs.

## 👤 Maintainer

**Shivam Shashank**, founder of Deprecify Labs. 🐙 [@shivamshashank](https://github.com/shivamshashank)

---

<div align="center">

### ⭐ Building in public. Star the repository to follow along.

</div>
