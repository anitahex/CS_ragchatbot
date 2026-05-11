from langchain_text_splitters import RecursiveCharacterTextSplitter

print("Initializing chunker")

def chunk_documents(docs):

    try:

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=800,
            chunk_overlap=200
        )

        chunks = splitter.split_documents(docs)

        print("Chunks created:", len(chunks))

        return chunks

    except Exception as e:

        print("Chunking error:", e)

        return []
