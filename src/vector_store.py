from functools import lru_cache
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient, models
from src.config import QDRANT_PATH, QDRANT_URL, VECTOR_COLLECTION
from src.embeddings import get_embeddings

print("Initializing vector DB")


@lru_cache(maxsize=1)
def get_vector_db():
    embeddings = get_embeddings()

    if embeddings is None:
        raise RuntimeError("Embedding model is not available")

    if QDRANT_URL:
        client = QdrantClient(url=QDRANT_URL)
    else:
        client = QdrantClient(path=QDRANT_PATH)

    if not client.collection_exists(VECTOR_COLLECTION):

        vector_size = len(embeddings.embed_query("test"))

        client.create_collection(
            collection_name=VECTOR_COLLECTION,
            vectors_config=models.VectorParams(
                size=vector_size,
                distance=models.Distance.COSINE
            )
        )

        print("Qdrant collection created:", VECTOR_COLLECTION)

    return QdrantVectorStore(
        client,
        collection_name=VECTOR_COLLECTION,
        embedding=embeddings
    )
