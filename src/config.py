import os
from dotenv import load_dotenv

print("Loading configuration")

# Load environment variables from .env file
load_dotenv()

HF_TOKEN = os.getenv("HF_TOKEN", "")
MODEL_NAME = os.getenv("MODEL_NAME", "Qwen/Qwen2.5-7B-Instruct")

if not HF_TOKEN:
    print("Warning: HF_TOKEN not set in environment variables")
if not MODEL_NAME:
    print("Warning: MODEL_NAME not set in environment variables")

# ============ Qdrant Vector Database Configuration ============
QDRANT_URL = os.getenv("QDRANT_URL", "").strip()
QDRANT_PATH = os.getenv("QDRANT_PATH", "qdrant_data")
VECTOR_COLLECTION = os.getenv("VECTOR_COLLECTION", "documents")

print(f"Qdrant URL: {QDRANT_URL or 'not set'}")
print(f"Qdrant local path: {QDRANT_PATH}")
print(f"Vector Collection: {VECTOR_COLLECTION}")

# ============ PDF Ingestion Configuration ============
PDF_FOLDER = os.getenv("PDF_FOLDER", "data/pdfs")

if not os.path.exists(PDF_FOLDER):
    os.makedirs(PDF_FOLDER, exist_ok=True)
    print(f" Created PDF folder: {PDF_FOLDER}")

# ============ Database Configuration ============
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://user:password@localhost/rag_chatbot"
)
