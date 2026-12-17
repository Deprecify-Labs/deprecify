# 🗺️ Deprecify roadmap: 13 December 2026 → 31 January 2027

Ten phases of about five days each. The goal for 31 January: **Deprecify finds deprecated API usage in Python, JavaScript/TypeScript and Java repos, opens verified migration pull requests through a GitHub Action, and has real users and design partners to show for it.** That's also the evidence a strong accelerator application needs.

> This plan is aggressive by design: it fits everything we want into seven weeks. If a phase slips, cut scope inside the phase and keep the dates. Phases 1, 2, 5, 6, 7 and 10, and the local dashboard in Phase 4, make up the core and must not be dropped. Phases 3, 8 and 9, and the spec-linking half of Phase 4, can shrink if needed.

---

## 🧭 Product strategy

| | **Now: free and self-hosted** (until 31 January) | **Later: hosted plans** (after 31 January) |
|---|---|---|
| Where it runs | The user's laptop, server or CI | No hosted product is available yet |
| How it gets the code | Reads the folder in place. Code never leaves the machine | The user installs our GitHub App on chosen repos. Temporary clones, deleted after each job |
| Interface | CLI, plus `deprecify ui`: a local dashboard on `127.0.0.1` | Web dashboard, accounts, organisation view, automatic PRs |
| AI fixes | Bring your own key: the user's Anthropic key and bill. Optional; everything else works without it | Not decided; hosted AI is not available |
| Website | Static site deployed on Cloudflare Pages at `deprecify.pages.dev`; custom domain not configured | Hosted application and sign-in are future research |
| Price | CLI is free and open source under Apache 2.0 | No hosted plans or prices are published |
| Running cost to us | Not measured here | Not estimated until a hosted product is validated |

**Why self-hosted first:**
- It costs nothing to run.
- No customer security review stands in the way, because code never leaves their machine.
- It gives a direct route to installs, stars and user conversations before the accelerator deadline.

## Current status (16 December 2026)

This dated status supersedes the older snapshot and website tasks below where they conflict.

