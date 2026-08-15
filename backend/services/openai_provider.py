import os
from typing import List, Dict, Any
from backend.services.ai_service import BaseAIProvider, AIService

class OpenAIProvider(BaseAIProvider):
    """OpenAI API provider integration."""

    def __init__(self, api_key: str = None, model: str = None, **kwargs):
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        self.model = model or os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

    def generate_response(self, messages: List[Dict[str, str]], system_prompt: str = "") -> Dict[str, Any]:
        if not self.api_key:
            return {
                "success": False,
                "error": "OPENAI_API_KEY_MISSING",
                "message": "OpenAI API key is missing. Please set OPENAI_API_KEY in your .env file."
            }

        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)

            formatted_messages = []
            if system_prompt:
                formatted_messages.append({"role": "system", "content": system_prompt})
            
            for msg in messages:
                role = msg.get("role", "user")
                content = msg.get("content", "")
                if role in ("user", "assistant", "system") and content:
                    formatted_messages.append({"role": role, "content": content})

            response = client.chat.completions.create(
                model=self.model,
                messages=formatted_messages,
                temperature=0.7,
                max_tokens=1500
            )

            assistant_content = response.choices[0].message.content
            total_tokens = response.usage.total_tokens if response.usage else 0

            return {
                "success": True,
                "content": assistant_content,
                "tokens": total_tokens,
                "provider": "OpenAI",
                "model": self.model
            }

        except Exception as e:
            error_str = str(e)
            return {
                "success": False,
                "error": "OPENAI_API_ERROR",
                "message": f"OpenAI API request failed: {error_str}"
            }

# Register OpenAI provider
AIService.register_provider("openai", OpenAIProvider)
