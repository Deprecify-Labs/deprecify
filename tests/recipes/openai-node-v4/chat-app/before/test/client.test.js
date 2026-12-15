jest.mock("openai", () => ({
  Configuration: jest.fn(),
  OpenAIApi: jest.fn(() => ({ createChatCompletion: jest.fn() })),
}));
