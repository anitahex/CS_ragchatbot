import os
from langchain_community.document_loaders import PyPDFLoader
from src.config import PDF_FOLDER
from src.chunking import chunk_documents
from src.vector_store import get_vector_db

print("Starting ingestion")

def load_documents():

    docs = []

    try:

        for file in os.listdir(PDF_FOLDER):

            if file.endswith(".pdf"):

                path = os.path.join(PDF_FOLDER, file)

                loader = PyPDFLoader(path)

                docs.extend(loader.load())

        print("Documents loaded:", len(docs))

        return docs

    except Exception as e:

        print("Ingestion error:", e)

        return []


def ingest_documents():

    try:

        docs = load_documents()

        if not docs:

            print("No documents found to ingest")

            return 0

        chunks = chunk_documents(docs)

        if not chunks:

            print("No chunks created for ingestion")

            return 0

        vector_db = get_vector_db()
        vector_db.add_documents(chunks)

        print("Documents ingested into Qdrant:", len(chunks))

        return len(chunks)

    except Exception as e:

        print("Document ingestion error:", e)

        return 0
