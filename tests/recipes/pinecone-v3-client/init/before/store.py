import os

import pinecone

pinecone.init(api_key=os.environ["PINECONE_API_KEY"], environment="us-west1-gcp")
index = pinecone.Index("docs")


def names():
    return pinecone.list_indexes()
