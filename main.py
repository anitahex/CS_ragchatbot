from fastapi import FastAPI
from src.routes import router
from src.db_engine import init_db

print("Starting application")

app = FastAPI(
    title="RAG Customer Support Chatbot"
)

init_db()

app.include_router(router)


@app.get("/")
def root():

    return {"message": "RAG chatbot running"}