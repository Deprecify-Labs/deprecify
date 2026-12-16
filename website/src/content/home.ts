import { STATS } from '../config';

export interface TerminalTabItem {
  id: string;
  label: string;
  lines: string[];
}

// Real output of the deprecify CLI, captured on 16 December 2026 from a two-file sample app
// (app.py calling openai.ChatCompletion, requirements.txt pinning openai==0.28.1). Only the
// temporary folder's path is shortened to ./my-app. Recapture when the output changes.
export const CHECK_TERMINAL_LINES: string[] = [
  "$ deprecify check ./my-app",
  "Checked 1 file (1 Python) in ./my-app",
  "against 151 deprecations, as of 16 Dec 2026.",
  "",
  "OVERDUE (1)",
  "  ✖ Module-level API classes such as openai.ChatCompletion were removed in openai 1.0",
  "    openai · removed 6 Nov 2023 (1136 days ago)",
  "    Your version: openai 0.28.1 (requirements.txt): works with the version you pin, and breaks when you upgrade to 1.0.0 or later",
  "    Replace with: Create a client and call its resources: client = OpenAI(); client.chat.completions.create(...).",
  "    Source: https://github.com/openai/openai-python/discussions/742",
  "      app.py:7  openai.ChatCompletion.create",
  "",
  "1 deprecation affects this code: 1 overdue.",
];

export const MIGRATE_TERMINAL_LINES: string[] = [
  "$ deprecify migrate ./my-app",
  "Migrating ./my-app with model-ids, openai-python-v1, openai-node-v4, langchain-classic, pinecone-v3-client, slack-files-upload-v2, huggingface-repo-settings, aws-java-sdk-s3-v2",
  "",
  "--- a/app.py",
  "+++ b/app.py",
  "@@ -1,8 +1,10 @@",
  "+import os",
  " import openai",
  " ",
  " openai.api_key = \"set-from-env\"",
  "+client = openai.OpenAI(api_key=openai.api_key or os.environ.get(\"OPENAI_API_KEY\", \"\"))",
  " ",
  " ",
  " def summarise(text, model):",
  "-    reply = openai.ChatCompletion.create(model=model, messages=[{\"role\": \"user\", \"content\": text}])",
  "-    return reply[\"choices\"][0][\"message\"][\"content\"]",
  "+    reply = client.chat.completions.create(model=model, messages=[{\"role\": \"user\", \"content\": text}])",
  "+    return reply.choices[0].message.content",
  "",
  "--- a/requirements.txt",
  "+++ b/requirements.txt",
  "@@ -1 +1 @@",
  "-openai==0.28.1",
  "+openai>=1,<2.34",
  "",
  "2 files would change. Run again with --apply to write them.",
];

export const VERIFY_TERMINAL_LINES: string[] = [
  '$ deprecify migrate ./my-app --verify --apply',
  '',
  '  ✔ verified      nothing newly fails, and passing tests ran the changed code',
  '  ● needs review  no test ran this change',
  '  ✖ breaks tests  left out, never written',
  '',
  '# tests run in Docker: no network, no host environment',
];

export const HERO_TERMINAL_TABS: TerminalTabItem[] = [
  { id: 'check', label: 'check', lines: CHECK_TERMINAL_LINES },
  { id: 'migrate', label: 'migrate', lines: MIGRATE_TERMINAL_LINES },
  { id: 'verify', label: 'verify', lines: VERIFY_TERMINAL_LINES },
];

export interface StatStripItem {
  value: number;
  suffix?: string;
  decimals?: number;
  display: string;
  label: string;
}

