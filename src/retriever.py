from src.vector_store import get_vector_db

print("Loading retriever")

def get_context(query):

    try:

        vector_db = get_vector_db()

        docs = vector_db.similarity_search(query, k=3)

        context = "\n".join([doc.page_content for doc in docs])

        return context

    except Exception as e:

        print("Retriever error:", e)

        return ""
