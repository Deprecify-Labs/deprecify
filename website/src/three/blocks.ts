/**
 * The calls written on the tower's blocks. Every old/new pair is one Deprecify's recipes or
 * knowledge base make, with the date and notice from src/deprecify/deprecations/data.
 */
export interface BlockCall {
  code: string;
  /** Set on blocks that have to change. */
  fix?: { code: string; date: string; what: string; api: string };
}

/** One per level, from the bottom: the side facing the viewer first, then the far side. */
export const FRONT_CALLS: BlockCall[] = [
  { code: 'stripe.Customer.create()' },
  {
    code: 'openai.ChatCompletion.create()',
    fix: {
      code: 'client.chat.completions.create()',
      date: '2023-11-06',
      what: 'Removed in openai 1.0',
      api: 'OpenAI',
    },
  },
  { code: 'boto3.client("s3")' },
  {
    code: 'client.files_upload()',
    fix: {
      code: 'client.files_upload_v2()',
      date: '2025-11-12',
      what: 'files.upload was shut down',
      api: 'Slack',
    },
  },
  {
    code: 'model="gpt-4o"',
    fix: {
      code: 'model="gpt-6-luna"',
      date: '2027-01-14',
      what: 'GPT-4o shuts down',
      api: 'OpenAI',
    },
  },
  { code: 'client.messages.create()' },
  { code: 'resend.Emails.send()' },
];

export const BACK_CALLS: BlockCall[] = [
  {
    code: 'pinecone.init()',
    fix: {
      code: 'pinecone.Pinecone()',
      date: '2024-01-16',
      what: 'Replaced in Pinecone SDK v3',
      api: 'Pinecone',
    },
  },
  { code: 'twilio.rest.Client()' },
  {
    code: 'from langchain.chains',
    fix: {
      code: 'from langchain_classic.chains',
      date: '2025-10-17',
      what: 'Moved out of langchain 1.0',
      api: 'LangChain',
    },
  },
  { code: 'stripe.Refund.create()' },
  { code: 'boto3.resource("sqs")' },
  {
    code: 'new OpenAIApi(config)',
    fix: {
      code: 'new OpenAI()',
      date: '2023-08-16',
      what: 'Removed in openai (Node) v4',
      api: 'OpenAI',
    },
  },
  { code: 'sg.send(message)' },
];

export type BlockStatus = 'ok' | 'overdue' | 'soon' | 'fixed';

/** How a block stands on `today`, the way `deprecify check` would group it. */
export function statusOn(call: BlockCall, today: Date): BlockStatus {
  if (!call.fix) return 'ok';
  return new Date(`${call.fix.date}T00:00:00Z`) <= today ? 'overdue' : 'soon';
}
