# Deprecify website (`deprecify.dev`)

Marketing and documentation website for [Deprecify](https://github.com/Deprecify-Labs/deprecify), kept in this repository under `website/`. It is built with Vite, React 19, TypeScript, Tailwind CSS v4, React Router, and Motion.

No backend, no cookies, no analytics, no third-party requests, and self-hosted fonts (`@fontsource-variable/inter` and `@fontsource-variable/jetbrains-mono`).

## Run and check locally

```bash
npm ci
npm test
npm run lint
npm run build
npm run dev
```

Run these commands from `website/`. The development server is bound to `127.0.0.1:3000`.

## Building for production

```bash
npm ci
npm run build
```

This runs TypeScript project references (`tsc -b`), builds the static bundle with Vite into `dist/`, and runs `scripts/spa-fallback.mjs` to copy `dist/index.html` to `dist/404.html` for GitHub Pages single-page app routing. Static files from `public/` (`CNAME`, `favicon.svg`, `robots.txt`, `sitemap.xml`, `.nojekyll`) are copied into `dist/` automatically.

To preview the production build locally:

```bash
npm run preview
```

## Deploying to GitHub Pages

1. In the `Deprecify-Labs/deprecify` repository settings under **Pages**, set the source to **GitHub Actions**.
2. Push a change to `website/` on `main`, or run the `Deploy website` workflow manually. The root workflow builds this folder with Node 22 and deploys `website/dist/`.
3. Configure the custom domain as `deprecify.dev` (matching `website/public/CNAME`) and confirm DNS and HTTPS in GitHub Pages.

## Updating site configuration (`src/config.ts`)

All changeable URLs, commands, and figures live in `src/config.ts`:

- **`WAITLIST_URL`**: Currently `""`. When empty, every `WaitlistButton` renders disabled with the label `"Waitlist opens soon"`. Set this to your waitlist form URL (such as a Tally or Google Form) to enable the button and open the form in a new tab.
- **`INSTALL_COMMAND`**: Currently `'uv tool install "git+https://github.com/Deprecify-Labs/deprecify"'`. Once Deprecify is published on PyPI, change this to `'pipx install deprecify'` to update every install block across the site.
- **`STATS`**: Every quantitative figure shown across the site (`providers`, `deprecations`, `kbProviders`, `retiredModels`, `recipes`, `languages`, `precision`, `benchmarkRepos`, `tests`) is read from `STATS`. Update the numbers there and rebuild to keep every page consistent.
