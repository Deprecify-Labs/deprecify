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
- [x] Cloudflare Pages Git integration built and deployed the connected production branch.
- [x] `website/.node-version` pins the website build to Node.js 22, matching the existing CI runtime.
- [x] On 16 December 2026, `npm run build` completed successfully in `website/` after the redesign; TypeScript and Vite production build passed. Cloudflare SPA fallback will use the root `index.html` with no top-level `404.html`.
- [ ] The local Vite preview is available at `http://127.0.0.1:3000/` for visual review. Website tests and production route smoke checks remain to be run.

### Release blockers or facts to verify before publishing

- [x] **Cloudflare Pages project created and deployed** on 16 December 2026 from commit `1a0ac42` (`docs/readme-status`).
- [ ] **Production branch:** the website was merged into `main` in #10. Switch Cloudflare's production branch from `docs/readme-status` to `main`, then delete `docs/readme-status`.
- [x] Cloudflare project settings: repo `Deprecify-Labs/deprecify`, root `website`, branch `docs/readme-status`, build `npm run build`, output `dist`, `NODE_VERSION=22`.
- [x] Published at `https://deprecify.pages.dev`; direct routes for `/docs`, `/providers`, `/pricing` and `/security` work. `/docs` also passed a direct reload, and the browser console showed no errors.
- [x] Updated `SITE_URL`, social metadata, sitemap and robots to `https://deprecify.pages.dev`; removed `website/public/CNAME` pending domain setup.
- [x] Removed disabled waitlist CTAs. Feedback links now go to GitHub issues.
- [x] Install commands use PyPI: `INSTALL_COMMAND` (`pipx install deprecify`) and `INSTALL_EXTRAS_COMMAND` on the site, the README, and `SOURCE` in `src/deprecify/assistants/setup.py` (the MCP setup). Action examples and generated kit workflows pin `@v0.9.0`.
- [x] Audited on 16 December 2026 against the code: 151 deprecations, 19 knowledge-base providers, 328 retired model IDs and 8 recipes match `deprecify deprecations` and `migrate --list`; 337/340 is the sum of the three precision samples in `benchmarks/RESULTS.md` (258/260, 40/40 Java, 39/40 JS/TS); all 42 `deprecify` commands on the site exist with the flags shown. The 37/37 claim now says the live API tests are left out.
- [ ] Date the figures on the site, say what precision measures (sampled uses that are real SDK uses), and link the methodology from each.
- [x] The `check` and `migrate` demo transcripts are now real CLI output captured on 16 December 2026 (see the comment in `website/src/content/home.ts`). Capturing them found and fixed a grammar bug: "1 deprecation affect".
- [x] The dashboard illustration is now a real screenshot (langchain4j-examples, 17 December 2026). The site's timeline, tower and before/after code are tested against the knowledge base and recipe fixtures (`tests/test_website_data.py`).
- [x] Removed speculative prices; the pricing page says the current CLI is free/open source and hosted products are not available.
- [x] Added a current Cloudflare deployment status to `ROADMAP.md` and removed the stale unpublished/GitHub Pages website claims. The detailed phase plan still needs a full review before v1.
- [ ] Check the live responsive UI, keyboard navigation, reduced motion, contrast, metadata/social preview, broken links, spelling and install commands after the Cloudflare deployment.

## Releases

- [x] **0.9.0**, the first PyPI release, published on 16 December 2026 by tagging by hand, with
  a GitHub Release.
- [x] **Automatic releases from 0.9.1:** every merge to `main` that changes the package is
  tested, built, published to PyPI, tagged and given a GitHub Release by
  `.github/workflows/release.yml`. The version comes from the newest tag (hatch-vcs), so nothing
  is committed to `main`. `[minor]` / `[major]` / `[skip release]` in a pull request's title
  choose the step; see CONTRIBUTING.md. The PyPI trusted publisher is unchanged
  (`release.yml`, environment `pypi`).
- [x] The website deploys from `main` through Cloudflare Pages' Git integration.
- [ ] Merging `release/automate-0.9.1` publishes **0.9.1**, the final 0.9 release: check that its
  Release run passes, that `pipx install deprecify==0.9.1` works, and that the Action pinned to
  `@v0.9.1` reports 0.9.1.
- [ ] Optional: in Cloudflare Pages, set **build watch paths** to `website/*`, so merges that
  don't touch the website don't rebuild it.
- [ ] Create `Deprecify-Labs/deprecify-action` from the local folder for the Marketplace. Its
  `deprecify-version` default must be raised by hand for each release it should ship.

## Version 1 scope and acceptance gates

Keep v1 focused on the self-hosted developer tool. A static website on Cloudflare Pages is part of launch; a hosted multi-tenant SaaS, paid billing, organisation accounts and enterprise assurance are **not** prerequisites for this v1.

**Left for 1.0, in short** (16 December 2026; the boxes below have the detail):

