from langchain_huggingface import HuggingFaceEmbeddings

print("Loading embedding model")

def get_embeddings():

    try:

        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        print("Embedding model ready")

        return embeddings

    except Exception as e:

        print("Embedding error:", e)

        return None