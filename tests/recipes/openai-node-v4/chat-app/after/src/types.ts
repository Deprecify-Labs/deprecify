import OpenAI from "openai";

export const greeting: OpenAI.Chat.ChatCompletionMessageParam = {
  role: "system",
  content: "Be brief.",
};

export function first(response: OpenAI.Chat.ChatCompletion): string | null | undefined {
  return response.choices[0].message?.content;
}