export const STATS_STRIP_ITEMS: StatStripItem[] = [
  {
    value: STATS.providers,
    display: String(STATS.providers),
    label: 'API providers detected',
  },
  {
    value: STATS.deprecations,
    display: String(STATS.deprecations),
    label: 'sourced deprecations',
  },
  {
    value: STATS.retiredModels,
    display: String(STATS.retiredModels),
    label: 'retired AI model IDs',
  },
  {
    value: STATS.recipes,
    display: String(STATS.recipes),
    label: 'tested migration recipes',
  },
  {
    value: STATS.languages,
    display: String(STATS.languages),
    label: 'languages: Python, JS/TS, Java',
  },
  {
    value: parseFloat(STATS.precision),
    suffix: '%',
    decimals: 1,
    display: STATS.precision,
    label: `precision on ${STATS.benchmarkRepos} open-source repos`,
  },
];

export interface StepItem {
  id: string;
  number: string;
  title: string;
  icon: 'ScanSearch' | 'CalendarClock' | 'Wand2' | 'ShieldCheck' | 'GitPullRequest';
  description: string;
  command: string;
  language: 'bash' | 'yaml';
}

export const GITHUB_ACTION_SNIPPET = `- uses: actions/checkout@v7
- uses: Deprecify-Labs/deprecify@v0.9.0
  with: {mode: migrate}`;

export const HOW_IT_WORKS_STEPS: StepItem[] = [
  {
    id: 'scan',
    number: '1',
    title: 'Scan',
    icon: 'ScanSearch',
    description: `Reads your code's syntax tree without running it. Finds every SDK call and raw HTTP call to ${STATS.providers} providers, plus the versions in your manifests and lockfiles.`,
    command: 'deprecify scan',
    language: 'bash',
  },
  {
    id: 'check',
    number: '2',
    title: 'Check',
    icon: 'CalendarClock',
    description: `Matches what it found against ${STATS.deprecations} sourced deprecations. Each finding says how soon it breaks, whether your pinned version is affected, what replaces it, and links the provider's notice.`,
    command: 'deprecify check --fail-on overdue',
    language: 'bash',
  },
  {
    id: 'migrate',
    number: '3',
    title: 'Migrate',
    icon: 'Wand2',
    description:
      "Rewrites the code with tested recipes that keep your formatting and comments. A file it can't fully migrate is left as it was, with a note.",
    command: 'deprecify migrate --apply',
    language: 'bash',
  },
  {
    id: 'verify',
    number: '4',
    title: 'Verify',
    icon: 'ShieldCheck',
    description:
      'Runs your tests before and after, in Docker with no network. Each change is labelled verified, needs review or breaks tests, and a change that breaks a test is never written.',
    command: 'deprecify migrate --verify',
    language: 'bash',
  },
  {
    id: 'pull-request',
    number: '5',
    title: 'Pull request',
    icon: 'GitPullRequest',
    description:
      "The GitHub Action opens one pull request per migration, with the provider's notice and the test results. It never merges anything.",
    command: GITHUB_ACTION_SNIPPET,
    language: 'yaml',
  },
];

export interface UrgencyBucket {
  label: string;
  tone: 'overdue' | 'soon' | 'soon-light' | 'info' | 'neutral';
}

export const URGENCY_BUCKETS: UrgencyBucket[] = [
  { label: 'Overdue', tone: 'overdue' },
  { label: 'Within 30 days', tone: 'soon' },
  { label: 'Within 90 days', tone: 'soon-light' },
  { label: 'Later', tone: 'info' },
  { label: 'No date set', tone: 'neutral' },
];

export interface RecipeItem {
  id: string;
  description: string;
  languages: ('Python' | 'JS/TS' | 'Java')[];
}

export const MIGRATION_RECIPES: RecipeItem[] = [
  {
    id: 'model-ids',
    description: 'Retired model IDs to the replacement their provider names.',
    languages: ['Python', 'JS/TS', 'Java'],
  },
  {
    id: 'openai-python-v1',
    description: 'openai 0.x to 1.x: client calls, response objects, errors and test mocks.',
    languages: ['Python'],
  },
  {
    id: 'openai-node-v4',
    description: 'openai (Node) v3 to the current client: method paths and response bodies.',
    languages: ['JS/TS'],
  },
  {
    id: 'langchain-classic',
    description: 'LangChain 1.0: import moved modules from langchain_classic.',
    languages: ['Python'],
  },
  {
    id: 'pinecone-v3-client',
    description: 'Pinecone v3: pinecone.init() to a Pinecone client.',
    languages: ['Python'],
  },
  {
    id: 'slack-files-upload-v2',
    description: 'Slack: files_upload to files_upload_v2.',
    languages: ['Python'],
  },
  {
    id: 'huggingface-repo-settings',
    description: 'huggingface_hub 1.0: update_repo_visibility to update_repo_settings.',
    languages: ['Python'],
  },
  {
    id: 'aws-java-sdk-s3-v2',
    description: 'AWS SDK for Java 1.x to 2.x, for S3: the client, common calls and exceptions.',
    languages: ['Java'],
  },
];

