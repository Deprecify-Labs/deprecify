import OpenAI from "openai";

export const openai = new OpenAI({
  apiKey: process.env.OPENAI_API_KEY,
  baseURL: process.env.OPENAI_BASE_URL,
});

export async function ask(question) {
  try {
    const data = await openai.chat.completions.create({
      model: "gpt-4o-mini",
      messages: [{ role: "user", content: question }],
    });
    return data.choices[0].message.content;
  } catch (error) {
    if (error instanceof OpenAI.APIError) {
      console.error(error.status, error.error.message);
    }
    throw error;
  }
}

export async function embed(text) {
  const res = await openai.embeddings.create({ model: "text-embedding-3-small", input: text });
  console.log("status", res.status);
  return res.data[0].embedding;
}

export async function transcribe(file) {
  const result = await openai.audio.transcriptions.create({ file, model: "whisper-1", response_format: "json" });
  return result.text;
}

export async function models() {
  return (await openai.models.list()).data.map((model) => model.id);
}
