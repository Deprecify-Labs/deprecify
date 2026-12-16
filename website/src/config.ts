export const SITE_URL = "https://deprecify.dev";
export const REPO_URL = "https://github.com/Deprecify-Labs/deprecify";
export const WAITLIST_URL = ""; // set to the waitlist form (Tally / Google Form) when it exists
export const INSTALL_COMMAND = 'uv tool install "git+https://github.com/Deprecify-Labs/deprecify"';
// after the PyPI release this becomes: "pipx install deprecify"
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
  tests: 510,
} as const;
