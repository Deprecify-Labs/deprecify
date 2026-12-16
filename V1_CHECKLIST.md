# Deprecify v1 plan and launch checklist

**Reviewed:** 16 December 2026  
**Target:** public v1 launch after the release gates below pass  
**Website host:** Cloudflare Pages only; use a `pages.dev` URL until a custom domain is registered and verified.

This is a working launch checklist based on the repository as it stands today. A feature marked as present means code or documentation exists; it does not mean it has been verified in production. Keep the checked boxes below for repository facts, and check launch tasks only after completing them.

## Product in one sentence

Deprecify detects deprecated API and SDK usage across Python, JavaScript/TypeScript and Java projects, explains the provider evidence and upgrade timing, and can propose migrations that are verified against the project’s tests.

## What to learn from Graphify’s website

[Graphify](https://graphify.com/) gives visitors a clear route through its product: a direct promise and install CTA, a product demo, quantified proof, feature explanations, integrations, security details, comparisons, customer evidence, FAQs, pricing and ongoing updates. Deprecify’s website already has much of this structure. Use the same **information architecture** and clarity, but write original copy and use Deprecify’s own interface and evidence. Do not reuse Graphify’s copy, graphics, customer logos, testimonials, YC badge or claims.

### Deprecify version of that story

1. **Hero:** “Catch API changes before they break your app.” Explain known-change detection, local scans and reviewable supported migrations. Primary CTA: install; secondary CTA: see the repository.
2. **Show the product:** a short, real terminal capture from `scan` → `check` → `migrate` → `--verify`, followed by a real local dashboard/report screenshot. Label recorded examples as demos.
3. **Explain the workflow:** detect use and pinned versions; match to a cited provider notice; show affected code and deadline; apply a supported recipe; run tests; open a reviewable PR through the Action.
4. **Prove it:** supported-language coverage, benchmark method/results, real migration PRs, CI status and releases. Include dates, denominators, commit pins and links. Do not publish customer logos or quotes without permission.
5. **Make trust specific:** what runs locally, what the Action sends to GitHub, what optional AI sends to the provider, how verification is sandboxed, and what is not covered.
6. **Show integrations and compatibility:** Python, JS/TS, Java; PyPI; GitHub Action; MCP clients only where the install/setup has actually been tested.
7. **Offer practical next steps:** quickstart, docs, recipe catalog, provider coverage, security page, changelog and contribution links.
8. **Handle pricing honestly:** v1 is the available open-source/local product. Hosted plans are future research; do not show unvalidated prices as offers or add a waitlist until it has a working signup destination.
9. **Keep it current:** release notes, benchmark refreshes and dated provider-data updates. Make claims easy to trace back to the repository.

## Current repository baseline

### Already present in the website source

- [x] Vite + React + TypeScript website under `website/`, with Home, Docs, Providers, Pricing, Security and NotFound routes.
- [x] Reusable navigation, mobile menu, theme toggle, code/terminal blocks, cards, FAQs, comparison table and copy buttons.
- [x] Home page has a terminal-style scan/check/migrate/verify demo, five workflow steps, recipe list, measured-stat section, security section and comparison content.
- [x] Added an original animated workflow illustration, product FAQs and a more direct developer-focused hero; removed the inactive waitlist and speculative hosted prices.
- [x] Replaced the future model shutdown/replacement claim in the homepage demo with the historical OpenAI Python SDK 0.x-to-1.x migration example.
- [x] Updated metadata, sitemap and robots for the Cloudflare `pages.dev` hostname; removed the custom-domain CNAME until domain ownership and DNS are confirmed.
- [x] Removed the GitHub Pages deployment workflow and its build-only `404.html` fallback; Cloudflare Pages needs no top-level 404 file for React Router SPA fallback.
- [x] The content model covers Python, JavaScript/TypeScript and Java; a provider page explains agent checks and migration kits.
- [x] Website npm scripts include build, test, lint, local dev and production preview.
- [ ] Cloudflare Pages Git integration will build and deploy the connected production branch after the first deployment is created.
- [x] `website/.node-version` pins the website build to Node.js 22, matching the existing CI runtime.
- [x] On 16 December 2026, `npm run build` completed successfully in `website/` after the redesign; TypeScript and Vite production build passed. Cloudflare SPA fallback will use the root `index.html` with no top-level `404.html`.
- [ ] The local Vite preview is available at `http://127.0.0.1:3000/` for visual review. Website tests and production route smoke checks remain to be run.

### Release blockers or facts to verify before publishing

- [ ] **Cloudflare Pages project creation is in progress.** Cloudflare is authorized for `Deprecify-Labs/deprecify` and the Pages project form is open. Click **Save and Deploy** after the finished commit is pushed, then verify the production deployment.
- [ ] **Production branch decision:** the website is present on `docs/readme-status` but absent from `origin/main`. Merge the website into `main` before choosing `main` as Cloudflare's production branch, or explicitly choose and maintain another production branch.
- [ ] Confirm the Cloudflare form uses repo `Deprecify-Labs/deprecify`, root `website`, branch `docs/readme-status`, build `npm run build`, output `dist`, and Node.js 22. The Pages integration is authorized; deployment has not started yet. See [Cloudflare Git integration](https://developers.cloudflare.com/pages/configuration/git-integration/) and [build settings](https://developers.cloudflare.com/pages/configuration/build-configuration/).
- [ ] Confirm Cloudflare assigns `https://deprecify.pages.dev`, then verify direct navigation/refresh for `/docs`, `/providers`, `/pricing` and `/security`.
- [x] Updated `SITE_URL`, social metadata, sitemap and robots to `https://deprecify.pages.dev`; removed `website/public/CNAME` pending domain setup.
- [x] Removed disabled waitlist CTAs. Feedback links now go to GitHub issues.
- [ ] `INSTALL_COMMAND` currently installs from GitHub. Keep that only if the package is not on PyPI. After publishing the package, test and switch the website to the exact PyPI install command and supported version.
- [ ] Audit every public metric and sample output against current code/data before release. Current website config shows 108 providers, 151 deprecations, 328 retired model IDs, 8 recipes, 3 languages, 99.1% precision across 57 repositories and 510 tests. The Home content also says 337/340 sampled uses. Recompute/reconcile these figures, define precision and sample scope, date them, and link the methodology.
- [ ] Verify the demo transcript against real CLI output and provider sources, and label dashboard rows as illustrative examples.
- [x] Removed speculative prices; the pricing page says the current CLI is free/open source and hosted products are not available.
- [ ] Refresh `ROADMAP.md`: it still says the website is unpublished/GitHub Pages, mentions a separate `deprecify.dev` repository, and has dated phase statuses. Make one v1 scope and one current status table authoritative.
- [ ] Check the live responsive UI, keyboard navigation, reduced motion, contrast, metadata/social preview, broken links, spelling and install commands after the Cloudflare deployment.

## Version 1 scope and acceptance gates

Keep v1 focused on the self-hosted developer tool. A static website on Cloudflare Pages is part of launch; a hosted multi-tenant SaaS, paid billing, organisation accounts and enterprise assurance are **not** prerequisites for this v1.

### Product and package

- [ ] Write down the supported v1 command and behavior contract: `scan`, `check`, `migrate`, `--verify`, local UI, GitHub Action and any MCP/provider features included.
- [ ] Decide the tested support matrix: Python runtime, OSes, JavaScript/TypeScript runtimes, Java/JDK, package managers, and Docker requirements for verification.
- [ ] Run the full test and CI suite from a clean checkout. Record actual results and any optional tests skipped; do not copy counts from the website without rechecking them.
- [ ] Test clean installation and upgrade from the intended PyPI command on macOS, Linux and Windows. Check wheel/sdist contents, entry points, dependency resolution and package metadata.
- [ ] Complete the first PyPI release setup, trusted publishing, version/tag process and release notes; verify a fresh install from PyPI, not a local checkout.
- [ ] Exercise scan/check/migrate/verify on representative real repositories in all three languages. Keep before/after outputs and the commit SHAs in a reproducible benchmark report.
- [ ] Review unsafe/ambiguous migration cases: preserve originals on failure, avoid overwriting concurrent edits, report unsupported transformations, and never label a change verified if tests did not exercise it.
- [ ] Test the local dashboard from a fresh install: starts on loopback, opens in a browser, displays results, handles an empty repo/errors, and shuts down cleanly.
- [ ] Test GitHub Action check and migration modes in disposable repositories. Confirm least-privilege permissions, SARIF behavior, PR body evidence and no automatic merge.
- [ ] Publish an immutable Action version/tag and document the supported pinning form. Marketplace listing is useful but not a v1 blocker if the action is installable and documented from GitHub.
- [ ] Resolve or clearly scope all known accuracy and migration gaps in `ROADMAP.md`; publish known limitations in docs.

### Website and content

- [ ] Pick one specific primary user and job-to-be-done for v1. Make the hero, demo and install path speak to that user rather than presenting every prototype capability equally.
- [ ] Replace placeholder examples with real Deprecify output and explain when the example is synthetic.
- [ ] Make the primary CTA work end to end: copy/install, repository, quickstart, and a first successful scan in under five minutes.
- [ ] Add a real screenshot/GIF/video of the local dashboard and CLI, with captions and accessible text. Capture from the released build.
- [ ] Publish benchmark methodology/results and at least one reproducible migration case. Add customer proof only when the person or organisation has agreed to be named.
- [ ] Ensure security/privacy statements exactly match the code and deployment path. Clarify local CLI vs GitHub Action vs optional LLM vs any future hosted service.
- [ ] Remove unvalidated plan prices and unsupported logos, user counts, testimonials, funding/YC claims or customer affiliations.
- [ ] Add a dated changelog/release link and a clear contact/security reporting route.

### Cloudflare Pages release

- [ ] Create the Pages project from the GitHub repository (or choose an explicitly documented direct-upload flow). Prefer Git integration for automatic main-branch and preview deployments; Cloudflare documents it [here](https://developers.cloudflare.com/pages/configuration/git-integration/).
- [ ] Set project root to `website`; set build command `npm run build`; set output `dist`; pin `NODE_VERSION=22`; use `main` for production.
- [ ] Confirm preview deploys do not accidentally replace production and that production deploys are tied to the intended branch/commit.
- [ ] Publish first to the Cloudflare-assigned `pages.dev` hostname and smoke-check the homepage, all routes, assets, metadata, sitemap and HTTPS.
- [ ] If using `deprecify.dev`, verify that the domain is registered to the founder/company, configure it in Cloudflare Pages and DNS, then test HTTPS and redirects. A repo `CNAME` file by itself does not provide a domain.
- [ ] Add a post-deploy check for stale GitHub Pages settings/workflows so there is one production host: Cloudflare Pages.

### Launch and traction

- [ ] Run a private beta with developers who maintain APIs/SDKs and collect specific feedback about actual breakage avoided, false positives and time to useful result.
- [ ] Get permission before publishing any user name, company, quote, repository case study or logo.
- [ ] Prepare a 60–90 second demo, one-page product description, install guide and truthful release announcement.
- [ ] Track only useful, consented or public indicators: PyPI downloads (with caveats), unique repositories trying the Action, merged migration PRs, repeat usage from direct conversations, issues and contributor activity. Do not invent users or traction.
- [ ] Create YC/investor material only after the product and evidence are real: problem, target customer, why now, demo, differentiation, usage/retention, revenue or learning, founder insight and next milestones. Applying is separate from being funded; never imply YC backing before acceptance.

## Suggested order

1. **Evidence and scope:** reconcile roadmap, metrics, examples and v1 promises.
2. **Release candidate:** clean-install tests, representative repositories, local UI and GitHub Action checks.
3. **Website finalization:** fix CTAs, install instructions, screenshots, pricing language and security claims.
4. **Cloudflare Pages:** configure the project, deploy to `pages.dev`, verify production routes, then connect a custom domain only if owned.
5. **Distribution:** publish the package and versioned Action; verify installs from the public registries.
6. **Pilot:** get real users, observe first-use success and resolve critical failures before the public launch.
7. **Launch:** publish the release, demo and evidence; keep the roadmap updated from actual results.

## Definition of “v1 ready”

Call v1 ready only when a new developer can discover Deprecify, install the released package, scan a supported project, understand a sourced finding, preview/apply a supported fix, see an honest verification result, and get help from the docs—while the public site is live on Cloudflare Pages and all claims on it match the released product.

## After v1 (only if users pull for it)

- Hosted GitHub App, team dashboards, billing and AI fixes hosted by Deprecify.
- More languages, GitLab/Bitbucket, editor plugins and enterprise controls.
- Provider-specific migration campaigns, SLAs and compliance audits.

Do not build these ahead of evidence that users need them.
