from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from db.models import MessageDB, MemoryDB
from app.memory.base import MemoryBackend
from app.models.schemas import MemoryEntry


class SQLiteMemoryBackend(MemoryBackend):
    """SQLite implementation of memory backend"""
    
    def __init__(self, db_session: Session):
        self.db = db_session
    
    async def store(self, user_id: str, key: str, value: str) -> None:
        """Store a memory entry"""
        memory = MemoryDB(user_id=user_id, key=key, value=value)
        self.db.add(memory)
        self.db.commit()
    
    async def retrieve(self, user_id: str, key: Optional[str] = None) -> List[MemoryEntry]:
        """Retrieve memory entries for a user"""
        query = self.db.query(MemoryDB).filter(MemoryDB.user_id == user_id)
        if key:
            query = query.filter(MemoryDB.key == key)
        
        memories = query.all()
        return [
            MemoryEntry(
                id=m.id,
                user_id=m.user_id,
                key=m.key,
                value=m.value,
                timestamp=m.timestamp
            )
            for m in memories
        ]
    
    async def delete_user(self, user_id: str) -> None:
        """Delete all memory for a user"""
        self.db.query(MemoryDB).filter(MemoryDB.user_id == user_id).delete()
        self.db.query(MessageDB).filter(MessageDB.user_id == user_id).delete()
        self.db.commit()
    
    async def get_conversation_history(self, user_id: str) -> List[dict]:
        """Get full conversation history for a user"""
        messages = self.db.query(MessageDB).filter(
            MessageDB.user_id == user_id
        ).order_by(MessageDB.timestamp).all()
        
        return [
            {
                "id": m.id,
                "session_id": m.session_id,
                "role": m.role,
                "content": m.content,
                "timestamp": m.timestamp.isoformat(),
                "tools_called": m.tools_called or [],
                "eval_scores": m.eval_scores or {}
            }
            for m in messages
        ]
    
    async def store_message(self, user_id: str, session_id: str, role: str, 
                           content: str, tools_called: list = None, 
                           eval_scores: dict = None) -> None:
        """Store a message in conversation history"""
        message = MessageDB(
            user_id=user_id,
            session_id=session_id,
            role=role,
            content=content,
            tools_called=tools_called or [],
            eval_scores=eval_scores or {}
        )
        self.db.add(message)
        self.db.commit()
