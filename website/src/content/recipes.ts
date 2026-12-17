/**
 * Before and after, line by line, from the recipes' own test fixtures (tests/recipes). A test
 * checks every line here is in them. `null`: the recipe leaves the line as it was.
 */
export interface RecipeDemo {
  id: string;
  name: string;
  summary: string;
  language: string;
  fixture: string;
  lines: [before: string, after: string | null][];
}

export const RECIPE_DEMOS: RecipeDemo[] = [
  {
    id: 'openai-python-v1',
    name: 'OpenAI Python',
    summary: '0.x to 1.x',
    language: 'Python',
    fixture: 'openai-python-v1/chat-app',
    lines: [
      ['resp = openai.ChatCompletion.create(', 'resp = client.chat.completions.create('],
      ['    messages=[{"role": "user", "content": prompt}],', null],
      ['    request_timeout=30,', '    timeout=30,'],
      [')', null],
      ['message = resp["choices"][0]["message"]', 'message = resp.choices[0].message'],
      ['return message["content"], resp["usage"]["total_tokens"]', 'return message.content, resp.usage.total_tokens'],
    ],
  },
  {
    id: 'openai-node-v4',
    name: 'OpenAI Node',
    summary: 'v3 to the current client',
    language: 'JavaScript',
    fixture: 'openai-node-v4/chat-app',
    lines: [
      ['import { Configuration, OpenAIApi } from "openai";', 'import OpenAI from "openai";'],
      ['const { data } = await openai.createChatCompletion({', 'const data = await openai.chat.completions.create({'],
      ['  model: "gpt-4o-mini",', null],
      ['  messages: [{ role: "user", content: question }],', null],
      ['if (error.response) {', 'if (error instanceof OpenAI.APIError) {'],
      ['  console.error(error.response.status, error.response.data.error.message);', '  console.error(error.status, error.error.message);'],
    ],
  },
  {
    id: 'aws-java-sdk-s3-v2',
    name: 'AWS S3 for Java',
    summary: 'SDK 1.x to 2.x',
    language: 'Java',
    fixture: 'aws-java-sdk-s3-v2/maven-app',
    lines: [
      ['private final AmazonS3 s3;', 'private final S3Client s3;'],
      ['s3 = AmazonS3ClientBuilder.standard()', 's3 = S3Client.builder()'],
      ['        .withPathStyleAccessEnabled(true)', '        .forcePathStyle(true)'],
      ['        .build();', null],
      ['s3.putObject(bucket, key, file);', 's3.putObject(r -> r.bucket(bucket).key(key), RequestBody.fromFile(file));'],
      ['return s3.getObjectAsString(bucket, key);', 'return s3.getObjectAsBytes(r -> r.bucket(bucket).key(key)).asUtf8String();'],
    ],
  },
  {
    id: 'langchain-classic',
    name: 'LangChain',
    summary: '1.0 moved modules',
    language: 'Python',
    fixture: 'langchain-classic/imports',
    lines: [
      ['from langchain.chains import LLMChain', 'from langchain_classic.chains import LLMChain'],
      ['from langchain.prompts.chat import ChatPromptTemplate', 'from langchain_classic.prompts.chat import ChatPromptTemplate'],
      ['from langchain.embeddings import CacheBackedEmbeddings', 'from langchain_classic.embeddings import CacheBackedEmbeddings'],
      ['from langchain.agents import create_agent', null],
      ['import langchain.retrievers as retrievers', 'import langchain_classic.retrievers as retrievers'],
    ],
  },
  {
    id: 'pinecone-v3-client',
    name: 'Pinecone',
    summary: 'v3 client',
    language: 'Python',
    fixture: 'pinecone-v3-client/init',
    lines: [
      ['import pinecone', null],
      ['pinecone.init(api_key=os.environ["PINECONE_API_KEY"], environment="us-west1-gcp")', 'pc = pinecone.Pinecone(api_key=os.environ["PINECONE_API_KEY"])'],
      ['index = pinecone.Index("docs")', 'index = pc.Index("docs")'],
      ['return pinecone.list_indexes()', 'return pc.list_indexes().names()'],
    ],
  },
  {
    id: 'huggingface-repo-settings',
    name: 'Hugging Face',
    summary: 'huggingface_hub 1.0',
    language: 'Python',
    fixture: 'huggingface-repo-settings/visibility',
    lines: [
      ['from huggingface_hub import HfApi, update_repo_visibility', 'from huggingface_hub import HfApi, update_repo_settings'],
      ['api = HfApi()', null],
      ['api.update_repo_visibility("user/model", True)', 'api.update_repo_settings("user/model", private=True)'],
    ],
  },
];

export const OTHER_RECIPES = [
  { id: 'model-ids', text: 'retired model IDs, in any language and in settings files' },
  { id: 'slack-files-upload-v2', text: "Slack's files_upload to files_upload_v2" },
];
