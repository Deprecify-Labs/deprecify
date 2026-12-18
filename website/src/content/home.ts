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
    cannotDo: "Know what's deprecated before it breaks, or check the fix with your tests",
  },
  {
    tool: 'Deprecify',
    does: 'Knows the change, finds your call sites, fixes them, verifies, opens the PR',
    cannotDo: '',
    highlighted: true,
  },
];

export interface FaqItem {
  question: string;
  answer: string;
  linkText?: string;
  linkTo?: string;
}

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
      'Yes. It is a public beta on PyPI: install it with pipx install deprecify. The command line tool, dashboard, GitHub Action and MCP server are all free and open source, under the Apache 2.0 license. Optional AI fixes use your own Anthropic key, so Anthropic bills those calls to you.',
    linkText: 'See installation instructions',
    linkTo: '/docs#install',
  },
] as const;
