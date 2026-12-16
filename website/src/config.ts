export const SITE_URL = "https://deprecify.pages.dev";
export const REPO_URL = "https://github.com/Deprecify-Labs/deprecify";
export const INSTALL_COMMAND = 'uv tool install "git+https://github.com/Deprecify-Labs/deprecify"';
// The same install with every optional extra; drop the ones you don't need.
export const INSTALL_EXTRAS_COMMAND =
  'uv tool install "deprecify[ui,ai,mcp] @ git+https://github.com/Deprecify-Labs/deprecify"';
// after the PyPI release these become: "pipx install deprecify" and 'pipx install "deprecify[ui,ai,mcp]"'
export const ISSUES_URL = `${REPO_URL}/issues/new`;
export const SECURITY_REPORT_URL = `${REPO_URL}/security/advisories/new`;
export const ROADMAP_URL = `${REPO_URL}/blob/main/ROADMAP.md`;
export const BENCHMARK_URL = `${REPO_URL}/blob/main/benchmarks/RESULTS.md`;
export const CONTRIBUTING_URL = `${REPO_URL}/blob/main/CONTRIBUTING.md`;
export const LICENSE_URL = `${REPO_URL}/blob/main/LICENSE`;
export const STATS = {
  providers: 108,
  deprecations: 151,
  kbProviders: 19,
  retiredModels: 328,
  recipes: 8,
  languages: 3,
  precision: "99.1%",
  benchmarkRepos: 57,
  tests: 511,
} as const;
