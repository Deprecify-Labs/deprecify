import { STATS } from '../config';
import type { DocsGroup } from '../utils/docsFilter';

export const DOCS_GROUPS: DocsGroup[] = [
  {
    name: 'Getting started',
    sections: [
      {
        id: 'install',
        title: 'Install',
        group: 'Getting started',
        subsections: [
          { id: 'install-no-pipx', title: 'No pipx?' },
          { id: 'install-pip', title: 'With pip' },
          { id: 'install-extras', title: 'Optional extras' },
          { id: 'install-check', title: 'Verify installation' },
        ],
      },
      {
        id: 'check',
        title: 'Check a repository',
        group: 'Getting started',
        subsections: [
          { id: 'check-output', title: 'Example output' },
          { id: 'check-options', title: 'Common options' },
        ],
      },
      {
        id: 'scan',
        title: 'Scan',
        group: 'Getting started',
        subsections: [],
      },
    ],
  },
  {
    name: 'Fixing',
    sections: [
      {
        id: 'migrate',
        title: 'Migrate',
        group: 'Fixing',
        subsections: [
          { id: 'migrate-recipes', title: 'Included recipes' },
        ],
      },
      {
        id: 'verify',
        title: 'Verify with your tests',
        group: 'Fixing',
        subsections: [
          { id: 'verify-runners', title: 'Supported test runners' },
          { id: 'verify-labels', title: 'Verification labels' },
          { id: 'verify-options', title: 'Local sandbox and spec mocks' },
        ],
      },
      {
        id: 'ai-fixes',
        title: 'AI fixes',
        group: 'Fixing',
        subsections: [
          { id: 'ai-credentials', title: 'Credentials' },
          { id: 'ai-limits', title: 'Pricing and spending limits' },
        ],
      },
    ],
  },
  {
    name: 'Integrations',
    sections: [
      {
        id: 'github-action',
        title: 'GitHub Action',
        group: 'Integrations',
        subsections: [
          { id: 'github-action-workflow', title: 'Workflow example' },
          { id: 'github-action-inputs', title: 'Inputs' },
        ],
      },
      {
        id: 'mcp',
        title: 'AI assistants (MCP)',
        group: 'Integrations',
        subsections: [
          { id: 'mcp-tools', title: 'Available tools' },
        ],
      },
      {
        id: 'dashboard',
        title: 'The dashboard',
        group: 'Integrations',
        subsections: [
          { id: 'dashboard-security', title: 'Local-first security' },
        ],
      },
      {
        id: 'diff',
        title: 'OpenAPI diffs',
        group: 'Integrations',
        subsections: [],
      },
    ],
  },
  {
    name: 'For API providers',
    sections: [
      {
        id: 'agent-check',
        title: 'Agent check',
        group: 'For API providers',
        subsections: [
          { id: 'agent-check-steps', title: 'How a run works' },
        ],
      },
      {
        id: 'kits',
        title: 'Migration kits',
        group: 'For API providers',
        subsections: [],
      },
      {
        id: 'own-deprecations',
        title: 'Your own deprecations',
        group: 'For API providers',
        subsections: [],
      },
    ],
  },
  {
    name: 'Reference',
    sections: [
      {
        id: 'commands',
        title: 'Command reference',
        group: 'Reference',
        subsections: [
          { id: 'commands-exit-codes', title: 'Exit codes' },
        ],
      },
      {
        id: 'privacy',
        title: 'Privacy',
        group: 'Reference',
        subsections: [],
      },
    ],
  },
];

export const GET_PIPX = [
  { system: 'macOS', command: 'brew install pipx && pipx ensurepath' },
  { system: 'Ubuntu, Debian', command: 'sudo apt install pipx && pipx ensurepath' },
  { system: 'Windows', command: 'py -m pip install --user pipx && py -m pipx ensurepath' },
] as const;

export const UVX_CHECK = 'uvx deprecify check .';

export const PIP_INSTALL = `python3 -m venv .venv
source .venv/bin/activate
python -m pip install deprecify`;

