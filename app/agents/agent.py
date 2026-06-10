from openai import OpenAI
from typing import Dict, Any, List
import os
import uuid
import httpx
import ssl
from app.tools.catalog_tools import CatalogTools
from app.tools.memory_tools import MemoryTools
from app.agents.evaluator import ResponseEvaluator


class SalesAgent:
    """Sales assistant agent with tool use and self-evaluation"""
    
    def __init__(self, memory_backend):
        # Create custom httpx client with SSL verification disabled
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        
        http_client = httpx.Client(verify=ssl_context)
        self.client = OpenAI(
            api_key=os.getenv("OPENAI_API_KEY"),
            http_client=http_client
        )
        self.catalog_tools = CatalogTools()
        self.memory_tools = MemoryTools(memory_backend)
        self.evaluator = ResponseEvaluator()
        
        # Define available tools
        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "search_catalog",
                    "description": "Search the product catalog for pricing and feature information",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Search query for catalog (e.g., 'enterprise pricing', 'SSO features')"
                            }
                        },
                        "required": ["query"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_user_memory",
                    "description": "Retrieve past conversation context for this user",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "User identifier"
                            }
                        },
                        "required": ["user_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "flag_for_human",
                    "description": "Flag conversation for human review if confidence is low",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "User identifier"
                            },
                            "reason": {
                                "type": "string",
                                "description": "Reason for flagging"
                            }
                        },
                        "required": ["user_id", "reason"]
                    }
                }
            }
        ]
    
    async def process_message(self, user_id: str, message: str, 
                             session_id: str = None) -> Dict[str, Any]:
        """
        Process a user message through the agent loop.
        
        Args:
            user_id: User identifier
            message: User's message
            session_id: Session identifier (generated if None)
        
        Returns:
            Dictionary with response, eval, tools_called, session_id
        """
        if session_id is None:
            session_id = str(uuid.uuid4())
        
        tools_called = []
        context_used = []
        
        # System prompt
        system_prompt = """You are a helpful sales assistant for a SaaS company. 
You have access to a product catalog and user conversation history.
Always use the search_catalog tool when asked about pricing, features, or plans.
Use get_user_memory to understand the user's past context.
Be helpful, accurate, and concise.
If you're unsure about something, flag for human review."""
        
        # Initial messages
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": message}
        ]
        
        # First pass: check if we need memory
        completion = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=self.tools,
            tool_choice="auto"
        )
        
        response_message = completion.choices[0].message
        
        # Handle tool calls
        if response_message.tool_calls:
            for tool_call in response_message.tool_calls:
                function_name = tool_call.function.name
                function_args = tool_call.function.arguments
                
                # Execute the function
                if function_name == "search_catalog":
                    result = self.catalog_tools.search_catalog(
                        query=function_args.get("query", "")
                    )
                    context_used.append(f"Catalog search: {function_args.get('query')}")
                elif function_name == "get_user_memory":
                    result = await self.memory_tools.get_user_memory(
                        user_id=function_args.get("user_id", user_id)
                    )
                    context_used.append("User memory retrieved")
                elif function_name == "flag_for_human":
                    result = await self.memory_tools.flag_for_human(
                        user_id=function_args.get("user_id", user_id),
                        reason=function_args.get("reason", "")
                    )
                    context_used.append("Flagged for human review")
                else:
                    result = f"Unknown function: {function_name}"
                
                tools_called.append(function_name)
                
                # Add tool response to messages
                messages.append({
                    "tool_call_id": tool_call.id,
                    "role": "tool",
                    "name": function_name,
                    "content": result
                })
            
            # Get final response after tool calls
            completion = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages
            )
            response_message = completion.choices[0].message
        
        final_response = response_message.content
        
        # Store important facts in memory
        if "pricing" in message.lower() or "plan" in message.lower():
            await self.memory_tools.store_memory(
                user_id, 
                "pricing_interest", 
                f"User asked about: {message}"
            )
        
        # Evaluate the response
        eval_result = await self.evaluator.evaluate(
            query=message,
            response=final_response,
            context="; ".join(context_used) if context_used else "No tools used",
            tools_used=tools_called
        )
        
        return {
            "response": final_response,
            "eval": eval_result,
            "tools_called": tools_called,
            "session_id": session_id
        }
