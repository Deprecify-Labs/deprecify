# Deprecify website (`deprecify.pages.dev`)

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

This runs TypeScript project references (`tsc -b`) and builds the static bundle with Vite into `dist/`. Cloudflare Pages uses the root `index.html` as the single-page app fallback; do not add a top-level `404.html`. Static files from `public/` (`favicon.svg`, `robots.txt`, and `sitemap.xml`) are copied into `dist/` automatically.

To preview the production build locally:

```bash
npm run preview
```

## Deploying to Cloudflare Pages

The site is deployed through Cloudflare Pages Git integration from the `docs/readme-status` branch. Build settings: repository root `website`, build command `npm run build`, output directory `dist`, Node.js 22. Production URL: `https://deprecify.pages.dev`. A custom domain can be connected from the Pages project settings after its DNS is configured.

## Updating site configuration (`src/config.ts`)

All changeable URLs, commands, and figures live in `src/config.ts`:

- **`INSTALL_COMMAND`** and **`INSTALL_EXTRAS_COMMAND`**: the PyPI install (`pipx install deprecify`), used by every install block across the site.
- **`STATS`**: Every quantitative figure shown across the site (`providers`, `deprecations`, `kbProviders`, `retiredModels`, `recipes`, `languages`, `precision`, `benchmarkRepos`, `tests`) is read from `STATS`. Update the numbers there and rebuild to keep every page consistent.

## The look

White, with the colours of a sunset: the day an API stops working. Coral is past its sunset,
amber is close, blue is Deprecify's work, green is proved by tests. The tokens are at the top of
`src/styles/index.css`. There is no dark theme.

- **The 3D tower** is `src/three/tower.ts` (three.js, loaded after the page), with its calls and
  dates in `src/three/blocks.ts`. `public/tower.webp` stands in for it without WebGL.
- **The home page's sections** are in `src/sections/`.
- **The timeline** reads `src/content/deadlines.json`, written by `tools/website_data.py`.
- **Motion** follows the visitor's reduced-motion setting.
