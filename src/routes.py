from fastapi import APIRouter
from uuid import uuid4
from pydantic import BaseModel

from src.retriever import get_context
from src.chatbot import ask_llm
from src.lead_detector import detect_lead
from src.db_engine import store_chat_history, store_lead

print("Loading routes")

# Request/Response models
class QueryRequest(BaseModel):
    query: str
    session_id: str = None

router = APIRouter()


@router.post("/chat")

def chat(request: QueryRequest):

    try:

        session_id = request.session_id or str(uuid4())

        query = request.query

        context = get_context(query)

        response = ask_llm(context, query)

        lead_flag = detect_lead(query)

        store_chat_history(
            session_id,
            query,
            response,
            lead_flag
        )

        if lead_flag:

            store_lead(session_id, query)

        return {
            "session_id": session_id,
            "response": response,
            "lead_detected": lead_flag
        }

    except Exception as e:

        print("API error:", e)

        return {"error": str(e)}