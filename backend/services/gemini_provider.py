import os
import json
import urllib.request
import urllib.error
from typing import List, Dict, Any
from backend.services.ai_service import BaseAIProvider, AIService

class GeminiProvider(BaseAIProvider):
    """Google Gemini API provider integration supporting REST API and SDK."""

    def __init__(self, api_key: str = None, model: str = None, **kwargs):
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY", "")
        self.model = model or os.environ.get("GEMINI_MODEL", "gemini-1.5-flash")

    def generate_response(self, messages: List[Dict[str, str]], system_prompt: str = "") -> Dict[str, Any]:
        if not self.api_key:
            return {
                "success": False,
                "error": "GEMINI_API_KEY_MISSING",
                "message": "Gemini API key is missing. Please set GEMINI_API_KEY in your .env file."
            }

        # Attempt using google-generativeai SDK if installed
        try:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            
            # Format prompt string or contents
            prompt_parts = []
            if system_prompt:
                prompt_parts.append(f"System Instructions: {system_prompt}\n")

            for msg in messages:
                role = "User" if msg.get("role") == "user" else "Assistant"
                prompt_parts.append(f"{role}: {msg.get('content', '')}")

            full_prompt = "\n".join(prompt_parts)
            model_instance = genai.GenerativeModel(self.model)
            response = model_instance.generate_content(full_prompt)

            if response and response.text:
                return {
                    "success": True,
                    "content": response.text,
                    "tokens": len(response.text.split()),
                    "provider": "Google Gemini (SDK)",
                    "model": self.model
                }
        except ImportError:
            pass # Fall back to REST API if SDK not installed
        except Exception as sdk_err:
            # If SDK throws specialized error, log or proceed to REST API fallback
            pass

        # Fallback to direct REST API execution
        return self._generate_via_rest(messages, system_prompt)

    def _generate_via_rest(self, messages: List[Dict[str, str]], system_prompt: str) -> Dict[str, Any]:
        try:
            contents = []
            if system_prompt:
                contents.append({
                    "role": "user",
                    "parts": [{"text": f"[System Instructions]: {system_prompt}"}]
                })
                contents.append({
                    "role": "model",
                    "parts": [{"text": "Understood. I will follow these instructions."}]
                })

            for msg in messages:
                role = "user" if msg.get("role") == "user" else "model"
                text = msg.get("content", "")
                if text:
                    contents.append({
                        "role": role,
                        "parts": [{"text": text}]
                    })

            url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
            payload = json.dumps({"contents": contents}).encode("utf-8")

            req = urllib.request.Request(
                url,
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST"
            )

            with urllib.request.urlopen(req, timeout=30) as response:
                result_data = json.loads(response.read().decode("utf-8"))

            candidates = result_data.get("candidates", [])
            if not candidates:
                return {
                    "success": False,
                    "error": "NO_CANDIDATE",
                    "message": "Gemini API returned no candidates."
                }

            parts = candidates[0].get("content", {}).get("parts", [])
            text_response = "".join(part.get("text", "") for part in parts)

            if not text_response:
                return {
                    "success": False,
                    "error": "EMPTY_RESPONSE",
                    "message": "Gemini API returned an empty text response."
                }

            return {
                "success": True,
                "content": text_response,
                "tokens": len(text_response.split()),
                "provider": "Google Gemini",
                "model": self.model
            }

        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8") if e.fp else str(e)
            return {
                "success": False,
                "error": f"HTTP_{e.code}",
                "message": f"Gemini API error ({e.code}): {error_body}"
            }
        except Exception as ex:
            return {
                "success": False,
                "error": "CONNECTION_ERROR",
                "message": f"Failed to connect to Gemini API: {str(ex)}"
            }

# Register Gemini provider
AIService.register_provider("gemini", GeminiProvider)
