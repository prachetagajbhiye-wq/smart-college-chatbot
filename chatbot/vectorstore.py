import os

from langchain_community.vectorstores import FAISS
from .embeddings import get_embeddings

INDEX_DIR = "faiss_index"


def create_vectorstore(documents):

    embeddings = get_embeddings()

    vectorstore = FAISS.from_documents(
        documents,
        embeddings,
    )

    return vectorstore


def save_vectorstore(vectorstore, path=INDEX_DIR):

    vectorstore.save_local(path)


def load_vectorstore(path=INDEX_DIR):

    if not os.path.exists(path):
        return None

    embeddings = get_embeddings()

    return FAISS.load_local(
        path,
        embeddings,
        allow_dangerous_deserialization=True,
    )


def add_documents(vectorstore, documents):

    vectorstore.add_documents(documents)

    return vectorstore


def similarity_search_with_score(vectorstore, query, k=4):

    return vectorstore.similarity_search_with_score(
        query,
        k=k,
    )