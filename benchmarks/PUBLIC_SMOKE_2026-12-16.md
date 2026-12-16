# Public repository smoke test — 16 December 2026

This is a smoke test of Deprecify's CLI against ten public repositories at pinned
commits. It is not an accuracy benchmark: findings and migration diffs were not
independently adjudicated. The scanner, checker, and migration previews did not
execute or modify the public projects. The one applied migration ran only in a
disposable clone, with project tests in Deprecify's Docker verification mode.

| Public repository | Commit | Files / languages scanned | Findings | Migration preview files |
|---|---|---:|---:|---:|
| `jamesturk/scrapeghost` | `bff3ae5da67c81074da8cba0da01d17cd530f3e7` | 37 · Python | 4 | 5 |
| `simonw/llm` | `40248e1580da7f273ccc1b0bcf16b7802bdc29fb` | 61 · Python | 16 | 8 |
| `openai/openai-agents-python` | `f997fdc44f9a99b6c41d5b75ea59620100144c58` | 1,065 · Python, JavaScript | 20 | 35 |
| `anthropics/anthropic-quickstarts` | `e8af19b80b483eb805b54e1559a3498a32006535` | 431 · Python, TypeScript, JavaScript | 6 | 2 |
| `openai/openai-node` (`examples/`) | `c407729b6b24a1752ff38ab63407c4bd5703be7d` | 101 · TypeScript | 4 | 4 |
| `anthropics/anthropic-sdk-typescript` (`examples/`) | `9d82dcc9543ea0772980ba8aa00ded6f878b02f6` | 37 · JavaScript, TypeScript | 0 | 0 |
| `openai/openai-agents-js` | `3b9207ff5d9fb8fd1d6dbe4e2fc70aa48289d04b` | 1,180 · JavaScript, TypeScript, Python | 17 | 12 |
| `openai/openai-java` (`openai-java-example/`) | `d97671fba9f97c8887dd5180db0ba424b5b2c9a1` | 66 · Java | 2 | 2 |
| `langchain4j/langchain4j-examples` | `59263973de368701db0240180d0a0f263bd359ad` | 303 · Java, JavaScript | 5 | 7 |
| `awsdocs/aws-doc-sdk-examples` (selected S3/DynamoDB folders) | `308190d86cb23200f3f508b6314c90605ed04eb6` | 483 · Java, JavaScript, Python | 1 | 0 |

All ten fetches, scans, and checks completed with zero scanner or checker errors.
Eight repositories produced migration previews. In total, the CLI proposed 75
file changes; none were written by those previews. Several scans include SDK
internals, tests, and examples, so their findings and proposed changes need
human review before being treated as customer impact or a valid migration.

## Applied migration verification

On the disposable `scrapeghost` clone, `deprecify migrate --apply --verify
--recipe openai-python-v1` changed four files. The Docker run reported 25 passing,
13 failing, and 9 skipped tests both before and after the migration. Two changed
files were verified by passing tests; two were marked for review because no
passing test exercised those changes. The existing project failures therefore
remain a limitation of this end-to-end sample. The disposable clone was restored
afterward; no upstream repository was changed.

The app's standard suite and additional Docker / Node verification results are
separate from this public-repo smoke test:

- Python suite: 501 passed and 9 skipped (510 collected).
- Docker integration selection: 28 passed; OpenAI Node migration end-to-end case: 1 passed.
- Ruff lint passed; 280 Python files passed the format check.
- Website: 3 utility tests passed, TypeScript check passed, production build passed.

For the reproducible scanner corpus, see [`corpus.toml`](corpus.toml).
