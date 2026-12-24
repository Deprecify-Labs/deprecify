export const SECURITY_SECTIONS = [
  { id: 'summary', title: 'Summary' },
  { id: 'what-runs-where', title: 'What runs where' },
  { id: 'test-sandbox', title: 'The test sandbox' },
  { id: 'dashboard', title: 'The dashboard' },
  { id: 'keys', title: 'Keys' },
  { id: 'this-website', title: 'This website' },
  { id: 'report-vulnerability', title: 'Report a vulnerability' },
] as const;

export const SECURITY_SUMMARY_CARDS = [
  {
    title: 'Read, never run',
    description: 'Static syntax-tree analysis reads your source files without importing or executing them.',
  },
  {
    title: 'No telemetry',
    description: 'No usage pings, crash reports, cookies, or analytics in the CLI, dashboard, or website.',
  },
  {
    title: 'Sandboxed tests',
    description: 'Verification runs inside a locked-down Docker container with no network and no host environment.',
  },
  {
    title: 'Your key, your bill',
    description: 'Optional AI features are off by default, priced upfront, capped, and sent directly to the AI provider.',
  },
] as const;

export const WHAT_RUNS_WHERE_ROWS = [
  {
    feature: 'scan / check / diff on local files',
    network: 'none',
    leavesMachine: 'nothing',
  },
  {
    feature: 'diff with https URLs',
    network: 'downloads the specs',
    leavesMachine: 'nothing',
  },
  {
    feature: 'migrate',
    network: 'none',
    leavesMachine: 'nothing',
  },
  {
    feature: '--verify',
    network: 'installs dependencies, then tests run offline',
    leavesMachine: 'nothing',
  },
  {
    feature: '--allow-llm / agent-check --agent claude',
    network: "to Anthropic's API only, with your key",
    leavesMachine: 'the function being fixed, or the API docs, sent to Anthropic, never to Deprecify',
  },
  {
    feature: 'compare',
    network: "to OpenAI, or the server you name, with your key",
    leavesMachine: 'the prompts you give it, sent to that provider, never to Deprecify',
  },
  {
    feature: 'the GitHub Action',
    network: 'runs in your GitHub Actions',
    leavesMachine: 'nothing beyond GitHub',
  },
] as const;
