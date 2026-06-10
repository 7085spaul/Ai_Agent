from abc import ABC, abstractmethod
from typing import List, Optional
from app.models.schemas import MemoryEntry


class MemoryBackend(ABC):
    """Abstract memory backend - allows swapping implementations"""
    
    @abstractmethod
    async def store(self, user_id: str, key: str, value: str) -> None:
        """Store a memory entry"""
        pass
    
    @abstractmethod
    async def retrieve(self, user_id: str, key: Optional[str] = None) -> List[MemoryEntry]:
        """Retrieve memory entries for a user"""
        pass
    
    @abstractmethod
    async def delete_user(self, user_id: str) -> None:
        """Delete all memory for a user"""
        pass
    
    @abstractmethod
    async def get_conversation_history(self, user_id: str) -> List[dict]:
        """Get full conversation history for a user"""
        pass
    
    @abstractmethod
    async def store_message(self, user_id: str, session_id: str, role: str, 
                           content: str, tools_called: list = None, 
                           eval_scores: dict = None) -> None:
        """Store a message in conversation history"""
        pass
