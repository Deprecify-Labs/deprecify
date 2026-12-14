import pinecone


def connect(key):
    pinecone.init(api_key=key, environment="gcp-starter")
    return pinecone.Index("docs")
