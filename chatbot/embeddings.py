from langchain_google_genai import GoogleGenerativeAIEmbeddings
import os

_cache = {}

def get_embeddings():

    api_key = os.getenv("GOOGLE_API_KEY")

    if "embeddings" not in _cache:

        _cache["embeddings"] = GoogleGenerativeAIEmbeddings(
            model="models/text-embedding-004",
            google_api_key=api_key,
        )

    return _cache["embeddings"]