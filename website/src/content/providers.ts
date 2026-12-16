export const AGENT_CHECK_STEPS = [
  {
    number: '1',
    title: 'Tasks',
    description: 'One per operation in your spec, or your own list.',
  },
  {
    number: '2',
    title: 'The agent',
    description: 'Gets only your docs and spec, and writes a program.',
  },
  {
    number: '3',
    title: 'A mock of your API',
    description:
      'Each program runs in Docker, offline, against a mock built from your spec that rejects missing required fields.',
  },
  {
    number: '4',
    title: 'The score',
    description:
      'How many attempts worked, the deprecated calls they still make, and the endpoints they invented.',
  },
] as const;

export const AGENT_CHECK_TERMINAL_LINES: string[] = [
  '$ deprecify agent-check openapi.json --tasks tasks.toml --recorded runs.json',
  'Agent check: openai, by a demo agent (recorded)',
  'Programs ran in a Docker container: no network for the tests, no host environment.',
  '',
  '1 of 3 attempts worked (33%) · cost $0.00',
  '',
  'chat: 1 of 3 worked',
  '  ✔ attempt 1',
  '  ✖ attempt 2: never called POST /chat/completions; the program exited with 1',
  '      deprecated in its code: Module-level API classes such as openai.ChatCompletion were removed in openai 1.0 (line 5, 6)',
  "  ✖ attempt 3: called POST /chat/completions, but it lacked body field 'messages'; the program exited with 1",
];

export const AGENT_CHECK_FEATURES = [
  'Your own key and spending cap',
  'Replay recorded runs for free',
  'Shareable HTML report',
] as const;

export const MIGRATION_KIT_TOML = `provider = "example"

[[deprecation]]
id = "example-legacy-endpoint"
title = "Example removed endpoint"
kind = "shutdown"
source = "https://example.com/deprecation-notice"
symbols.http = ["https://api.example.com/v1/legacy"]

[[rename]]
deprecation = "example-legacy-endpoint"
url = ["/v1/legacy/{id}", "/v2/resources/{id}"]`;

export const KIT_WORKFLOW_STEPS = [
  {
    number: '1',
    title: 'Draft',
    command: 'kit init',
    description: 'Generate a starting kit from two versions of your OpenAPI spec.',
  },
  {
    number: '2',
    title: 'Check',
    command: 'kit check',
    description: 'Validate every deprecation source link and rename pattern.',
  },
  {
    number: '3',
    title: 'Ship',
    command: 'kit action',
    description: 'Generate a ready-to-use GitHub Action workflow for your customers.',
  },
] as const;
