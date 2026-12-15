import { ChatCompletionRequestMessage, ChatCompletionRequestMessageRoleEnum, CreateChatCompletionResponse } from "openai";

export const greeting: ChatCompletionRequestMessage = {
  role: ChatCompletionRequestMessageRoleEnum.System,
  content: "Be brief.",
};

export function first(response: CreateChatCompletionResponse): string | null | undefined {
  return response.choices[0].message?.content;
}