1. **Real users:** a private beta, with feedback on false positives and time to a first result.
2. **Platforms:** install and run on Windows and Linux from PyPI; decide the support matrix.
3. **A real AI run:** `--allow-llm` and `agent-check --agent claude` with a real key and a cap.
4. **Proof on real repositories:** scan, check, migrate and verify on representative repos in
   all three languages, with a reproducible report; open some of the 17 prepared migration PRs.
5. **Safety review of migrations:** failure cases, concurrent edits, unsupported transforms.
6. **The dashboard and the Action, end to end** from a fresh install and in disposable repos.
7. **A written v1 contract:** which commands, options and outputs are stable from 1.0.
8. **Website:** one primary user and job, a real screenshot or demo video, dated figures with
   methods, and the dashboard illustration labelled.
9. **Known limitations** published in the docs.

Then release 1.0 with `[major]` in the pull request's title.

### Product and package

- [ ] Write down the supported v1 command and behavior contract: `scan`, `check`, `migrate`, `--verify`, local UI, GitHub Action and any MCP/provider features included.
- [ ] Decide the tested support matrix: Python runtime, OSes, JavaScript/TypeScript runtimes, Java/JDK, package managers, and Docker requirements for verification.
- [x] Full suite from a clean checkout, 16 December 2026: 516 passed and 9 opt-in skipped on Python 3.12 and 3.14; with `DEPRECIFY_DOCKER_TESTS=1`, 524 passed and 1 skipped (the openai-node test, which needs `DEPRECIFY_NODE_TESTS` and a spec). Every pre-commit hook, the history secret scan and actionlint pass. Recheck before 1.0.
- [ ] Test clean installation and upgrade from the intended PyPI command on macOS, Linux and Windows (macOS done for 0.9.0; Linux only through CI's source install; Windows not at all). Check wheel/sdist contents, entry points, dependency resolution and package metadata.
- [x] First PyPI release: 0.9.0 through trusted publishing on 16 December 2026, release notes in `CHANGELOG.md`; a fresh install from PyPI (`deprecify[ui,ai,mcp]==0.9.0`, Python 3.14) ran `check` and `migrate`.
- [ ] Exercise scan/check/migrate/verify on representative real repositories in all three languages. Keep before/after outputs and the commit SHAs in a reproducible benchmark report.
- [ ] Review unsafe/ambiguous migration cases: preserve originals on failure, avoid overwriting concurrent edits, report unsupported transformations, and never label a change verified if tests did not exercise it.
- [ ] Test the local dashboard from a fresh install: starts on loopback, opens in a browser, displays results, handles an empty repo/errors, and shuts down cleanly.
- [ ] Test GitHub Action check and migration modes in disposable repositories. Confirm least-privilege permissions, SARIF behavior, PR body evidence and no automatic merge.
- [x] The Action has release tags (`v0.9.0`, then one per release, as immutable GitHub Releases); the docs pin `@v0.9.0`, and generated kit workflows pin the release that wrote them. The Marketplace listing is still open but isn't a v1 blocker.
- [ ] Resolve or clearly scope all known accuracy and migration gaps in `ROADMAP.md`; publish known limitations in docs.

### Website and content

- [ ] Pick one specific primary user and job-to-be-done for v1. Make the hero, demo and install path speak to that user rather than presenting every prototype capability equally.
- [ ] Replace placeholder examples with real Deprecify output and explain when the example is synthetic.
- [ ] Make the primary CTA work end to end: copy/install, repository, quickstart, and a first successful scan in under five minutes.
- [ ] Add a real screenshot/GIF/video of the local dashboard and CLI, with captions and accessible text. Capture from the released build.
- [ ] Publish benchmark methodology/results and at least one reproducible migration case. Add customer proof only when the person or organisation has agreed to be named.
- [ ] Ensure security/privacy statements exactly match the code and deployment path. Clarify local CLI vs GitHub Action vs optional LLM vs any future hosted service.
- [x] No unvalidated prices, logos, user counts, testimonials, funding/YC claims or customer affiliations on the site (checked 16 December 2026).
- [x] `CHANGELOG.md` and a GitHub Release for every version; the site links to the releases and to private vulnerability reporting.

### Cloudflare Pages release

- [x] Created the Pages project from the GitHub repository with Git integration; see [Cloudflare Git integration](https://developers.cloudflare.com/pages/configuration/git-integration/).
- [x] Set project root `website`, build `npm run build`, output `dist`, `NODE_VERSION=22`, production branch `main` (switched from `docs/readme-status` on 16 December 2026).
- [ ] Confirm preview deploys do not accidentally replace production and that production deploys are tied to the intended branch/commit.
- [x] Published to `https://deprecify.pages.dev` and smoke-checked the homepage, docs, provider, pricing and security routes, HTTPS and direct refresh.
- [ ] If using `deprecify.dev`, verify that the domain is registered to the founder/company, configure it in Cloudflare Pages and DNS, then test HTTPS and redirects. A repo `CNAME` file by itself does not provide a domain.
- [x] Removed the GitHub Pages workflow and verified that Cloudflare Pages is the only website deployment host in the repository.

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
4. **Cloudflare Pages:** complete. Connect a custom domain only after confirming ownership and DNS.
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
