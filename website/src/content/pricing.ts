export const SELF_HOSTED_BULLETS = [
  'Every command: scan, check, diff, migrate, verify',
  'The GitHub Action and the MCP server',
  'Runs on your machine or CI; code never leaves it',
  'AI fixes with your own key (optional)',
] as const;

export interface HostedPlan {
  name: string;
  price: string;
  audience: string;
  features: string[];
  accentBorder?: boolean;
}

export const HOSTED_PLANS: HostedPlan[] = [
  {
    name: 'Free',
    price: '$0',
    audience: 'For individuals',
    features: ['Hosted scan and check for public repositories', 'No AI fixes'],
  },
  {
    name: 'Team',
    price: 'About $25 / developer / month or about $10 / repo / month',
    audience: 'For startup teams',
    features: [
      'Private repositories through a GitHub App',
      'AI fixes up to a monthly limit',
      'Automatic pull requests',
      'Slack alerts',
    ],
    accentBorder: true,
  },
  {
    name: 'Business and API providers',
    price: 'From about $1,000 / month',
    audience: 'For larger companies and API companies',
    features: [
      'Every repository in the organisation',
      'Single sign-on',
      'Customer migration campaigns',
      'Agent checks',
      'Support',
    ],
  },
];

export interface FaqItem {
  question: string;
  answer: string;
  linkText?: string;
  linkTo?: string;
}

export const PRICING_FAQ: FaqItem[] = [
  {
    question: 'Will the open-source tool stay free?',
    answer:
      'Yes. Apache 2.0, and everything in it today stays in it. Hosted plans add hosting, organisation views and automation.',
  },
  {
    question: 'Does my code leave my machine?',
    answer:
      'Not with the open-source tool. With hosted plans, through a GitHub App on repositories you choose, cloned temporarily and deleted after each job.',
  },
  {
    question: 'Do I need an AI key?',
    answer:
      'No. Scan, check, recipes and verification work without one. AI fixes are optional and use your own Anthropic key.',
  },
  {
    question: 'Which languages are supported?',
    answer: 'Python, JavaScript/TypeScript and Java.',
  },
  {
    question: 'I run an API. How can this help my customers migrate?',
    answer:
      'Agent checks test whether AI coding agents can integrate your API from your docs, and migration kits let customers run fixes and open verified pull requests.',
    linkText: 'Read more on For API providers',
    linkTo: '/providers',
  },
  {
    question: 'When do hosted plans launch?',
    answer: "When there's demand. Join the waitlist to hear first.",
  },
];
