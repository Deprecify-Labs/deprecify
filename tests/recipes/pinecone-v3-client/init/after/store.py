import os

import pinecone

pc = pinecone.Pinecone(api_key=os.environ["PINECONE_API_KEY"])
index = pc.Index("docs")


def names():
    return pc.list_indexes().names()