export const OPTIONAL_EXTRAS = [
  { extra: 'ui', purpose: 'Local web dashboard on 127.0.0.1 (deprecify ui)' },
  { extra: 'ai', purpose: 'Optional AI fixes with your own Anthropic key (--allow-llm)' },
  { extra: 'mcp', purpose: 'MCP server for AI coding assistants (deprecify mcp)' },
] as const;

export const FULL_GITHUB_ACTION_YAML = `# .github/workflows/deprecify.yml
on:
  pull_request:
  schedule: [{cron: "0 6 * * 1"}]
permissions: {contents: write, pull-requests: write, security-events: write}
jobs:
  check:
    if: github.event_name == 'pull_request'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: Deprecify-Labs/deprecify@v1.1.0
        with: {fail-on: overdue}
  migrate:
    if: github.event_name == 'schedule'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: Deprecify-Labs/deprecify@v1.1.0
        with: {mode: migrate}`;

export const GITHUB_ACTION_INPUTS = [
  { name: 'mode', description: 'Run mode: check or migrate.' },
  { name: 'path', description: 'Directory inside the repository to analyse.' },
  { name: 'fail-on', description: 'Exit non-zero on overdue, soon, or any findings.' },
  { name: 'sarif', description: 'Upload SARIF results to GitHub code scanning.' },
  { name: 'comment', description: 'Post a summary comment on pull requests.' },
  { name: 'recipes', description: 'Comma-separated list of migration recipes to run.' },
  { name: 'verify', description: 'Run project tests in Docker before opening a pull request.' },
  { name: 'base', description: 'Target base branch for migration pull requests.' },
  { name: 'kit', description: 'Path or URL to a provider migration kit TOML file.' },
  { name: 'token', description: 'GitHub token used to post comments and open pull requests.' },
] as const;

export const KIT_COMMANDS_BASH = `deprecify kit init old-openapi.json new-openapi.json -p stripe --source https://stripe.com/docs/upgrades -o kit.toml
deprecify kit check kit.toml
deprecify check . --kit kit.toml
deprecify migrate . --kit kit.toml --verify
deprecify kit action https://example.com/kit.toml -p Stripe -o deprecify-stripe.yml`;

export const COMMAND_REFERENCE = [
  {
    command: 'deprecify scan [PATH]',
    description: 'Which API SDKs a repository uses, and where',
  },
  {
    command: 'deprecify check [PATH]',
    description: 'Which deprecations affect it, how soon, what replaces them, the source',
  },
  {
    command: 'deprecify apis [NAME]',
    description: `The ${STATS.providers} supported providers`,
  },
  {
    command: 'deprecify diff OLD NEW',
    description: 'Changes between two OpenAPI specs; --code for the lines they reach',
  },
  {
    command: 'deprecify migrate [PATH]',
    description: 'Fixes as a diff; --apply, --verify, --allow-llm',
  },
  {
    command: 'deprecify compare PROMPTS --from OLD',
    description: 'Is the new AI model as good? Experimental',
  },
  {
    command: 'deprecify ui [PATH]',
    description: 'The local dashboard',
  },
  {
    command: 'deprecify mcp',
    description: 'The MCP server',
  },
  {
    command: 'deprecify assistants',
    description: 'MCP setup for AI assistants',
  },
  {
    command: 'deprecify key set|status|forget',
    description: 'An Anthropic key in the keychain',
  },
  {
    command: 'deprecify deprecations',
    description: 'Every deprecation, most urgent first',
  },
  {
    command: 'deprecify agent-check SPEC',
    description: 'Score AI agents against your docs',
  },
  {
    command: 'deprecify kit init|check|action',
    description: 'Migration kits',
  },
] as const;

export const EXIT_CODES = [
  { code: '0', meaning: 'Done.' },
  { code: '1', meaning: 'A --fail-on threshold matched, a recipe broke tests, or compare did not say safe.' },
  { code: '2', meaning: 'Bad input.' },
] as const;
