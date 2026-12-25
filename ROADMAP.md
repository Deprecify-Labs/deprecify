# Deprecify 2.0 roadmap

**A daily health check for your code, on your own computer.** Install one package, scan your
repository, and see what is breaking, what is unsafe and what is old. Then click **Fix it**, look at
the change in red and green, and open the pull request.

Free, open source and local. No account, and your code is never uploaded.

![The new Overview page: a health score of 60 out of 100 over a setting sun, the score over 90 days, the five most urgent problems, and problems by type](docs/design/overview.png)

*The design for version 2, with made-up data. It isn't built yet: the current release is 1.0.0.*
*Every screen is [below](#the-screens). Two designs can be clicked: download
[dashboard.html](docs/design/dashboard.html) or [website.html](docs/design/website.html) and open it
in a browser.*

**Contents:** [The six phases](#the-six-phases) ·
[All the features](#all-the-features) ·
[One theme](#one-theme-everywhere) ·
[The screens](#the-screens) ·
[Rules](#rules-that-dont-change) ·
[Phase 1](#phase-1-one-theme-and-the-new-dashboard) ·
[Phase 2](#phase-2-security-and-what-changed) ·
[Phase 3](#phase-3-fix-it) ·
[Phase 4](#phase-4-your-packages-and-licences) ·
[Phase 5](#phase-5-your-code-and-every-place-it-runs) ·
[Phase 6](#phase-6-the-website-explore-and-the-release) ·
[Everything to update](#everything-to-update) ·
[How we work](#how-we-work)

## The six phases

*Planned* means it doesn't exist yet. Dates are targets, not promises.

| Phase | What you get | Target | Status |
|---|---|---|---|
| [1. One theme and the new dashboard](#phase-1-one-theme-and-the-new-dashboard) | One look for everything, health score, one list of problems, deadlines, settings | 31 December 2026 | Built |
| [2. Security, and what changed](#phase-2-security-and-what-changed) | Known security problems, updated every day, and today against yesterday | 6 January 2027 | Built |
| [3. Fix it](#phase-3-fix-it) | Every changed file in red and green, tested, on a new branch, and a fix plan | 12 January 2027 | Built |
| [4. Your packages and licences](#phase-4-your-packages-and-licences) | Old and unused packages, licences, the interactive chart | 24 January 2027 | Built |
| [5. Your code, and every place it runs](#phase-5-your-code-and-every-place-it-runs) | Checks on your own code, code map, shared report, GitHub Actions, AI assistants | 1 February 2027 | Built |
| [6. The website, Explore and the release](#phase-6-the-website-explore-and-the-release) | The new website, the 12 Explore reports, a full example to try, 2.0.0 | 10 February 2027 | Planned |

After phase 3 there is a stop: people outside the project try it before phases 4 to 6 are built.

## All the features

| # | Feature | Today (1.0.0) | Phase |
|---|---|---|---|
| 1 | **One theme** for the dashboard, the reports and the website | Close, but not the same | 1, website in 6 |
| 2 | **Health score** out of 100, and what to fix to raise it | No | 1 |
| 3 | **One list of problems**, most urgent first, with search and filters | Deprecations only | 1 |
| 4 | **Shutdowns**: APIs and AI models that are about to stop working | Yes | 1, new design |
| 5 | **Services and AI** your code uses | Yes | 1, new design |
| 6 | **Deadlines**: every date in order, with today marked | Yes | 1, new design |
| 7 | **Search everything**: pages, packages, files and problems | No | 1 |
| 8 | **Ignore** a problem, with a reason and an end date | No | 1 |
| 9 | **Settings**: folders to skip, what uses the internet, ignored problems, AI key, colours | Folders and AI key | 1 |
| 10 | **Security problems** in your packages, and the version that fixes each | No | 2 |
| 11 | **Harmful packages**: known fake or dangerous ones | No | 2 |
| 12 | **Will it break?** The exact lines an upgrade breaks | For known changes | 2, wider in 4 |
| 13 | **History**: what changed since yesterday, and the score for a year | No | 2 |
| 14 | **`deprecify audit`**: everything the dashboard finds, in the terminal | No | 2, grows each phase |
| 15 | **Fix it**: see the change in every file, then save it to a new branch | In the terminal | 3 |
| 16 | **Tested before you see it**: your tests, before and after | In the terminal | 3 |
| 17 | **Help with the pull request**: the command, title and description to copy | For the GitHub Action | 3 |
| 18 | **Fix plan**: what to fix first, how much work it is, and the score after each step | No | 3 |
| 19 | **Outdated packages**, and how far behind you are | No | 4 |
| 20 | **Old Python, Node.js and Java** that get no more security updates | No | 4 |
| 21 | **Unused packages** you can remove | No | 4 |
| 22 | **Licences**: what you may do, what you must do, conflicts, your own rules, a notices file | No | 4 |
| 23 | **Package chart**: a ring chart you can click, a graph and a list | No | 4 |
| 24 | **Checks on your own code**: secret keys, unsafe queries, risky workflows | No | 5 |
| 25 | **Code map**: every file, coloured by its worst problem | No | 5 |
| 26 | **Report** you can share as one file | Deprecations only | 5 |
| 27 | **AI assistants** can ask Deprecify before they write code | Yes, for retired APIs | 5, adds the rest |
| 28 | **Daily check in GitHub Actions**, for all of the above | Yes, for deprecations | 5, adds the rest |
| 29 | **New website**: every page, with real screenshots of version 2 | Old look and pictures | 6 |
| 30 | **Explore**: 12 public projects, each shown in the new dashboard | Deprecations, old design | 6 |
| 31 | **Try it in the browser**: a full example, nothing to install | No | 6 |

**Everything else in 1.0 stays:** `scan`, `check`, `migrate`, `diff`, `apis`, `deprecations`, tests in
Docker, optional AI fixes with your own key, the check for AI agents, migration kits for API
providers, and sharing the dashboard with a team on your own server.

---

## One theme everywhere

Whoever comes from the website to the dashboard should feel that it's the same product. So there is
one theme, and it comes from the brand: **a sunset**, because a *sunset* is what people call the day
an API stops working.

| Part | Light, the one people see first | Night, for those who choose it |
|---|---|---|
| Menu and page tops | Navy `#0b1233` | Deeper navy `#080d28` |
| Page | Pale blue `#f4f7fd` | Navy `#0b1233` |
| Cards | White | Lifted navy `#131c49` |
| Text | Ink `#101a3a` | Near white `#f1f4ff` |
| Buttons and charts | Brand blue `#2b59ff` | Lighter blue `#3a66ff` |
| Critical, high, medium, low | Red, orange, gold, grey-blue | The same, lighter |
| Fine, or proved by tests | Green `#0a7a55` | Lighter green `#54d3a0` |

- **The score is a sun over the horizon.** The healthier the code, the higher it stands. It's the
  same sun as on the website's first screen and in the logo.
- **Colour means how serious something is.** Charts that only count things use one blue, so red
  always means *look here*.
- **The letters are the same everywhere:** Funnel Display for headings, Funnel Sans for text and
  JetBrains Mono for code. They come inside the package (three files, 76 KB), so nothing is loaded
  from other websites.
- **No black, no 3D, no decoration without a reason.** Calm, sharp and grown-up.

**Where it applies:** the dashboard on your computer, the website and all its pages, the 12 Explore
reports, the example to try, the report you share, the pictures in the README, the share picture,
the banners, and the video. The terminal uses the same four levels of seriousness.

**One source.** The colours and letters live in one file that the dashboard, the reports and the
website all use. A test fails when one of them differs.

---

## The screens

All data here is made up. The real pages follow this design; small things can change when real
repositories show that something doesn't fit.

**The dashboard, on your computer**

### Problems: the list, and the details beside it

The most important page. It says what is wrong, which lines break, and what the fix is.

![The Problems page: a list with filters by seriousness and type, and beside it the details of an outdated openai package, with the seven lines that will break](docs/design/problems.png)

**Security** is the same list, filtered to one type, so there is one place to look and not two.

![The Problems page filtered to security: a package that a crafted file can crash, the version that fixes it, and no break found](docs/design/security.png)

### Fix it: every changed file in red and green

![The Fix it page: five changed files, removed lines in red and added lines in green, and the tests before and after](docs/design/fix-it.png)

Then it helps you open the pull request yourself.

![After saving to a new branch: the command, the title and the description to copy](docs/design/open-pr.png)

### Fix plan and History

![The fix plan in four steps, with the score after each one](docs/design/fix-plan.png)

![History: the score over one year, and what changed it on each day](docs/design/history.png)

### Packages: chart, graph, list and services

![A ring chart: your app in the middle, then groups, packages, and what they bring in](docs/design/package-chart.png)

![Services and deadlines: what the code uses from OpenAI, Slack, Pinecone and Stripe, and every date in order with today marked](docs/design/services.png)

### Licences

![Licences: who uses the app, the result for each package, and what one licence allows and asks](docs/design/licences.png)

### Code map

![The code map: a bigger box means more code, and the colour shows the worst problem in the file](docs/design/code-map.png)

### Settings, night colours and phones

![Settings: what uses the internet, folders to skip, ignored problems, and AI fixes](docs/design/settings.png)

![The Overview page in night colours: navy, not black](docs/design/night.png)

![The Overview, Fix it and Packages pages on a phone, with the menu at the bottom](docs/design/phone.png)

**The website, on Cloudflare Pages**

### Landing page

![The first screen: "Know what will break your app, and fix it first", with the sun setting behind the dashboard](docs/design/website-home.png)

<details>
<summary><b>The whole landing page, from top to bottom</b></summary>

![Six kinds of problem, Fix it, the next deadlines, packages and licences, where it runs, 12 projects, privacy, questions](docs/design/website-home-long.png)

</details>

### Explore, and a project's report

![Explore: a card for each project with its score, problems and next deadline](docs/design/website-explore.png)

![One project's report, in the same dashboard that people run at home](docs/design/website-report.png)

### Try it in the browser

![The whole example dashboard on the website, Fix it included](docs/design/website-try-it.png)

### Docs, Providers and Security

![Docs: install, open the dashboard, fix the first problem](docs/design/website-docs.png)

![Providers: migration kits and the check for AI agents](docs/design/website-providers.png)

![Security: everything that uses the internet, and what leaves your computer](docs/design/website-security.png)

---

## Rules that don't change

- **Your code never leaves your computer.** The dashboard answers only on this computer.
- **Say what leaves, before it leaves.** The daily security list is a download: it sends nothing
  about you. Looking up the newest version or a licence asks PyPI, npm or Maven Central about a
  package by name, as `pip` and `npm` do. That can be turned off, and private packages are skipped.
- **`scan` and `check` stay offline**, as they are today.
- **"Unknown" is an answer.** Without enough information, Deprecify says so. It says "no break
  found", never "safe".
- **A person decides.** Nothing is written until you click, never to your own branch, and nothing
  is ever merged for you.
- **Few false alarms.** A check ships only when at least 95 of 100 findings are right, checked by
  hand on real public repositories.
- **2.0 keeps what 1.0 promised.** Commands, options, exit codes, JSON, SARIF, the GitHub Action
  and `--kb` files keep working. 2.0 adds to them.
- **No old pictures.** Every public screenshot shows the real version 2, made by a script.

---

## Phase 1: one theme and the new dashboard

**Goal:** open the dashboard and know in ten seconds how healthy the code is and what to do first.

**The theme**

- [x] The colours, letters and sizes from [One theme everywhere](#one-theme-everywhere) in one file,
      with the test that keeps the dashboard and the reports the same (the website in phase 6).
- [x] The fonts come with the package, with their licence (SIL Open Font License) in `NOTICE`.
- [x] Light first, with night colours, or the same as the computer.

**What we build**

- [x] One shape for every kind of problem: how serious, what kind, which file and line, why it
      matters, what fixes it, and whether it breaks your code. Every later phase fills the same list.
- [x] The health score:
  - a critical problem counts 8 points, a high one 4, medium 2 and low 1;
  - the score is `100 × e^(−points / 100)`: it falls fast at first, then slower. Taking the points
    straight from 100 gave 0 to five of the 12 Explore projects, which helps nobody. This way they
    get between 7 and 78, and every fix still raises the score;
  - low and medium problems have a limit, so many small things can't hide one big one;
  - problems in tests, examples and docs count a quarter of problems in the app's own code, and so
    do packages that are only for development or that another package brings in (phase 2);
  - shows what to fix to raise it.
- [x] **Overview:** the score, critical problems, the first five things to fix, and problems by type.
- [x] **Problems:** a list with search, and filters by seriousness and type. Click one to see the
      details beside it, with the code around each place. Keys next to it stay hidden.
- [x] **Services and deadlines:** what your code talks to and where, and every date in order.
- [x] **Search everything** with ⌘K or Ctrl+K: pages, packages, files and problems.
- [x] **Ignore** a problem for 30 days, 90 days or until it changes, with a reason. The choice is
      saved in a small file in the repository, so a team shares it.
- [x] **Settings:** what uses the internet, folders to skip, ignored problems, the AI key, and colours.
- [x] Every scan is saved on this computer, so History has data from the first day.
- [x] **The dashboard can open a saved report.** Explore, the example on the website and the report
      you share are then the real dashboard, not three copies that get old.
- [x] `pipx install deprecify` includes the dashboard. `deprecify[ui]` keeps working.
- [x] The old dashboard is removed, with its 3D tower and coloured tiles.
- [x] The small fixes that were waiting: the pull request title decides the release size, clearer
      pull request text, and corrected links in the docs.

**How it behaves**

- The menu stays on the left, becomes icons on a small window, and moves to the bottom on a phone.
- The main button is always in the same place.
- Works with a keyboard and a screen reader. No scripts, fonts or styles from other websites.

**Done when**

- [x] The score spreads out sensibly on the 57 benchmark repositories: not all 0, not all 100.
- [x] Every page works at desktop, tablet and phone width, in light and in night colours, and all text
      is easy to read (contrast of at least 4.5 to 1).
- [x] Everything the old dashboard could do has a place in the new one.
- [x] An empty folder, a folder it can't read and a very large repository all give a clear page.
- [x] The 12 Explore projects open in the new dashboard on this computer.

## Phase 2: security, and what changed

**Goal:** every morning, know whether a new public security problem affects this repository.

**How the daily data works**

```mermaid
flowchart LR
    OSV["OSV.dev<br/>public security data"] -->|every night| JOB["GitHub Actions<br/>makes a small file"]
    JOB --> REL["GitHub release<br/>file and checksum"]
    REL -->|once a day| PC["Your computer<br/>the check runs here"]
```

- **It keeps every year, not only the last 365 days.** On 25 December 2026, about half of the known
  problems in Python packages, and 84% of those in Java packages, were more than a year old. An old
  problem is still dangerous to somebody who has the old version.
- It is about 4 MB to download for Python, JavaScript and Java together.
- It is stored as a release file, never as a commit, so the repository stays small.
- The sources are credited, as their licences ask: GitHub Advisory Database and PyPI Advisory
  Database (CC BY 4.0), and OpenSSF Malicious Packages (Apache 2.0).

**What we build**

- [x] The nightly job, and the download with its checksum. If the data is more than three days old,
      the dashboard says so. (The job runs, and the download works, once this is on `main`.)
- [x] **Security problems:** each package with a known problem, how serious it is, and the lowest
      version that fixes it. It covers packages that your packages bring in, when a lockfile lists them.
- [x] **Harmful packages** are always critical.
- [x] **Where it's used:** the files that import the package. The public data almost never names the
      unsafe function (6 of 14,526 Python entries), so we say "used in 2 places", never "you are in
      danger".
- [x] **Will it break?** for each fix: *these lines break*, *no break found* or *unknown*.
- [x] **History:** today against yesterday, the score for 30 days, 90 days or a year, and what
      moved it. Click a day to see why.
- [x] `deprecify audit`: the same results in the terminal, as JSON and as SARIF.

**Done when**

- [x] On 100 packages picked at random, the results match what OSV.dev answers for the same versions.
- [x] It works offline with yesterday's file, and refuses a file whose checksum is wrong.
- [x] A test proves that the download sends nothing about the repository.

## Phase 3: Fix it

**Goal:** from a problem to a pull request without writing the change yourself.

**How it works**

1. Click **Fix it**. Deprecify makes the change on a copy of the code.
2. It runs your tests before and after, in Docker with no internet.
3. You see every changed file, with added lines in green and removed lines in red.
4. Click **Save to a new branch**. Your own branch and your unsaved work aren't touched.
5. Copy the command, title and description, and open the pull request yourself.

Deprecify never needs access to a GitHub account. One-click opening can come after 2.0.

**What we build**

- [x] The Fix it screen: a list of files with the lines added and removed, and each file's change.
- [x] Today's 8 recipes, available from the dashboard.
- [x] A new automatic fix for simple cases: raise a version, in the manifest and the lockfile.
- [x] Clear words when there is no Docker or there are no tests: *not tested*, never *safe*.
- [x] Unused packages are removed automatically, after the same tests.
- [x] Steps to follow by hand when no recipe exists. AI fixes stay off until you add your own key and
      a spending limit.
- [x] New recipes, starting with the problems that the benchmark repositories have most often.
- [x] **Fix plan:** failing things first, risky things last, with the work it takes and the score after
      each step.

**Done when**

- [x] Every recipe runs from the dashboard on a real public repository.
- [x] Saving is tested with unsaved work, a branch name that already exists, and a folder without Git.
- [x] A change that breaks a test can't be saved as tested.

### Stop: ten people try it

Before phase 4 starts, ten developers outside the project run it on their own code. Anyone can,
once phase 3 is on the branch:

```bash
pipx install "git+https://github.com/Deprecify-Labs/deprecify@release/v2"
```

We ask three things: did it find something real, was anything wrong, and would you run it again next
week? What they say can change phases 4 to 6.

## Phase 4: your packages and licences

**Goal:** know what the app is built on, and what each part asks of you.

**What we build**

- [x] **Outdated packages:** your version, the newest one, and how far behind that is.
- [x] **Old runtimes:** Python, Node.js and Java versions that get no more security updates, with
      dates from each project's own page.
- [x] **Unused packages:** installed, but never imported. Tools that run from the command line or a
      settings file are recognised, so they aren't reported.
- [x] **Will it break?** for more packages: compare the old and new package on this computer, and
      look for the names your code uses. The packages are read, never run.
- [x] **Licences:**
  - one question, *Who uses your app?* Only my team, people on our website, or people who install it;
  - for each licence: what you can do, what you must do, and *allowed*, *needs a look* or *conflict*;
  - your own rule for a licence: allow, review or block;
  - licences that come in through another package;
  - a notices file to ship with your app;
  - always marked as a guide, not legal advice.
- [x] **Package chart:** a ring chart with your app in the middle, then groups, packages, and what
      they bring in. A bigger slice means more of your files use it. Click to zoom, and colour it by
      health or by licence. Also a graph and a list.

**Done when**

- [x] Licences are right for 100 packages checked by hand, and a missing one says *unknown*.
- [x] Unused packages pass the 95 of 100 rule. If they don't, they ship marked as *maybe*.
- [x] The chart stays readable with 5 packages and with 500.

## Phase 5: your code, and every place it runs

**Goal:** finish the audit, and give the same answer in the dashboard, the terminal, a shared report,
GitHub Actions and an AI assistant.

**What we build**

- [x] **Checks on your own code**, a few that are nearly always right:
  - secret keys written in files, which are never shown in full;
  - database queries built from user text;
  - security checks that are switched off, such as `verify=False`;
  - GitHub workflows that use code which can change, or that run text from anybody.
- [x] **Code map:** a bigger box means more code, and the colour shows the worst problem.
- [x] **Report:** one HTML file for a manager or a customer, in the same theme, with no code in it
      unless you ask.
- [x] **`deprecify audit`** covers every kind of problem, as text, JSON, SARIF and Markdown.
- [x] **GitHub Action:** the new checks every day and on each pull request, with one comment. They
      are off by default, so nobody's build starts to fail.
- [x] **AI assistants** can ask about security problems, harmful packages and licences too.
- [x] **For a team:** the shared dashboard behind a password, in the same Docker image as today.

**Done when**

- [x] Every check on your own code passes the 95 of 100 rule. One that doesn't isn't shipped.
- [x] A secret key found in the code never appears in full: not in the dashboard, a report, a log, an
      answer to an assistant, or a pull request.
- [x] The dashboard, terminal, report, Action and assistant give the same results for one repository.

## Phase 6: the website, Explore and the release

**Goal:** show version 2 everywhere, in one look, and release 2.0.0.

### 6a. Explore: 12 projects in the new dashboard

Today Explore lists what 12 public projects use that is retired. In version 2, each report opens in
the same dashboard that people run at home.

The projects: `simonw/llm`, `chroma-core/chroma`, `mckaywrigley/chatbot-ui`, `mem0ai/mem0`,
`microsoft/autogen`, `Significant-Gravitas/AutoGPT`, `openai/openai-cookbook`,
`openai/openai-agents-python`, `openai/openai-agents-js`, `anthropics/anthropic-quickstarts`,
`langchain4j/langchain4j-examples` and `jamesturk/scrapeghost`.

- [ ] **The Explore page:** a card for each project with its score, problems by type, languages, and
      what changed since last week. Sort and filter the cards.
- [ ] **Each report, in the new dashboard:** Overview, Problems, Packages with the ring chart,
      services, licences, code map, fix plan and history.
- [ ] **All 12 are scanned again** with version 2, at their newest commits, and checked by a person.
- [ ] **The weekly job** (`tools/explore.py` and its workflow) makes the new reports, and keeps each
      week's score, so History grows.
- [ ] **What stays:** the exact commit, links to the line on GitHub, own code counted apart from
      tests, examples and docs, no code copied, and a way to report a mistake or ask to be removed.
- [ ] **Fix it** needs lines of code, so public projects show the command to run instead. The whole
      Fix it screen is in our own example, below.

Fairness to other people's projects:

- [ ] **Weaknesses in a project's own code are never published**, and neither are secret keys. If we
      find one, we tell that project privately, through its security contact.
- [ ] Only security problems that are already public are shown, each with a link to its source.
- [ ] Licences are listed without a *conflict*, because we don't know who uses their app.
- [ ] The page says that the score is a measure of upkeep on one day, not a grade of the project.

### 6b. Try it in the browser

- [ ] The example project `deprecify-demo` gets one of every kind of problem, with made-up keys.
- [ ] Its saved report opens on the website as the full dashboard, Fix it included.
- [ ] It's clearly marked as an example, and nothing has to be installed.

### 6c. The website, with new screenshots

- [ ] **A script takes the screenshots** from the real dashboard and the example project
      (`tools/dashboard_images.py`), so they can be made again after every change.
- [ ] **The theme** from phase 1, on every page. The 3D tower and the coloured tiles go.
- [ ] **Landing page**, from top to bottom:
  - the first screen: *Know what will break your app, and fix it first*, the sun setting behind the
    real dashboard, the install command, and *Try the example*;
  - six kinds of problem: click one, and the dashboard beside it shows it;
  - Fix it, in red and green;
  - the next shutdowns, counting down from the real list;
  - packages, licences, code map and history;
  - the four places it runs: your computer, the terminal, GitHub Actions and your AI assistant;
  - the 12 Explore projects;
  - what leaves your computer, and accuracy, measured again for the new checks;
  - questions and answers, and the install command once more.
- [ ] **Docs:** install, the dashboard, Fix it, ignoring a problem, `audit`, GitHub Actions, AI
      assistants, what it checks, and every command.
- [ ] **Providers:** migration kits and the check for AI agents, with an example of each.
- [ ] **Security:** a table of everything that uses the internet, and what leaves your computer.
- [ ] "Page not found", the menu and the footer follow the same look.
- [ ] Every page works on a phone, loads fast, and has a correct title, description and share picture.

### 6d. Release 2.0.0

- [ ] Every command, option and output that 1.0 promised passes its old tests, unchanged.
- [ ] It installs and runs on Linux, macOS and Windows, with Python 3.12 and 3.14.
- [ ] The 57 benchmark repositories (23,800 files) still scan in minutes, not hours. Today's checks
      take about 100 seconds for all of them.
- [ ] A security review of the new parts: saving a branch, the download, and reading packages.
- [ ] Every line in [Everything to update](#everything-to-update) is ticked.
- [ ] The website is looked at on its preview address before the merge, on a computer and a phone.
- [ ] `docs/design/` is removed, because real screenshots replace it.

---

## Everything to update

Nothing is finished while an old picture or an old sentence is still public.

### In this repository: goes live with the merge

**The dashboard and the reports**

- [ ] The theme file and the three fonts, used by the dashboard, the reports and the website
- [ ] `src/deprecify/ui/`: the new dashboard, with its page title, icon and search
- [ ] `src/deprecify/output/`: the HTML reports get the same theme, and the terminal, JSON, SARIF and
      Markdown reports get the new kinds of problem
- [ ] The pull request comment and job summary that the GitHub Action writes
- [ ] `Dockerfile`: the dashboard that a team shares on its own server
- [ ] The MCP server: its tools and their descriptions
- [ ] `tools/smoke_install.py` and the CI workflow: they install the package and open the new dashboard

**The website**

- [ ] Landing page: every section in [phase 6](#6c-the-website-with-new-screenshots)
- [ ] Explore: the cards, the 12 reports, and "How these are made"
- [ ] Try it: the new page with the full example
- [ ] Docs: install, dashboard, `audit`, Fix it, licences, daily data, ignoring a problem, settings
- [ ] Providers: migration kits, the check for AI agents, and the numbers
- [ ] Security: what runs where, with the daily download and the package lookups
- [ ] Menu, footer, "page not found", titles and descriptions, `sitemap.xml`
- [ ] `website/public/dashboard.webp`: a real screenshot of version 2
- [ ] `website/public/og.jpg`: the share picture, with the new dashboard
- [ ] `website/public/tower.webp` and the 3D tower: removed, with the code that draws it
- [ ] `website/src/config.ts`: every number, counted again
- [ ] `website/README.md`: the new look, and where the site is published from

**The words and pictures in the repository**

- [ ] `README.md`: the top picture, three dashboard pictures, the diagram and the text
- [ ] `docs/images/`: all five pictures, made again
- [ ] `docs/GUIDE.md`: new commands, the dashboard, and what 2.0 promises
- [ ] `docs/LIMITATIONS.md`: what each new check can't see
- [ ] `docs/ARCHITECTURE.md`: the new parts, and the daily data
- [ ] `SECURITY.md` and `NOTICE`: the new download, and credit for the security data and the fonts
- [ ] `CONTRIBUTING.md`, the issue forms and `CHANGELOG.md`: how to add or correct a check, and the
      2.0.0 notes
- [ ] `benchmarks/RESULTS.md`: accuracy and speed of the new checks
- [ ] `pyproject.toml` and `action.yml`: the descriptions people see on PyPI and the Marketplace
- [ ] `docs/brand/`: the colours of the new dashboard, the four banners and the short texts
- [ ] `tools/brand_images.py`, `tools/website_data.py`, `tools/explore.py` and the weekly workflow:
      they make the new pictures, numbers and reports

### Outside this repository: by hand, on release day

- [ ] The GitHub description, topics and share picture of this repository
- [ ] The GitHub Marketplace page
- [ ] The organisation's profile page
- [ ] The example repository, `deprecify-demo`
- [ ] A new video, because the current one shows the old dashboard
- [ ] The banners and descriptions on Deprecify's own accounts

---

## How we work

- **One branch, `release/v2`, for all six phases.** A commit at the end of each phase keeps the
  work safe. The pull request is squash-merged, so `main` gets **one commit** for version 2.
- That pull request's title ends in `[major]`, which makes the release 2.0.0.
- **One merge updates everything:** the package, the website and Explore go live together.
- A draft pull request is opened after phase 1, so the full checks run on every push.
- `main` is merged into `release/v2` at the end of each phase, to bring in new deprecation data.
- Until then, 1.0 keeps getting new data from `main`.
- **Each phase updates its own part of the guide**, so the docs aren't left to the end.
- **Each phase ends the same way:** every test passes in a fresh copy of the repository, and the 12
  Explore projects are scanned again to see what the new checks get wrong.

## Not in 2.0

Good ideas that wait until people ask for them:

- Opening the pull request with one click, and any hosted or paid service.
- More languages: Go, C#, Ruby and others.
- Scanning containers and servers.
- Comparing the answers of two AI models.

## Risks

| Risk | What we do about it |
|---|---|
| Too many problems shown, so people give up | The most urgent first, a fix plan, and the 95 of 100 rule |
| Fix it covers few cases: 8 recipes today | Version changes are automatic, and new recipes follow real use |
| The security data stops or changes | Yesterday's file keeps working, and the dashboard shows its age |
| "No break found" is wrong | Your tests run too, and *unknown* is used when in doubt |
| Explore upsets the people behind a project | Only public facts, private reports for the rest, and removal on request |
| Everything ships together, and late | Every phase works by itself, so 2.0 can ship with fewer phases |
