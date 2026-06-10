from app.agents.agent import SalesAgent
from app.memory.sqlite_backend import SQLiteMemoryBackend
from typing import Dict, Any
from sqlalchemy.orm import Session


class ChatService:
    """Service layer for chat operations"""
    
    async def send_message(self, user_id: str, message: str, 
                          session_id: str = None, db: Session = None) -> Dict[str, Any]:
        """Send a message and get response"""
        # Create memory backend with current db session
        memory_backend = SQLiteMemoryBackend(db)
        agent = SalesAgent(memory_backend)
        
        result = await agent.process_message(user_id, message, session_id)
        
        # Store the conversation
        await memory_backend.store_message(
            user_id=user_id,
            session_id=result["session_id"],
            role="user",
            content=message
        )
        
        await memory_backend.store_message(
            user_id=user_id,
            session_id=result["session_id"],
            role="assistant",
            content=result["response"],
            tools_called=result["tools_called"],
            eval_scores=result["eval"]
        )
        
        return result
    
    async def get_history(self, user_id: str, db: Session = None) -> Dict[str, Any]:
        """Get conversation history for a user"""
        memory_backend = SQLiteMemoryBackend(db)
        history = await memory_backend.get_conversation_history(user_id)
        return {"user_id": user_id, "messages": history}
    
    async def delete_memory(self, user_id: str, db: Session = None) -> None:
        """Delete all memory for a user (GDPR-style reset)"""
        memory_backend = SQLiteMemoryBackend(db)
        await memory_backend.delete_user(user_id)
