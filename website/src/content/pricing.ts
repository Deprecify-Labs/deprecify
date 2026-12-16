export const SELF_HOSTED_BULLETS = [
  'Scan, check, diff, migrate and verify locally',
  'Use the GitHub Action and MCP server',
  'Keep source code in your repository during scan and check',
  'Opt-in AI fixes use your own provider key',
] as const;

export interface FaqItem {
  question: string;
  answer: string;
  linkText?: string;
  linkTo?: string;
}

export const PRICING_FAQ: FaqItem[] = [
  {
    question: 'Does Deprecify cost anything today?',
    answer:
      'The CLI is free to use under the Apache 2.0 license. Optional AI fixes use your own provider key, so any model charges are billed by that provider.',
  },
  {
    question: 'Are hosted plans available?',
    answer:
      'No. Hosted plans are being explored, but there is no hosted product, price or launch date to sign up for yet.',
  },
  {
    question: 'Will the open-source code stay available?',
    answer:
      'The repository is licensed under Apache 2.0. You can read the license and source code on GitHub.',
    linkText: 'View the repository',
    linkTo: 'https://github.com/Deprecify-Labs/deprecify',
  },
  {
    question: 'How can I suggest a provider or share feedback?',
    answer:
      'Open an issue on GitHub with the provider, SDK version and migration problem you are trying to solve.',
    linkText: 'Open an issue',
    linkTo: 'https://github.com/Deprecify-Labs/deprecify/issues/new',
  },
];
