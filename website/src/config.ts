export const REPO_URL = "https://github.com/Deprecify-Labs/deprecify";
export const INSTALL_COMMAND = 'pipx install deprecify';
// The same install with every optional extra; drop the ones you don't need.
export const INSTALL_EXTRAS_COMMAND = 'pipx install "deprecify[ui,ai,mcp]"';
export const ISSUES_URL = `${REPO_URL}/issues/new`;
export const SECURITY_REPORT_URL = `${REPO_URL}/security/advisories/new`;
export const CHANGELOG_URL = `${REPO_URL}/blob/main/CHANGELOG.md`;
export const LIMITATIONS_URL = `${REPO_URL}/blob/main/docs/LIMITATIONS.md`;
export const BENCHMARK_URL = `${REPO_URL}/blob/main/benchmarks/RESULTS.md`;
export const CONTRIBUTING_URL = `${REPO_URL}/blob/main/CONTRIBUTING.md`;
export const LICENSE_URL = `${REPO_URL}/blob/main/LICENSE`;
// The day the numbers in STATS were last counted from the knowledge base; update with them.
export const STATS_AS_OF_TEXT = '18 December 2026';
export const KNOWS_URL = `${REPO_URL}/blob/main/docs/GUIDE.md#what-deprecify-check-knows`;
export const STATS = {
  providers: 108,
  deprecations: 153,
  kbProviders: 19,
  retiredModels: 330,
  recipes: 8,
  languages: 3,
  precision: "99.1%",
  benchmarkRepos: 57,
  tests: 701,
} as const;