- **Website:** live at [deprecify.pages.dev](https://deprecify.pages.dev), deployed through Cloudflare Pages Git integration. The website is now on `main`; switch Cloudflare's production branch from `docs/readme-status` to `main`. Routes for the home page, docs, API providers, pricing and security were smoke-checked; `/docs` also survived a direct reload.
- **Website build:** `website/`, `npm run build`, `dist`, Node.js 22. The old GitHub Pages workflow and root `404.html` fallback were removed. Cloudflare Pages serves the React Router app from `index.html`.
- **Domain:** `deprecify.dev` has not been connected or verified. The Cloudflare-assigned `pages.dev` hostname is the public URL for now.
- **Pricing:** only the free open-source CLI is offered. Hosted service, prices and waitlist are not available; do not imply otherwise.
- **Package:** the PyPI release remains an open launch gate; the site documents source installation until publication.
- **Next work:** merge/maintain the website branch deliberately, finish package and Action release gates, refresh the full roadmap against the shipped code, and get user evidence before claiming traction.

---

## 📍 Product status snapshot (16 December 2026)

| Area | State |
|---|---|
| Scanner (`deprecify scan`) | ✅ Works for **Python, JavaScript/TypeScript and Java**. Follows imports, aliases, client variables, `self.` / `this.` attributes, type annotations, declared Java types and scopes. 108 API providers (241 SDK packages), raw HTTP calls in all three languages, 16 manifest and lockfile formats (PyPI, npm, Maven/Gradle). `--exclude`, `--ecosystem`, `--provider` filters; text, JSON and Markdown output |
| Tests and CI | ✅ 531 tests (522 run by default; 9 opt-in Docker and Node tests). Accuracy results and scope are documented in [benchmarks/RESULTS.md](benchmarks/RESULTS.md); the README currently reports 99.1% precision (337/340 sampled uses) across a 57-repository corpus. Recheck these figures against the benchmark before a v1 announcement. |
| Repo hygiene | ✅ Apache 2.0, NOTICE, CONTRIBUTING, SECURITY, issue templates, pre-commit with gitleaks |
| Breaking-change detection | ✅ `deprecify check` with 151 sourced deprecations from 19 providers (328 retired model IDs), text/JSON/Markdown/SARIF output and `--fail-on`. ✅ `deprecify diff` for OpenAPI specs, with `--code` to find the lines each change reaches |
| Migrations, verification, PRs | ✅ `deprecify migrate` with eight recipes, `--verify` with the project's own tests in a container, opt-in AI fixes, and a GitHub Action that opens reviewable pull requests. |
| Distribution | ✅ On PyPI as `deprecify` (0.9.0, a public beta, 16 December 2026), local dashboard, GitHub Action (`@v0.9.0`), docs and website. ❌ Not yet on the GitHub Marketplace. |
| Users and traction | ❌ None yet |

**Phase 2 started early (13 December):** the knowledge base, `deprecify check`, HTML report and website are built; the website is now live on Cloudflare Pages. PyPI release and changelog automation remain separate work. The scanner, registry and CLI are packages with one job per file and no Python module over 100 lines, verified to give byte-identical scan results on the original 38-repository benchmark.

**Scanner gaps found in v0.1 are fixed** (Phase 1, 13 December): clients on `self`, annotated and `with` bindings, scopes and reassignment, namespace packages, the 10-SDK registry and missing lockfile support. **JavaScript/TypeScript and Java scanning moved forward from Phase 8 into Phase 1.** The [accuracy benchmark](benchmarks/RESULTS.md) is done. Java lambda parameters are now followed. Still open, and the main recall gaps it found: untyped parameters, factory functions, and clients shared across files.

---

## 🎯 Targets for 31 January

| Metric | Target |
|---|---|
| Released version | v0.8 on PyPI, plus a GitHub Action on the Marketplace |
| Languages | Python (full); JavaScript/TypeScript and Java (scan + check, first migration recipes) |
| APIs with deprecation data | 15+ |
| Verified migration recipes | 10+ |
| Migration PRs merged into real open-source repos | 10+ |
| Developer conversations | 30+ |
| API-provider conversations | 10+, with 3 design partners and 1+ signed letter of intent |
| GitHub stars | 250+ |
| Weekly active repos (Action installs or CLI telemetry opt-in) | 25+ |
| Hosted-product waitlist | No waitlist is open; validate demand through interviews first |

---

## Phase 1: Production-grade scanner (13 to 17 Dec) → v0.2 · ✅ built, release pending

**Goal:** the scanner is accurate enough to run against real codebases without embarrassment.

- [x] Follow `self.x = Client()` attributes, annotated assignments, `with` / `async with ... as x`, and walrus assignments
- [x] Track names per function and class scope; forget a name when it's reassigned
- [x] Match namespace packages exactly (`google.genai` must not claim `google.auth`)
- [x] Add SDKs: Anthropic, boto3 / AWS, Google Cloud, Azure, Resend, Plaid, PayPal, HubSpot, Salesforce, Pinecone, LangChain, Hugging Face
- [x] Read more manifests: `uv.lock`, `poetry.lock`, `Pipfile`, `setup.cfg`, `setup.py` (static only), and resolve locked versions
- [x] Find raw HTTP calls (`requests`, `httpx`, `aiohttp`) to known API base URLs
- [x] **JavaScript/TypeScript scanner** (tree-sitter; `.js .jsx .mjs .cjs .ts .tsx .mts .cts`): ES imports, `require`, dynamic `import()`, `import x = require()`, re-exports, clients in variables, class fields and `this.x`, constructor parameter properties, type annotations, `fetch` / `axios` raw HTTP
- [x] **Java scanner** (tree-sitter): imports and static imports, typed fields, parameters and locals, `var`, records, lambdas, try-with-resources, builder chains, fully qualified names, constants and exceptions, `URI.create` / `RestTemplate` / `WebClient` raw HTTP
- [x] npm and Maven coordinates for every provider that ships an SDK there, with base URLs shared across languages; the end-of-support AWS SDK for JavaScript v2 and AWS SDK for Java 1.x tracked separately
- [x] Manifests and lockfiles: `package.json`, `package-lock.json`, `yarn.lock`, `pnpm-lock.yaml`, `pom.xml` (with `${properties}` and BOMs), `build.gradle(.kts)`, Gradle version catalogs and `gradle.lockfile`. Build scripts are read as text, never run
- [x] Smoke test on 3,800 real JavaScript files (28 MB): no errors, about 6 seconds
- [x] **Accuracy benchmark** ([results](benchmarks/RESULTS.md)): 38 repositories, 20,810 files, pinned commits. Precision 99.2% (258 of 260 sampled uses), import recall 100%, estimated recall of uses 92.9% Python, 99.1% JS/TS, 97.3% Java (after following Java lambdas). It found 13 problems, all fixed with tests. 38 repositories rather than 50; more independent applications to be added in Phase 10
- [x] Fix the stale local `.venv` and pin pre-commit's ruff to the version in `uv.lock`
- [x] Release workflow with PyPI trusted publishing (`.github/workflows/release.yml`)
- [x] Registry grown from 38 to **108 providers** (241 SDK packages) in nine category files, each provider with its API hosts and, for 45, the page where it announces deprecations; `deprecify apis` lists them
- [x] Code restructured into packages (`scanner/python`, `scanner/javascript`, `scanner/java`, `scanner/manifests`, `known_apis`, `cli`, `output`), no module over 100 lines, with identical results on the benchmark
- [x] Published to PyPI with trusted publishing: **0.9.0**, a public beta, on 16 December 2026 (`pipx install deprecify`). The version skipped 0.2–0.8: see [V1_CHECKLIST.md](V1_CHECKLIST.md)

**Done when:** `pipx install deprecify` works, and precision is ≥ 95% in each language on the benchmark (met: 99%, 100% and 98.8%).
**Business:** set up a simple CRM (a spreadsheet is fine). Book 10 developer interviews about the last API change that broke their code.

---

## Phase 2: Deprecation knowledge base, `deprecify check` and landing page (13 to 22 Dec) → v0.3 · 🔨 in progress

**Goal:** tell a developer *which of their calls will break, when, and what to do*, and give people a place to find Deprecify.

- [x] **Website:** React site with install guidance, terminal demo, workflow, provider coverage, security, pricing FAQ and original graphics; deployed on Cloudflare Pages at `deprecify.pages.dev`. The custom domain is not configured.
- [x] `deprecify scan -f html` and `deprecify check -f html -o report.html`: one self-contained HTML report (inline styles, no scripts, light and dark), no server. Its design becomes the local dashboard's design

- [x] Data format: `src/deprecify/deprecations/data/<provider>.toml` (TOML instead of YAML: no extra dependency, real dates). Each entry holds symbol patterns per language, HTTP endpoints, model IDs or whole SDKs, announced and sunset dates, replacement, kind and a **required source URL**, plus `examples` and `safe` code that the tests run through the real scanner
- [x] First providers' data: **151 entries from 19 providers**, checked against each provider's own pages on 13 December 2026. OpenAI SDK 0.x → 1.x and Node v3 → v4, the Assistants API, 328 retired model IDs (OpenAI, Anthropic, Google, Mistral, Groq, Cohere), AWS SDK end of support, Slack `files.upload`, LangChain 1.0, HubSpot OAuth v1 and others. Stripe API *versions* aren't in yet: they need version-aware matching
- [x] `deprecify check`: match scan results against the knowledge base and group by deadline (overdue, ≤ 30 days, ≤ 90 days, later, no date), `--as-of` to judge another day, `--kb` for your own entries
- [x] Output formats: text, JSON, SARIF 2.1.0 (for GitHub code scanning) and Markdown
- [x] Exit codes for CI: `--fail-on overdue|soon|any`
- [x] Benchmark: `check` on the 38-repository corpus found 344 deprecations in 24 repositories; 39 of 40 sampled places were real uses
- [x] Version-aware matching: entries carry `removed_in` and `versions`; with a lockfile or exact pin, a finding says whether the code fails now or on upgrade, and entries for other versions are skipped
- [ ] Track API versions (Stripe, Google Ads), which code selects at runtime rather than through the SDK version
- [x] Model IDs in `.env`, YAML, TOML, INI and properties files (JSON left out: in repositories it is mostly data). On the benchmark: 17 places, all real settings
- [x] Changelog watcher (`tools/changelog_watch`, weekly workflow): reads 45 providers' deprecation pages, keeps only facts (dates, model IDs, API paths) in `watch/facts/`, and opens a pull request when there are new IDs, paths or dates to come. Human-reviewed, never auto-merged. 8 pages load with JavaScript and are listed for a manual check
- [x] Contribution guide for adding deprecation data

**Done when:** `deprecify check` on a real repo using an old OpenAI SDK lists every affected call with its sunset date and a source link. (Met on 13 December for the check itself; the landing page and HTML report remain.)
**Business:** write the first public post, "Every AI model retirement in 2026 and what broke". Run the developer interviews.

---

## Phase 3: OpenAPI spec diff (14 to 27 Dec) → v0.4 · ✅ built

**Goal:** detect breaking changes straight from an API's spec, not only from curated data.

- [x] `deprecify diff old.yaml new.yaml` for OpenAPI 3.0 / 3.1 (local files or https URLs, JSON or YAML), with local `$ref` resolution and cycle protection
- [x] Classify changes as **breaking**, **deprecation** or **safe**, from a client's side: removed path or method, removed property (request or response), type change, new required parameter or property, narrowed enum, removed `oneOf`/`anyOf` variant, changed auth or removed security scheme, success response or media type removed. Path-parameter renames and `enum`→`const` rewrites aren't changes
- [x] Read `deprecated: true` and the removal date from `x-sunset`-style extensions, declared `Sunset` headers or the description's prose
- [x] Checked against real spec history (`benchmarks/openapi_history.py`): four pinned commits of OpenAI's published spec, including the Evals deprecation and the Local Shell removal
- [x] Text, JSON and Markdown changelog output; `--fail-on breaking|deprecation` for CI
- [ ] External `$ref` files (`other.yaml#/...`), Swagger 2.0, and webhooks/callbacks are not compared yet

**Done when:** a diff of two real versions of a public API spec matches its published changelog. (Met: the Evals deprecation diff gives 12 operations dated 30 November 2026, as OpenAI's deprecations page says.)
**Business (holiday week, lighter):** make a list of 50 API-first companies that have announced deprecations in the past year. Draft cold outreach.

---

## Phase 4: Local dashboard and spec-to-code links (28 Dec to 1 Jan) → v0.4.1 · ✅ built

**Goal:** give users a page to look at on their own machine, and answer "does this spec change break *my* code?"

**Local dashboard (core, do first):**

- [x] `deprecify ui [PATH]`: starts a server on `http://127.0.0.1:8787` (or the next free port), opens the browser, and scans in the background so the page appears at once. Installing never starts a server; only this command does
- [x] Shipped as an optional extra, `pip install "deprecify[ui]"`: the server returns the same JSON as `scan --json` and `check --json`, and the page is plain HTML, CSS and JavaScript bundled in the package, with no build step, so neither users nor contributors need Node. Built on Starlette and uvicorn rather than FastAPI: FastAPI now pulls in an OpenTelemetry library, and "no telemetry" is easier to show with none installed
- [x] Screens: Overview (counts, APIs by risk), API detail (each deprecation and every place, with the code around it), Deadlines (a timeline with today marked), Settings (folders to ignore, applied with a rescan)
- [ ] Settings: the optional AI key. Deferred to Phase 6, where something uses it; the page says so
- [ ] Same look and branding as the landing page. The dashboard uses the HTML reports' palette until the landing page exists
- [x] Security: listens on `127.0.0.1` only; a new random token each run, in the URL's `#` part and sent as an `Authorization` header (never a cookie); other host names refused (DNS rebinding); a strict Content Security Policy; code shown only around reported places, and only the matching line of settings files; no telemetry. `--host` for team servers requires a password of 12+ characters (`DEPRECIFY_UI_PASSWORD`)
- [x] Docker image for running the dashboard on a team server: the `Dockerfile` (locked dependencies, non-root user, read-only repository mount, password required) builds and serves a mounted repository. Publishing it to a registry is left for the first release

**Spec-to-code links (can shrink):**

- [x] Map SDK methods to HTTP operations (e.g. `stripe.Customer.create` → `POST /v1/customers`) by the names generated SDKs share with their paths, for every provider rather than a hand-made table. Checked on four pinned repositories against OpenAI's and Stripe's published specs (`benchmarks/spec_links.py`)
- [x] Map raw HTTP calls (from Phase 1) to OpenAPI operations by method and path template, after the spec's server path
- [x] Report the call sites hit by each breaking change, as `deprecify diff old new --code .` rather than `check --spec`: a diff already knows what changed, so the code is one more input to it. `--fail-on` then counts only changes that reach your code
- [x] Field-level detection for request bodies built as literals (`json={...}`, keyword arguments, object literals, `JSON.stringify({...})`), in Python and JavaScript/TypeScript: a removed field points at the calls that send it, a newly required one at those that don't. Java calls are linked but their fields aren't read

**Done when:** `deprecify ui` opens a working dashboard on macOS and Linux in under 10 seconds, and, given a spec diff that removes a field, Deprecify points to the exact line that sends it. (Met: a test starts the real server and needs its data within 10 seconds, and runs in CI on Linux; on macOS the page is up at once and a 1,100-file repository's scan takes 3.5 to 5 seconds. A removed field points to the lines that send it in Python and JavaScript, in `tests/test_spec_links.py`.)

---

## Phase 5: Migration engine and first recipes (2 to 6 Jan) → v0.5 · ✅ built

**Goal:** fix the code, not just flag it.

- [x] Codemod engine on **LibCST** so rewrites keep formatting and comments. Imports and aliases are followed through LibCST's qualified names
- [x] Recipe format: the knowledge-base entries it fixes (which, through `check`, say which files to look at), LibCST transformers, and fixtures: a small repository before and after, plus the notes it should leave (`tests/recipes/`)
- [x] `deprecify migrate` shows a unified diff by default; `--apply` writes the changes, skipping any file edited since it was read; `--recipe` and `--list`
- [ ] 10 recipes. Six are built, each fixing what its knowledge-base entry's source says:
  - [x] OpenAI SDK 0.x → 1.x (module calls → client calls, response access, errors, test mocks and fake responses, the requirement)
  - [x] Retired AI model names → their documented replacements, only where the provider names exactly one. The knowledge base gained `replacements` tables (125 mappings, each checked against the notice's own text, chains followed). Embedding, image, audio and video models, and completions-only models, are left out on purpose
  - [x] LangChain 1.0 imports → `langchain_classic`; Pinecone v3 client; Slack `files_upload_v2`; huggingface_hub `update_repo_settings`
  - [ ] Stripe and Twilio: the knowledge base has one Stripe entry (the Sources API, which needs a data migration rather than a code change) and no Twilio entries. Recipes wait for sourced entries
- [x] Every recipe ships with fixture tests, and CI runs all of them. The migrated OpenAI fixture's own tests run against the real openai 1.x SDK, with no API key

**Done when:** `deprecify migrate` upgrades a real open-source project from OpenAI SDK 0.x to 1.x and its tests pass. (Met: jamesturk/scrapeghost at its last commit on 0.x. All 37 of its tests pass on openai 0.27.10 before, and all 37 on openai 1.109.1 after, with no edits by hand and no API key. Its maintainer had migrated it by hand and needed six commits of fixes. Reproduce with `benchmarks/migrate_real.py`.)
**Business:** send the first 20 outreach emails to API companies (pitch: "see which customers will break, and ship them the fix").

---

## Phase 6: Verification and LLM fallback (7 to 11 Jan) → v0.5.1 · ✅ built

**Goal:** never suggest a change we haven't checked.

- [x] Detect and run the repo's tests (pytest first) before and after a migration, inside a sandbox: a Docker container with the pinned uv image, read-only, no added privileges, a non-root user, no host environment, and no network for the tests. Secrets files aren't copied in. `--sandbox local` runs on this machine instead, and says the tests can reach the network
- [x] Mock server generated from an OpenAPI spec, so verification doesn't need real API keys: `--mock openai=spec.yaml` (OpenAI and Anthropic). The real openai 1.x SDK parses its answers to OpenAI's published spec. Standard library only, so it runs in the container as it is. Checked with `deprecify migrate --verify --mock` against OpenAI's published spec, in Docker, on two projects whose tests call the API with nothing mocked in the test: one that reads the response where it calls the API is *verified*; one that passes it to a helper reading it as a dict is *breaks tests*, nothing is kept, and the command exits 1
- [x] LLM fallback for calls no recipe covers: Claude (`claude-opus-5-5`) rewrites the function around a finding, and **only fixes that pass verification are kept**. Off by default (`--verify --allow-llm`). Model retirements are left out: the next model is the user's choice
- [x] **Bring your own key:** `ant auth login`, `ANTHROPIC_API_KEY`, or a key saved in the operating system's keychain (`deprecify key set`, or the dashboard's Settings page). Never written to the repo, never sent to Deprecify, never printed
- [x] Show the cost before each AI fix and support spending caps. The figure shown is the most it can cost (about $0.41 for a typical function: the longest possible reply at the dearest fallback rates); the actual cost is recorded. $2 per run and $20 per month by default
- [x] The free version stays fully useful without a key: scan, check, recipe fixes and verification need no AI
- [x] Confidence label on every change: *verified* (nothing newly fails, and passing tests ran every changed function), *needs review*, or *breaks tests* (not applied). AI fixes are labelled on their own line
- [x] Clear report of what was changed, verified, skipped and why
- [ ] A real AI fix, end to end. The path is tested with a fake model (a good fix applied, one that broke a test not applied); no call to Anthropic's API has been made yet, by choice, until a key or `ant auth login` is set up

**Done when:** a migration on a repo with tests reports pass/fail truthfully, and a broken patch is never presented as verified. (Met, in Docker on small projects built for it: a migration whose 1.x response breaks a helper that reads it as a dict is labelled *breaks tests* and nothing is kept; with two recipes, only the one that broke a test is left out; a change no test runs is *needs review*. A change that only failing tests ran counts as not run, and when no test passes nothing is verified. `tests/test_verify_docker.py` repeats the first, plus a good migration; set DEPRECIFY_DOCKER_TESTS=1 to run it.)
---

## Phase 7: AI assistants, GitHub Action and migration PRs (12 to 16 Jan) → v0.6

**Goal:** Deprecify works where developers and their AI assistants already work.

**AI assistants (core, do first): how developers find Deprecify**

- [x] MCP server (`deprecify mcp`, over stdio, the `deprecify[mcp]` extra on the official MCP Python SDK). Tested with the SDK's own client in the test suite, and in Claude Code 2.1.345: `claude mcp list` reports it connected
- [x] Tools shaped for agents: `is_retired` (a model ID, SDK call or endpoint: the deadline, the replacement and the provider's notice), `check_code` (the repository or one file), `list_recipes`, `plan_migration` (diffs, nothing written) and `apply_migration` (writes; with `verify`, runs the project's tests before and after in Docker and applies only what broke none). Read-only tools say so in their MCP annotations
- [ ] One-line setup for each client, tested in each. `deprecify assistants` prints the setup for Claude Code (`claude mcp add`), Codex (`codex mcp add` or a `config.toml` table), Cursor (an "Add to Cursor" link) and Antigravity (`mcp_config.json`), and `--write` adds it to the project, merging with what is there. Tested in Claude Code only: Codex and Cursor aren't installed here, and Antigravity is a GUI. Directory listing text is ready in the launch materials; the listings need the PyPI release first
- [x] Instruction snippets for CLAUDE.md, AGENTS.md, Cursor rules and Antigravity rules, written by `deprecify assistants --write`: "before adding or changing a model ID or SDK call, ask `is_retired`"

**GitHub (then):**

- [x] The Action, in this repository (`action.yml` at the root): `mode: check` uploads SARIF, writes a job summary and keeps one pull request comment up to date; `fail-on` fails the job. Run it on a schedule with the workflow's own `on: schedule`. Its scripts run end to end in the test suite with a stand-in `gh`, and CI runs the Action on a fixture
- [x] Migration mode: `mode: migrate` opens one pull request per recipe, its description from `deprecify migrate --format markdown`: what changed, the provider's notice, the verification result and what to check by hand. **Never merges**
- [ ] Publish to the GitHub Marketplace. The Marketplace lists only repositories without workflow files, and this one has three, so the listing is a small repository, `Deprecify-Labs/deprecify-action`: the same inputs and scripts, installing Deprecify from PyPI. It's prepared and tested end to end (both modes, with Docker); it goes up after the first PyPI release
- [ ] Open 20 real migration PRs. 17 are prepared as patches with descriptions (each applies cleanly and parses; the projects' own tests not run), and 10 more need hand edits first. Not opened yet. Doing this found six recipe bugs, all fixed: slices of a response crashed the openai recipe; `instructor.patch()` users got an unpatched client; `result = None`, then `result = response`, wasn't followed; response reads it can't trace now become notes; the pin moved from `openai>=1,<2` to `>=1,<2.34`: openai is at 3.x, but from 2.34 on a client can't be made with an empty key, which the recipe's import-time client relies on (found by the Docker test; going past 2.34 needs the recipe to stop making the client at import); and Pipfiles and UTF-16 requirements files (PowerShell's `pip freeze >`) are now updated

**Done when:** Deprecify installs in one line in Claude Code, Codex, Cursor and Antigravity and answers "is this retired, and what replaces it?" in each; the Action runs green on 5 external repos; and at least 5 migration PRs are merged upstream. Adoption is measured from public numbers only (PyPI downloads, directory listings, GitHub stars), with no telemetry.
**Business:** post a launch-preview thread on X / LinkedIn with a demo GIF. Follow up with design-partner leads.

---

## Phase 8: JavaScript/TypeScript and Java checks and migrations (17 to 21 Jan) → v0.7

**Goal:** give JavaScript/TypeScript and Java users the same `check` and `migrate` that Python users get. (Scanning for both already shipped in Phase 1.)

- [x] ~~tree-sitter scanners for JavaScript/TypeScript and Java, npm and Maven/Gradle manifests~~ (done in Phase 1)
- [x] ~~`deprecify check` for JavaScript/TypeScript and Java: knowledge-base entries gain `npm` and `maven` sections~~ (done in Phase 2: entries have `symbols.npm` and `symbols.maven`)
- [ ] 3 TypeScript migration recipes (OpenAI Node SDK v3 → v4 first), as tree-sitter based rewrites. **2 built**: `openai-node-v4` (imports in ESM and CommonJS, the client, method paths, positional arguments, axios responses and errors, v3 types; pinned to `openai@^6`, run on openai 6 and 7 against a mock of OpenAI's published API and type-checked with `tsc --strict`) and `model-ids` for JavaScript/TypeScript and Java builders. A third was left for later, by choice
- [x] 2 Java migration recipes: `aws-java-sdk-s3-v2` (AWS SDK for Java 1.x → 2.x for S3, including the parameterised client constructors AWS's own tool leaves; compiles against SDK 2.61.0 and runs against an S3 mock) and `model-ids`. Verification caught one behaviour bug before release: `new AmazonS3Client()` defaulted to us-east-1, where `S3Client.create()` throws without a region set; it now keeps us-east-1
- [x] Verification for JavaScript/TypeScript and Java: Jest, Vitest, Mocha and `node --test` in Node images; Maven and Gradle in JDK images with JaCoCo's agent; installs online, tests offline; labels by the changed lines the tests ran. `--mock` stays Python-only for now
- [x] Cross-file tracking for JavaScript modules (`export const client = new OpenAI()` used elsewhere, `module.exports`, re-exports, `.js` imports of `.ts` files)
- [x] ~~Follow Java lambda parameters from SDK calls~~ (done early, 13 Dec: typed containers, values from SDK calls and SDK callbacks; Java recall 96.7% → 97.3%)
- [x] Resolve Java receivers from the project's own factory methods (`getS3Client().putObject(...)`), including same-package classes behind wildcard imports. Static fields (`S3ClientFactory.s3Client`) still aren't followed
- [x] Benchmark on 25 TypeScript and 15 Java repos: 19 added (57 in all). Precision on them 40 / 40 Java; 35 / 40 JS/TS at first, all 5 errors from one cause (built-in array and stream methods on SDK data), fixed, then 39 / 40 on a fresh sample. Recall of uses wasn't sampled for them

**Done when:** `deprecify scan` and `check` give the same quality of results on TypeScript and Java repos as on Python.

---

## Phase 9: Provider side and agent integration checks (22 to 26 Jan) → v0.8 · 🔨 in progress

**Goal:** build the paid wedge, which serves API companies that need their customers to migrate.

- [x] **Agent integration check:** give AI coding agents only an API's docs and spec, ask them to build standard integrations, run the results against the mock server, and score how often they succeed (and which deprecated patterns they still produce). Tasks come from the spec (one per operation) or a TOML file; Claude reads the docs through two tools and submits a program; every program runs in Docker, offline, against the mock, which now returns 400 for a missing required parameter or body field (including `required` inside `allOf`) and logs each request. Scored on the operations called, missing fields, exit code, invented endpoints, deprecated operations, and `deprecify check` on the code. **Tested with recorded attempts and a fake Claude client only**, by choice (mocked first): recorded programs ran against OpenAI's published spec and were scored correctly. No paid Claude run yet
- [x] `deprecify agent-check <spec>` CLI and a shareable report: text, JSON and a self-contained HTML page. `--record` saves attempts and `--agent recorded` replays them for free
- [x] **Provider migration kit (prototype):** a provider publishes a deprecation, and Deprecify generates the recipe, the knowledge-base entry and a one-click "fix my repo" Action for their customers. A kit is one TOML file: entries plus URL and method renames. `deprecify kit init OLD NEW` drafts it from two spec versions (removed and deprecated operations, moved paths as renames), `kit check` validates it, `--kit` adds it to `check` and `migrate` (the `provider-kit` recipe), and `kit action` writes the customers' workflow; the Action gained a `kit` input (https only). Prototype limits: fixes are renames only, and the SDK calls that reach an endpoint are left for the provider to fill in
- [x] Agent checks run locally with the provider's own key, like everything else before 31 January: `--agent claude` takes the key from `ant auth login`, `ANTHROPIC_API_KEY` or the keychain, estimates every turn's cost at its most before sending it, and stops at `--max-cost` (default $2) and the monthly cap. Not yet run with a real key
- [x] Website deployed on Cloudflare Pages; hosted service and pricing remain unvalidated research, with no waitlist or purchase flow.

**Done when:** at least 2 design-partner API companies have seen their own agent-check report, and one has agreed to a pilot.
**Business:** pricing hypothesis (free CLI and Action for developers; paid for API providers, priced per deprecation campaign or per seat). Get 1+ letter of intent.

---

## Phase 10: Launch and fundraising readiness (27 to 31 Jan) → launch

**Goal:** turn seven weeks of building into public proof.

- [ ] Polish: docs, `--help` text, error messages, install on macOS / Linux / Windows, and a 90-second demo video
- [ ] Opt-in, anonymous usage telemetry (off by default, documented) to measure weekly active repos
- [ ] Public launch: Show HN, Product Hunt, r/Python, Python and AI developer communities, plus the London tech scene
- [ ] Case studies: 2 write-ups of real migrations (before/after, time saved)
- [ ] Metrics page: stars, installs, PRs merged, design partners
- [ ] Accelerator application written and reviewed (see below)

**Done when:** the launch is out, the metrics table at the top of this file is filled in with real numbers, and the application is ready to submit.

---

## 🚀 Accelerator timing (YC and London)

- Y Combinator hasn't confirmed its next deadline at the time of writing. Third-party trackers estimate the **Spring 2027 (X27)** deadline at around **8 February 2027**, with the batch running April to June 2027 in **San Francisco, in person**. Always check [ycombinator.com/apply](https://www.ycombinator.com/apply) for the real date.
- Finishing this roadmap on 31 January leaves about a week to submit with real launch numbers. Apply **early** with the progress so far, and update the application as the phases land.
- YC's standard deal invests in companies incorporated in the US (usually Delaware), Cayman Islands or Singapore. A UK company would need to set up a US parent ("flip") if accepted. Get advice before incorporating.
- London-based alternatives and complements to run in parallel: Entrepreneur First, Seedcamp, Antler, Conception X, and the angel networks and developer-tools meetups in London.

---

## ⚠️ Biggest risks

| Risk | Mitigation |
|---|---|
| Developers ask "why not just ask Copilot or Claude Code to migrate?" | Our edge is *knowing what's deprecated and when*, before anything breaks, plus *verified* fixes. The MCP server makes those agents better instead of competing with them |
| Dependabot and Renovate already bump versions | They bump versions but don't rewrite code. We open the PR they can't: the code change that makes the bump pass |
| Who pays? | Developers get the self-hosted version free. Teams pay for the hosted plans, and API providers pay to migrate their customers. The waitlist and Phases 9 and 10 test this |
| Anyone can host the open-source code | The paid value is the hosted service: organisation-wide view, PR automation at scale, provider tools and support. Keep those features in the hosted product |
| The knowledge base goes stale | Automated changelog watchers (Phase 2), community contributions, and provider partnerships |
| Scope is too big for seven weeks | Core phases first; the "can shrink" phases are marked at the top |

---

## 💳 After 31 January: hosted plans

Built only once the waitlist and design partners show demand. Prices are starting points to test, not decisions.

| Plan | For | Includes | Starting price to test |
|---|---|---|---|
| **Free** | Individuals | Hosted scan and check for public repos. No AI fixes | $0 |
| **Team** | Startup teams | Private repos via the GitHub App, AI fixes up to a monthly limit, automatic PRs, Slack alerts | ~$10 per repo or ~$25 per developer, per month |
| **Business / API provider** | Larger companies and API companies | Every repo in the organisation, single sign-on, customer migration campaigns, agent checks, support | From ~$1,000 per month |

What the hosted version needs that the self-hosted one doesn't: the GitHub App, a job queue and temporary workers, test sandboxes, accounts and billing (Stripe), a data processing agreement under UK GDPR, and a security page explaining that clones are deleted after every job.

---

## 🚫 Not before 31 January

The hosted application (accounts, GitHub App and billing); Kotlin, Go, C# and Ruby support; SOC 2; a GitLab or Bitbucket integration; and a VS Code extension. These come after there is evidence from users and design partners.
