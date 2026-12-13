<h1 align="center">🔄 Deprecify</h1>

<p align="center"><b>Deprecate your API without breaking your customers.</b></p>

<p align="center">
🔍 Detect breaking changes &nbsp;•&nbsp; 🛠️ Generate migration PRs &nbsp;•&nbsp; ✅ Verified by tests &nbsp;•&nbsp; 🤖 Agent-ready API checks
</p>

<p align="center">
<a href="LICENSE"><img alt="License: Apache 2.0" src="https://img.shields.io/badge/license-Apache%202.0-blue.svg"></a>
<img alt="Status: early development" src="https://img.shields.io/badge/status-early%20development-orange.svg">
<img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-blue.svg">
</p>

> 🚧 **Building in public.** Deprecify is in early development. Star ⭐ the repo to follow along.

---

## 🤔 The problem

APIs change all the time: endpoints get removed, fields get renamed, SDKs ship major versions, AI models get retired. Every change breaks code somewhere. Developers find out when production fails, and API companies spend months chasing customers to migrate.

## ✨ What Deprecify does

- 🔍 **Detects** breaking changes in an API's OpenAPI spec, SDK releases and changelogs
- 🧩 **Finds** exactly where your code calls the affected endpoints
- 🛠️ **Generates** a migration: deterministic code rewrites first, an LLM only as a fallback
- ✅ **Verifies** every fix against your tests and a mock of the new API before suggesting it
- 📬 **Opens a pull request** with a plain-English explanation and a link to the changelog, never auto-merged
- 🤖 **Checks** whether AI coding agents can still integrate the API correctly

## 🧭 How it works

```
API changes ──► detect breaking change ──► find affected call sites in your code
                                                     │
                                                     ▼
            pull request ◄── verify with tests ◄── generate migration
```

## 🗺️ Roadmap

- [x] **v0.1** Scanner: find API and SDK calls in Python repos
- [ ] **v0.2** Spec diff: detect breaking changes between two OpenAPI versions
- [ ] **v0.3** First verified migration recipes and the `deprecify migrate` command
- [ ] **v0.4** GitHub Action and AI coding assistant integration
- [ ] **v0.5** TypeScript support
- [ ] **v0.6** Agent integration checks for API providers

## 🚀 Quick start

Install from GitHub (a PyPI release is coming):

```bash
uv tool install git+https://github.com/Deprecify-Labs/deprecify
deprecify scan .
```

`deprecify scan` lists which API SDKs your Python code uses, the versions you declare, and every place you call them. Add `--json` for machine-readable output.

## 🤝 Contributing

Ideas, issues and recipe requests are welcome. Open an issue to tell us which API change broke your code.

## 📄 License

[Apache 2.0](LICENSE)
