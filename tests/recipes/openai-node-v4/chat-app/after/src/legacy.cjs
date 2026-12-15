const { OpenAI } = require("openai");

const openai = new OpenAI({ apiKey: process.env.OPENAI_API_KEY, organization: "org-123" });

async function complete(prompt) {
  const response = await openai.completions.create({ model: "gpt-3.5-turbo-instruct", prompt, max_tokens: 5 }, { timeout: 10000 });
  return response.choices[0].text;
}

async function edit(input) {
  return openai.createEdit({ model: "text-davinci-edit-001", input, instruction: "Fix the spelling" });
}

module.exports = { complete, edit };
