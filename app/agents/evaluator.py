from openai import OpenAI
from typing import Dict, Any
import os
import httpx
import ssl


class ResponseEvaluator:
    """Evaluates agent responses for quality and confidence"""
    
    def __init__(self):
        # Create custom httpx client with SSL verification disabled
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        
        http_client = httpx.Client(verify=ssl_context)
        self.client = OpenAI(
            api_key=os.getenv("OPENAI_API_KEY"),
            http_client=http_client
        )
    
    async def evaluate(self, query: str, response: str, context: str, 
                      tools_used: list) -> Dict[str, Any]:
        """
        Evaluate a response using LLM self-scoring.
        
        Args:
            query: The user's original query
            response: The agent's response
            context: Context used (catalog, memory, etc.)
            tools_used: List of tools that were called
        
        Returns:
            Dictionary with evaluation scores
        """
        prompt = f"""
You are evaluating the quality of an AI assistant's response to a sales inquiry.

User Query: {query}
Agent Response: {response}
Context Used: {context}
Tools Used: {', '.join(tools_used) if tools_used else 'None'}

Evaluate the response on these dimensions (0.0 to 1.0):

1. Groundedness: Is the response factually accurate based on the provided context?
2. Relevance: Does the response directly address the user's question?
3. Confidence: How confident are you in this response being helpful and accurate?

Also determine:
- flagged: Should this response be flagged for human review? (true/false)
- reasoning: Brief explanation of your scores

Return ONLY a JSON object with this exact format:
{{
  "groundedness": 0.0-1.0,
  "relevance": 0.0-1.0,
  "confidence": 0.0-1.0,
  "flagged": true/false,
  "reasoning": "your explanation"
}}
"""
        
        try:
            completion = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a response evaluator. Return only valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            
            result = completion.choices[0].message.content
            import json
            return json.loads(result)
        except Exception as e:
            # Fallback to default scores if evaluation fails
            return {
                "groundedness": 0.7,
                "relevance": 0.7,
                "confidence": 0.5,
                "flagged": True,
                "reasoning": f"Evaluation failed: {str(e)}. Flagged for review."
            }
