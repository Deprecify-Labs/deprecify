import { Configuration, OpenAIApi } from "openai";

const configuration = new Configuration({
  apiKey: process.env.OPENAI_API_KEY,
  basePath: process.env.OPENAI_BASE_URL,
});
export const openai = new OpenAIApi(configuration);

export async function ask(question) {
  try {
    const { data } = await openai.createChatCompletion({
      model: "gpt-4o-mini",
      messages: [{ role: "user", content: question }],
    });
    return data.choices[0].message.content;
  } catch (error) {
    if (error.response) {
      console.error(error.response.status, error.response.data.error.message);
    }
    throw error;
  }
}

export async function embed(text) {
  const res = await openai.createEmbedding({ model: "text-embedding-3-small", input: text });
  console.log("status", res.status);
  return res.data.data[0].embedding;
}

export async function transcribe(file) {
  const result = await openai.createTranscription(file, "whisper-1", undefined, "json");
  return result.data.text;
}

export async function models() {
  return (await openai.listModels()).data.data.map((model) => model.id);
}