export const MEASURED_STATS = [
  {
    value: `${STATS.precision} precision`,
    description: `337 of 340 sampled uses correct, across ${STATS.benchmarkRepos} open-source repositories pinned to exact commits.`,
  },
  {
    value: '37 of 37 tests',
    description:
      'scrapeghost moved from openai 0.x to 1.x with no hand edits: all 37 of its offline tests passed before and after (its live API tests are left out). Reproduce with benchmarks/migrate_real.py.',
  },
  {
    value: `${STATS.tests} tests`,
    description: 'Every knowledge-base entry runs against real code in CI.',
  },
] as const;

export const PRIVATE_BY_DESIGN_ITEMS = [
  {
    title: 'Read, never run',
    description: 'The scanner parses code; it never imports or executes it.',
    icon: 'FileCode2' as const,
  },
  {
    title: 'No network for scan and check',
    description: 'The knowledge base ships inside the package.',
    icon: 'WifiOff' as const,
  },
  {
    title: 'Tests in a sandbox',
    description: 'Docker, no network, no host environment, secrets files not copied.',
    icon: 'Box' as const,
  },
  {
    title: 'Your key, your bill',
    description:
      'AI fixes are opt-in, priced before they are sent, and capped. Keys are never printed or written to files.',
    icon: 'KeyRound' as const,
  },
];

export interface ComparisonRow {
  tool: string;
  does: string;
  cannotDo: string;
  highlighted?: boolean;
}

export const COMPARISON_ROWS: ComparisonRow[] = [
  {
    tool: 'Dependabot, Renovate',
    does: 'Bump dependency versions',
    cannotDo: 'Rewrite the code the new version breaks',
  },
  {
    tool: 'OpenAPI diff tools',
    does: 'List what changed between two specs',
    cannotDo: 'Say which lines of your code are affected',
  },
  {
    tool: 'Codemod frameworks',
    does: 'Apply a transform someone wrote',
    cannotDo: "Know what's deprecated, or verify the result",
  },
  {
    tool: 'AI coding assistants',
    does: 'Rewrite code when asked',
    cannotDo: "Know what's deprecated before it breaks, or prove the fix works",
  },
  {
    tool: 'Deprecify',
    does: 'Knows the change, finds your call sites, fixes them, verifies, opens the PR',
    cannotDo: '',
    highlighted: true,
  },
];

export const HOME_FAQS = [
  {
    question: 'What does Deprecify do?',
    answer:
      'It scans Python, JavaScript/TypeScript and Java projects for known API and SDK changes, maps findings to your code, and can apply supported migrations for you to review.',
  },
  {
    question: 'Does my source code leave my machine?',
    answer:
      'The open-source scan and check run locally. Optional AI fixes use your own provider key; the CLI shows the change for review. See the security page for the exact data flow.',
    linkText: 'Read the security details',
    linkTo: '/security',
  },
  {
    question: 'Will it automatically change or merge my code?',
    answer:
      'No. Migrations are reviewable, and the GitHub Action can open a pull request. Deprecify never merges a pull request for you.',
  },
  {
    question: 'Is Deprecify available today?',
    answer:
      'The open-source CLI is available from the repository. The package is not yet published on PyPI; use the documented source install for now.',
    linkText: 'See installation instructions',
    linkTo: '/docs#install',
  },
] as const;
