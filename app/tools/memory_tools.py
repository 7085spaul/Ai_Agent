from typing import List
from app.memory.base import MemoryBackend
from app.models.schemas import MemoryEntry


class MemoryTools:
    """Tools for accessing user memory"""
    
    def __init__(self, memory_backend: MemoryBackend):
        self.memory = memory_backend
    
    async def get_user_memory(self, user_id: str) -> str:
        """
        Retrieve relevant past facts about this user for context injection.
        
        Args:
            user_id: The user's unique identifier
        
        Returns:
            String containing relevant memory entries
        """
        memories = await self.memory.retrieve(user_id)
        
        if not memories:
            return "No previous conversation history found for this user."
        
        # Format memories for context
        formatted = []
        for mem in memories:
            formatted.append(f"{mem.key}: {mem.value}")
        
        return "Previous context:\n" + "\n".join(formatted)
    
    async def store_memory(self, user_id: str, key: str, value: str) -> None:
        """Store a memory entry"""
        await self.memory.store(user_id, key, value)
    
    async def flag_for_human(self, user_id: str, reason: str) -> str:
        """
        Escalate a conversation if confidence drops below threshold.
        
        Args:
            user_id: The user's unique identifier
            reason: Reason for flagging
        
        Returns:
            Confirmation message
        """
        # Store the flag as a memory entry
        await self.memory.store(user_id, "flagged", f"{reason}")
        return f"Conversation flagged for human review. Reason: {reason}"
