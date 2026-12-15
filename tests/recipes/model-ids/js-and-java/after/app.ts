import OpenAI from "openai";

const client = new OpenAI();
const MODEL = "gpt-6-luna";

export async function ask(question: string) {
  const answer = await client.chat.completions.create({ model: "gpt-6-luna", messages: [{ role: "user", content: question }] });
  const again = await client.chat.completions.create({ model: MODEL, messages: [] });
  return [answer.choices[0].message.content, again.id];
}

export const prices: Record<string, number> = { "gpt-4o": 2.5 };
