from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from db.database import get_db
from app.models.schemas import ChatRequest, ChatResponse, ConversationHistory
from app.services.chat_service import ChatService
from typing import Dict, Any

router = APIRouter()
chat_service = ChatService()


@router.post("/chat/{user_id}", response_model=Dict[str, Any])
async def chat(user_id: str, request: ChatRequest, db: Session = Depends(get_db)):
    """
    Send a message and get a response with self-evaluation score.
    """
    try:
        result = await chat_service.send_message(
            user_id=user_id,
            message=request.message,
            session_id=request.session_id,
            db=db
        )
        return result
    except Exception as e:
        import traceback
        print(f"Error in chat endpoint: {e}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/chat/{user_id}/history", response_model=ConversationHistory)
async def get_history(user_id: str, db: Session = Depends(get_db)):
    """
    Get full conversation history across all past sessions.
    """
    history = await chat_service.get_history(user_id, db=db)
    return ConversationHistory(user_id=user_id, messages=history["messages"])


@router.delete("/chat/{user_id}/memory")
async def delete_memory(user_id: str, db: Session = Depends(get_db)):
    """
    Wipe a user's memory (GDPR-style reset).
    """
    await chat_service.delete_memory(user_id, db=db)
    return {"message": f"Memory deleted for user {user_id}"}


@router.get("/catalog")
async def get_catalog():
    """
    Returns the product/pricing catalog the agent uses.
    """
    from app.tools.catalog_tools import CatalogTools
    catalog_tools = CatalogTools()
    return catalog_tools.get_catalog()


@router.get("/health")
async def health_check():
    """
    Service health check.
    """
    return {"status": "healthy"}
