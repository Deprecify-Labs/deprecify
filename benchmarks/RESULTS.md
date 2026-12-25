# Scanner accuracy benchmark

**Run on 13 December 2026, Deprecify 0.2.0.dev0.** 38 open-source repositories,
20,810 source files (9,059 Python, 6,676 TypeScript, 3,023 JavaScript, 2,052 Java),
pinned to exact commits in [`corpus.toml`](corpus.toml). The whole corpus scans in
55 seconds on a laptop.

## Results

| | Python | JavaScript / TypeScript | Java | All |
|---|---|---|---|---|
| **Precision** (sampled uses that are real SDK uses) | 99 / 100 | 80 / 80 | 79 / 80 | **258 / 260 = 99.2%** (95% CI 97.2–99.8%) |
| **Import recall** (files with SDK imports that the scanner finds) | 100% | 100% | 100% | **100%** of files that parse |
| **Recall of uses** (estimated, see method) | 92.9% (89.1–95.7%) | 99.1% (98.0–99.6%) | 97.3% (96.2–98.1%) | |
| Uses recorded | 15,840 | 5,540 | 14,925 | 36,305 |

Precision before the fixes this benchmark led to was 95.8% (Java: 90%). See
[what the benchmark found](#what-the-benchmark-found-and-fixed).

### TypeScript and Java at scale (15 December 2026)

19 repositories were added so that 25 are mainly TypeScript or JavaScript and 15 mainly
Java (with 17 mainly Python): LobeChat, LangChain.js, Cal.com, Medusa, Dub, Supabase, n8n,
the Vercel AI SDK's examples and its chatbot, Twenty, Firecrawl, OpenAI Agents JS and
LlamaCoder; Spring AI, Apache Camel (AWS and Twilio components), Azure's OpenAI search demo
for Java, LangChain4j's Bedrock, Azure and Vertex modules, Apache Druid's S3 extension
(AWS SDK v1) and Trino's S3 file system. The corpus is now 57 repositories, 23,800 files
and 46,560 uses, and scans in about 100 seconds.

| On the 19 new repositories | JavaScript / TypeScript | Java |
|---|---|---|
| **Precision**, first sample | 35 / 40 | 40 / 40 |
| **Precision**, fresh sample after the fix below | **39 / 40** | |
| **Import recall** (independent regular expressions) | 1 file missed, fixed below | no misses |

Samples leave out a framework's references to itself inside its own repository
(`@langchain/*` in LangChain.js, `dev.langchain4j` in LangChain4j,
`org.springframework.ai` in Spring AI), as the corpus does for SDK repositories; their
uses of other SDKs (Bedrock, openai-java, anthropic-java, Vertex) are in. The import check's
other disagreements are the same thing: those projects importing their own packages, which
the scanner rightly doesn't count. Recall of uses wasn't sampled for the new repositories.

What the samples found, and what changed:

- **JavaScript built-ins on SDK data were counted as SDK uses** (all 5 errors in the first
  sample): `choices.map(...)`, `output.generations.flat()`, `response.arrayBuffer()`,
  `stream.pipeThrough(...)`. Array and string methods on a *field* of an SDK object, and
  `fetch` body and web-stream methods anywhere, are now plain JavaScript. Calls on a call's
  result keep counting, so Supabase's `.select().filter()`, the Gemini SDK's
  `response.text()` and an SDK stream's own `.tee()` still do. Across the corpus this
  removed 157 uses and added none; a sample of 40 of them were all plain JavaScript
  ([sheet 15](review/15_removed_javascript_builtins.csv)).
- **TypeScript's `import("openai").OpenAI` in a type** wasn't read as an import. It is now.
- The one error left in the fresh sample is an assignment to a field of a typed request
  object (`compactRequest.input = ...`).

Sheets: [14](review/14_precision_phase8_new_repos.csv) (first sample),
[15](review/15_removed_javascript_builtins.csv) (removals),
[16](review/16_precision_javascript_after_fix.csv) (fresh sample).

## What counts as a use

A **use** is a place where code depends on an SDK's API surface:

- a call or constructor: `client.chat.completions.create(...)`, `new Stripe(key)`, `Charge.create(params)`
- a static reference: an SDK class, constant, enum value, exception or type name used
  as a value or a type, such as `ChatModel.GPT_4O`, `except stripe.error.CardError`,
  `x: genai.types.Part`, `e: Anthropic.Beta.BetaWebhookEvent`
- a raw HTTP call to a known API URL
- an import of an SDK (measured separately)

Not counted: reading fields of returned objects (`response.choices[0].message`), and
bare names already named by an import (`isinstance(x, ResponseReasoningItem)` after
`from openai.types.responses import ResponseReasoningItem`). Methods every object has
(Java's `toString()` and `printStackTrace()`, JavaScript's `error.name`, Python's
`__cause__`) are not SDK uses.

## Method

Three checks, each independent of the scanner's own logic. Every sheet, with a verdict
on each row, is in [`review/`](review/), so any verdict can be checked.

1. **Imports.** A plain regular expression finds SDK import statements in every file,
   and the result is compared with the scanner's. Of about 5,370 SDK-importing files,
   12 disagree, and in all 12 the scanner is right or the file is broken: imports
   inside string literals (5), `import("openai")` inside JSDoc comments (4), and files
   with syntax errors (3). [Sheet](review/8_import_disagreements.csv).
2. **Precision.** A random sample of recorded uses (fixed seed, at most 15 per
   repository), each reviewed against its source line: 100 Python, 80 JavaScript or
   TypeScript, 80 Java. The sample was drawn again after fixes, with a new seed, so the
   fixes weren't judged on the rows that prompted them. Uses added by the recall fixes
   were sampled separately: 208 of 210 correct, and the cause of the 2 errors was fixed.
3. **Recall.** Every line in an SDK-importing file that the scanner did not record but
   that calls a member name seen elsewhere for that SDK becomes a candidate. That gives
   11,859 candidates. A random 50 per language were reviewed in each of the last two
   rounds, 100 per language in all: is each a use the scanner should have recorded? A
   miss from the earlier round counts unless the final version's report records that
   line. That check caught 4 Azure lines the review had wrongly marked as fixed. The miss
   rate is projected onto all candidates. A miss on a line with no SDK-like member name
   can't be a candidate, so six whole files were also read by hand. They held 32 uses
   and the scanner recorded 31.
4. **Java lambdas** (added afterwards; see [below](#java-lambda-parameters)). Java was
   rescanned and re-measured on its own: 100 sampled additions reviewed for precision,
   and a fresh 50-candidate Java recall sample.

The review was done by an AI assistant (Claude) working with the maintainer, by reading
each sampled line in its file. Samples are small, so the confidence intervals are wide;
spot checks and corrections are welcome as issues.

## What the benchmark found and fixed

| Problem | Found in | Fix |
|---|---|---|
| Files starting with a byte-order mark failed to parse | Azure SDK samples, gpt-researcher | Read sources and manifests as `utf-8-sig` |
| `tests/coverage/` skipped as if it were coverage output | instructor (29 files) | Skip only `lcov-report/` |
| Java: a value from an SDK call kept as an SDK object despite a declared type (`String s = sdk.call()`, `List<X> xs = ...`) | LangChain4j, AWS examples | A declared type wins; only `var` infers from the value |
| Java: `printStackTrace()`, `getMessage()`, `toString()` recorded as SDK calls | Twilio, AWS, BigQuery samples | Object and Throwable methods are not SDK uses |
| Python `error.__cause__` and JavaScript `error.name` recorded as SDK references | pydantic-ai, AWS JS tests | Language built-ins are skipped; `X.prototype` counts as `X` |
| A repository's own classes inside an SDK namespace counted as the SDK | langchain4j-examples (`dev.langchain4j.example`) | Classes the repository declares are its own code. A first version excluded whole packages, which hid every Twilio Java call because one snippet declares `package com.twilio;`. The benchmark caught that too |
| Python static references in ordinary expressions not recorded (`(openai.types.A, openai.types.B)`, `isinstance(x, stripe.Charge)`) | pydantic-ai, openai-agents | Recorded, as in JavaScript and Java |
| Type annotations not recorded (`x: genai.types.Part`, `e: Anthropic.Beta.X`) | pydantic-ai, Anthropic quickstarts | Qualified SDK types in annotations are references |
| Clients created as constructor locals and read through getters | AnythingLLM | Followed |
| Java wildcard imports never resolved | AWS and OpenAI Java examples | Resolved only when unambiguous: one SDK wildcard, the name isn't a JDK class, imported, declared in the repository or a type parameter, and no other unsafe wildcard. A first version trusted `java.security.*`, and the review caught it |
| Java samples that live inside the SDK's own package use its classes without imports | Azure SDK for Java samples | The file's package counts as a wildcard when it has none of its own |
| Java: a call followed by `.length` was dropped; `instanceof X x` variables not followed | LangChain4j, AWS examples | Fixed |
| Python files using Python 3.14 syntax (`except A, B:`) can't be parsed by an older Python | Home Assistant | Reported as errors. Running Deprecify on the newest Python avoids it |

Each fix has a regression test.

### Java lambda parameters

The final recall round found that lambda parameters were the largest group of Java
misses (12 of 18), as in `client.getProperties().subscribe(r -> r.getValue())`. Java
lambdas are now followed:

- **Typed containers.** `List<EmbeddingMatch<TextSegment>>`, `Optional<…>`,
  `CompletableFuture<…>`, `Stream<…>`, `Mono<…>` and `Flux<…>`, plus an SDK's own
  generics such as `StreamResponse<ChatCompletionChunk>` or Twilio's `ResourceSet<Local>`.
  Their elements are known, so `matches.forEach(m -> m.score())`, `matches.get(0)`,
  `for (var m : matches)` and `future.thenAccept(r -> …)` resolve to typed symbols.
- **Values from SDK calls of unknown type.** In `client.getProperties().subscribe(r -> …)`,
  `r` is "the value `getProperties()` delivers", written
  `BlobAsyncClient().getProperties()[].getBlobType`.
- **SDK callbacks.** In `s3.putObject(b -> b.bucket(x).key(y), body)`, `b` is
  `S3Client().putObject(λ)`.

Two guards keep plain Java values out:

- After an element-changing step (`.map`, `.flatMap`, `.thenApply`, Reactor's `.then`),
  the element is unknown and isn't followed.
- On a value whose type isn't known, calls to `String`, collection, `Optional`, future,
  stream and `ByteBuffer` methods (`.length()`, `.get()`, `.join()`, `.array()`) are
  plain Java, not SDK uses. A call on a typed container is never an SDK use either:
  `future.join()` returns an SDK object, but it isn't one.

Result on the corpus: 1,423 Java uses added, 586 lines newly covered, and 13 of the 31
Java misses from the earlier recall samples now found. 688 uses were replaced, mostly
the same lines with plain Java steps trimmed from the symbol (`listBlobs` instead of
`listBlobs().stream().map().forEach`). 11 lines are no longer counted: 10 are plain Java
calls on variables (`future.join()`, `messages.isEmpty()`), and 1 is `stream.stream()` on
a `var` of unknown type. Precision of the additions was 57 of 60 in the first sample.
The two causes behind the 3 errors (`ByteBuffer.array()`, `future.join()`) were fixed,
and a fresh sample of 40 was all correct: 97 of 100 overall
([sheets 9 and 10](review/)). Estimated Java recall rose from 96.7% to 97.3%
([sheet 11](review/11_recall_java_after_lambdas.csv)).

### Clients from other modules and factory methods

Added on 15 December 2026, from the "what it still misses" list below:

- **JavaScript across files.** What a module exports that is bound to an SDK object
  (`export const client = new OpenAI()`, `export default client`, `module.exports =
  { client }`, `exports.client = ...`) is read first, and relative imports and requires
  (`import { client } from "./openai"`, `./openai.js` naming `openai.ts`, an `index` file,
  `const { client } = require("./openai")`) resolve to it. A re-export is followed once.
- **Java's own factory methods.** A method of the project's own classes whose declared
  return type is an SDK class (`static S3AsyncClient getAsyncClient()`) makes
  `getAsyncClient().putObject(...)` resolve, whether the class is imported, in the same
  package (wildcard imports included), made with `new`, or the call is unqualified or on
  `this`. The call to the project's own method isn't counted as an SDK use itself.

Result on the corpus, against the same code without these changes: 106 uses added, none
removed. All 106 were reviewed: 105 are correct, and 1 is `objects.map(...)` on an array
an SDK response holds, an existing JavaScript gap that the newly resolved client exposed
([sheet 13](review/13_precision_added_by_phase8.csv)).

## What it still misses

From the final recall sample, by cause:

| Cause | Example | Language |
|---|---|---|
| Receivers that can't be resolved | Azure samples in `com.azure.cosmos` that also import `com.azure.cosmos.models.*`, so `cosmosContainer` isn't typed; lambdas on such receivers then go unbound too | Java (8 of 18 in the latest Java sample) |
| Elements after `.map` or Reactor's `.then` | `choices.stream().map(c -> c.message()).flatMap(m -> m.toolCalls()…)` | Java |
| Untyped parameters and fixtures | `def read_items(container): container.query_items(...)` | Python |
| Clients from factory functions and static fields (other modules and Java's own factory methods are followed since 15 December) | `getStripe().webhooks.constructEvent(...)`, `S3ClientFactory.s3Client.putObject(...)` | all |
| Dynamic imports | `pytest.importorskip("google.genai.types")`, a lazy `import("groq-sdk")` helper | Python, JavaScript |
| Clients rewrapped by another library | `client = instructor.from_openai(client)` | Python |
| Loop variables over SDK results | `for bucket in client.list_buckets(): bucket.delete()` | Python, JavaScript |

These need type inference or cross-file analysis, and are on the roadmap.

The one remaining kind of false positive seen: a variable annotated with an SDK
*list alias* (`messages: ResponseInputParam`) makes `messages.append(...)` look like an
SDK call.

## `deprecify check` on the corpus

Run on 13 December 2026, with `--as-of 2026-12-13`, against the 151-entry
knowledge base, on the same 38 repositories at the same commits.

| | |
|---|---|
| Repositories with at least one finding | 24 of 38 |
| Deprecations found (one per entry per repository) | 344: 265 overdue, 10 within 30 days, 39 within 90 days, 24 later, 6 with no date |
| Places in code | 11,238, of which 9,432 are model IDs |
| Time for all 38 repositories | 62 seconds (the scan itself is most of it) |

The most common findings are model retirements: GPT-4o and GPT-4.1 (14 January
2027) in 18 repositories, the GPT-3.5/GPT-4/o1 shutdown of 23 October 2026 in 17,
and GPT-5 (11 December 2026) in 12. Most model IDs sit in test suites:
pydantic-ai and LibreChat alone account for 7,362 places, which is why
`--exclude tests` exists.

**Precision.** A first random sample of 60 places (seed 2026) found 56 real uses
and 4 model names mentioned in prose: 3 inside backticks in Python docstrings and
error messages, 1 quoted inside an error message. Backticks are now string
quotes only in JavaScript and TypeScript. A fresh sample of 40 after that fix
(seed 1213, every row in [`review/12_check_precision.csv`](review/12_check_precision.csv))
found **39 real uses** of a retired model or deprecated API. The other was a
model ID inside a docstring. Three of the 39 are in Azure OpenAI configuration,
where Azure's own retirement dates apply rather than OpenAI's: the model ID is
right, the date may not be.

**Pinned versions and settings files** (added later on 13 December). The same run
with model IDs read from `.env`, YAML, TOML, INI and properties files found 347
deprecations in 24 repositories at 11,255 places. Of those, 17 places are in settings
files, and all 17 are real settings: the LangChain4j samples' `application.properties`
(`gpt-4o-mini`), mem0's `.env.example` (`gpt-4-turbo-preview`, `gpt-5-mini`) and
browser-use's Claude workflow (`claude-3-5-sonnet-20241022`); one is an Azure
deployment name. Before skipping JSON, recorded HTTP traffic and issue templates, the
same search found 3,497 places, almost all in pydantic-ai's test recordings.

**The restructure changed nothing.** Splitting the scanners, registry and CLI
into packages (no Python module over 100 lines) was checked by scanning all 38
repositories before and after: the reports were byte-for-byte identical. Growing
the registry from 38 to 108 providers only added new providers to the reports;
no existing finding changed.

## `deprecify audit`: known security problems against OSV.dev

**25 December 2026.** [`security.py`](security.py) asks OSV.dev, whose data the nightly list is made
from, about the same packages and versions, and compares the answers. It looks for mistakes in how
Deprecify reads versions and ranges, and in how the list is made.

| What was asked | Packages | Same answer |
|---|---|---|
| Random packages with a known problem, at a version on the edge of it (200 for each of PyPI, npm and Maven) | 600 | **600** |
| Every locked package of Saleor, Cal.com, Apache Druid and MLflow, at their pinned commits | 4,860 | **4,859** |

The one that differs does so on purpose. Cal.com's lockfile has `http 0.0.1-security`, the empty
version that npm publishes in place of a harmful package it removed. OSV.dev calls every version of
`http` harmful; Deprecify leaves npm's placeholder out.

Earlier runs of 1,536 random packages, while the check was being written, differed on one: a version
of an npm package that npm itself can't read (`0.1.99a1`).

## `deprecify audit`: the checks on your own code

**25 December 2026.** A check ships only when at least 95 of 100 of its answers are right. To measure
that, files were found with GitHub's code search in public projects, the check was run on them, and
one finding for each project was read by hand.

| Check | Python | JavaScript / TypeScript | Java | All |
|---|---|---|---|---|
| **A database query built from what a user sends** | 63 / 64 | 90 / 90 | 57 / 58 | **210 / 212 = 99%** |
| **A certificate check that is off** | 123 / 127 | 61 / 64 | 47 / 50 | **231 / 241 = 96%** |

| Check | Right |
|---|---|
| **A workflow that runs text from anybody** (180 workflow files, 11 projects with a finding) | **11 / 11** |
| **A package that is never used** (30 projects, their whole code) | **76 / 76** |
| **What a licence is** (200 packages, against the package's own page or licence file) | **198 / 200**, both fixed |

- These numbers are from before the fixes they led to. One of the wrong queries was checked against a
  list first. Most of the wrong certificate findings were a setting that somebody chooses, or a line
  already marked with `# nosec`. All of these are left out now. In Java that check was below 95 of 100
  until then.
- One certificate finding in Python and one in JavaScript could be read either way. They count as wrong.
- The search looks for words such as `verify=False`, so this says how often a finding is right, not how
  many are missed. The [limitations](../docs/LIMITATIONS.md#your-own-code) say what is missed on purpose.
- Which projects these are isn't listed, because each finding is a weakness in somebody's code.
- Secret keys were tried on the 57 benchmark repositories. Everything the filter calls a placeholder is
  one, and the one key it reports outside tests is real. That is too few to give a percentage.

## `deprecify audit`: speed

**25 December 2026**, on an Apple M1 laptop, one repository after the other, with the security list on
the computer and `--offline`.

| | |
|---|---|
| All 57 repositories, 23,800 source files | 279 seconds |
| The middle one | 1.9 seconds |
| The slowest, danny-avila/LibreChat with 5,733 files | 67 seconds |

With the internet, the first audit of a project also asks the registries about its packages: about 20
seconds for 2,500 of them. After that the answers are on the computer. `deprecify check` alone, on the same files, takes about 100 seconds.

## Per-repository results

Sites include imports. Errors are files that could not be parsed.

| Repository | Files | APIs found | Sites | Errors |
|---|---|---|---|---|
| simonw/llm | 61 | 1 | 61 | 0 |
| 567-labs/instructor | 686 | 8 | 1,429 | 0 |
| TheR1D/shell_gpt | 28 | 1 | 10 | 0 |
| gpt-engineer-org/gpt-engineer | 84 | 5 | 95 | 0 |
| openai/openai-agents-python | 1,065 | 5 | 3,453 | 0 |
| yoheinakajima/babyagi | 46 | 1 | 0 | 1 |
| getzep/graphiti | 356 | 6 | 113 | 0 |
| mem0ai/mem0 | 1,033 | 22 | 317 | 0 |
| assafelovic/gpt-researcher | 575 | 9 | 234 | 0 |
| browser-use/browser-use | 76 | 3 | 38 | 0 |
| pydantic/pydantic-ai | 3,326 | 12 | 7,703 | 0 |
| Netflix/dispatch | 876 | 4 | 196 | 0 |
| saleor/saleor (`saleor/payment`) | 139 | 5 | 156 | 0 |
| mlflow/mlflow (`mlflow/store/artifact`) | 52 | 6 | 37 | 0 |
| home-assistant/core (6 integrations) | 61 | 11 | 447 | 4 |
| GoogleCloudPlatform/python-docs-samples | 337 | 4 | 1,356 | 0 |
| Azure/azure-sdk-for-python (samples) | 133 | 3 | 2,104 | 0 |
| awsdocs/aws-doc-sdk-examples (S3, DynamoDB) | 483 | 4 | 7,356 | 0 |
| anthropics/anthropic-quickstarts | 431 | 5 | 510 | 0 |
| stripe-samples/accept-a-payment | 153 | 3 | 190 | 0 |
| stripe-samples/subscription-use-cases | 83 | 3 | 329 | 0 |
| stripe-samples/checkout-one-time-payments | 22 | 3 | 42 | 0 |
| TwilioDevEd/api-snippets | 2,775 | 3 | 14,062 | 3 |
| mckaywrigley/chatbot-ui | 262 | 5 | 91 | 0 |
| danny-avila/LibreChat | 5,733 | 8 | 484 | 0 |
| Mintplex-Labs/anything-llm | 606 | 9 | 809 | 0 |
| novuhq/novu (providers) | 244 | 6 | 80 | 0 |
| openai/openai-realtime-console | 13 | 1 | 3 | 0 |
| openai/openai-node (examples) | 101 | 2 | 422 | 0 |
| anthropics/anthropic-sdk-typescript (examples) | 37 | 1 | 243 | 0 |
| GoogleCloudPlatform/nodejs-docs-samples | 175 | 4 | 257 | 0 |
| openai/openai-java (examples) | 66 | 1 | 1,013 | 0 |
| anthropics/anthropic-sdk-java (examples) | 54 | 2 | 959 | 0 |
| langchain4j/langchain4j-examples | 303 | 2 | 3,370 | 0 |
| GoogleCloudPlatform/java-docs-samples | 91 | 4 | 837 | 0 |
| Azure/azure-sdk-for-java (samples) | 84 | 3 | 2,784 | 0 |
| jenkinsci/github-plugin | 129 | 1 | 218 | 0 |
| killbill/killbill-stripe-plugin | 31 | 1 | 411 | 0 |

The 8 errors: 4 Home Assistant files use Python 3.14 syntax; 3 Twilio snippets and 1
babyagi draft are not valid Python.

## Limits of this benchmark

- **38 repositories, not the 50 the roadmap planned.** They are large, so the corpus
  is still about 21,000 files, but more independent applications would make it stronger.
- **Sample-heavy.** About a third of the repositories are official SDK samples, which
  are easier than production code. The application repositories (LibreChat,
  AnythingLLM, pydantic-ai, Netflix Dispatch, Saleor, Home Assistant) are the better test.
- **Recall is an estimate.** It comes from 300 reviewed candidates plus a six-file read.
- **One reviewer.** See [Method](#method).

## Reproduce

```bash
uv run python benchmarks/run.py --workdir ~/deprecify-bench
uv run python benchmarks/review.py --workdir ~/deprecify-bench imports
uv run python benchmarks/review.py --workdir ~/deprecify-bench sample --seed 20261214
uv run python benchmarks/review.py --workdir ~/deprecify-bench candidates
```

`run.py` fetches each repository at its pinned commit (shallow, and only the listed
folders for large ones) and scans it. The fetched code is only parsed, never run.
