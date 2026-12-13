"""AI frameworks and vector databases."""

from deprecify.known_apis.model import AI_TOOLS as C
from deprecify.known_apis.model import mvn, npm, provider, py

LANGCHAIN_V1 = "https://docs.langchain.com/oss/python/releases/langchain-v1"

# fmt: off
PROVIDERS = (
    provider("langchain", "LangChain", C, "", LANGCHAIN_V1),
    provider("langchain-core", "LangChain Core", C, "", LANGCHAIN_V1),
    provider("langchain-community", "LangChain Community", C, "", LANGCHAIN_V1),
    provider("langchain-openai", "LangChain OpenAI", C, "", LANGCHAIN_V1),
    provider("langchain4j", "LangChain4j", C, "",
             "https://github.com/langchain4j/langchain4j/releases"),
    provider("llamaindex", "LlamaIndex", C),
    provider("litellm", "LiteLLM", C),
    provider("spring-ai", "Spring AI", C),
    provider("semantic-kernel", "Semantic Kernel", C),
    provider("vercel-ai-sdk", "Vercel AI SDK", C),
    provider("pinecone", "Pinecone", C, "", "https://docs.pinecone.io/release-notes"),
    provider("weaviate", "Weaviate", C),
    provider("qdrant", "Qdrant", C),
    provider("chroma", "Chroma", C),
)

APIS = (
    py("langchain", "langchain", "langchain"),
    npm("langchain", "langchain"),
    py("langchain-core", "langchain-core", "langchain_core"),
    npm("langchain-core", "@langchain/core"),
    py("langchain-community", "langchain-community", "langchain_community"),
    npm("langchain-community", "@langchain/community"),
    py("langchain-openai", "langchain-openai", "langchain_openai"),
    npm("langchain-openai", "@langchain/openai"),
    mvn("langchain4j", "dev.langchain4j:*", "dev.langchain4j"),
    py("llamaindex", "llama-index", "llama_index", aliases=("llama-index-core",)),
    npm("llamaindex", "llamaindex"),
    py("litellm", "litellm", "litellm"),
    mvn("spring-ai", "org.springframework.ai:*", "org.springframework.ai"),
    py("semantic-kernel", "semantic-kernel", "semantic_kernel"),
    mvn("semantic-kernel", "com.microsoft.semantic-kernel:*", "com.microsoft.semantickernel"),
    npm("vercel-ai-sdk", "ai"),
    npm("vercel-ai-sdk", "@ai-sdk/*"),
    py("pinecone", "pinecone", "pinecone", aliases=("pinecone-client",)),
    npm("pinecone", "@pinecone-database/pinecone"),
    mvn("pinecone", "io.pinecone:pinecone-client", "io.pinecone"),
    py("weaviate", "weaviate-client", "weaviate"),
    npm("weaviate", "weaviate-client"),
    mvn("weaviate", "io.weaviate:client", "io.weaviate.client"),
    py("qdrant", "qdrant-client", "qdrant_client"),
    npm("qdrant", "@qdrant/js-client-rest"),
    mvn("qdrant", "io.qdrant:client", "io.qdrant.client"),
    py("chroma", "chromadb", "chromadb"),
    npm("chroma", "chromadb"),
)
# fmt: on
