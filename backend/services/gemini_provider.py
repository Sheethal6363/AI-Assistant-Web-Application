import os
import json
import urllib.request
import urllib.error
from typing import List, Dict, Any
from backend.services.ai_service import BaseAIProvider, AIService

class GeminiProvider(BaseAIProvider):
    """Google Gemini API provider integration supporting REST API and SDK."""

    def __init__(self, api_key: str = None, model: str = None, **kwargs):
        self.api_key = (api_key or os.environ.get("GEMINI_API_KEY", "")).strip()
        raw_model = (model or os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")).strip()
        if raw_model.startswith("models/"):
            raw_model = raw_model[len("models/"):].strip()
        self.model = raw_model or "gemini-3.5-flash"

    def generate_response(self, messages: List[Dict[str, str]], system_prompt: str = "") -> Dict[str, Any]:
        if not self.api_key:
            return {
                "success": False,
                "error": "GEMINI_API_KEY_MISSING",
                "message": "Gemini API key is missing. Please configure a valid GEMINI_API_KEY (from Google AI Studio) in your environment variables."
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
            # If SDK fails, fall back to REST API execution below
            pass

        # Fallback to direct REST API execution
        return self._generate_via_rest(messages, system_prompt)

    def _generate_via_rest(self, messages: List[Dict[str, str]], system_prompt: str) -> Dict[str, Any]:
        # Models to try if requested model returns 404 or is deprecated
        models_to_try = [self.model]
        fallbacks = ["gemini-3.5-flash", "gemini-3.6-flash", "gemini-3.7-flash", "gemini-flash-latest", "gemini-2.5-flash", "gemini-1.5-flash"]
        for fb in fallbacks:
            clean_fb = fb.replace("models/", "").strip()
            if clean_fb not in models_to_try:
                models_to_try.append(clean_fb)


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

        payload = json.dumps({"contents": contents}).encode("utf-8")
        last_error = None

        for model_candidate in models_to_try:
            for api_version in ["v1beta", "v1"]:
                try:
                    url = f"https://generativelanguage.googleapis.com/{api_version}/models/{model_candidate}:generateContent?key={self.api_key}"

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
                            "message": "Gemini API returned no response candidates."
                        }

                    parts = candidates[0].get("content", {}).get("parts", [])
                    text_response = "".join(part.get("text", "") for part in parts)

                    if not text_response:
                        return {
                            "success": False,
                            "error": "EMPTY_RESPONSE",
                            "message": "Gemini API returned an empty response text."
                        }

                    return {
                        "success": True,
                        "content": text_response,
                        "tokens": len(text_response.split()),
                        "provider": "Google Gemini",
                        "model": model_candidate
                    }

                except urllib.error.HTTPError as e:
                    error_body = e.read().decode("utf-8") if e.fp else str(e)
                    last_error = f"Gemini API error ({e.code}): {error_body}"
                    # If 404 (Model not found for this endpoint/key), try next version/candidate
                    if e.code == 404:
                        continue
                    # For auth (400/401/403) or quota (429) errors, break and return immediate error
                    return {
                        "success": False,
                        "error": f"HTTP_{e.code}",
                        "message": f"Gemini API Error ({e.code}). Please verify your GEMINI_API_KEY in Render environment settings. Details: {error_body}"
                    }
                except Exception as ex:
                    last_error = f"Failed to connect to Gemini API: {str(ex)}"
                    continue

        return {
            "success": False,
            "error": "GEMINI_MODEL_UNAVAILABLE",
            "message": f"Gemini API model '{self.model}' is unreachable or invalid. {last_error or ''} Please check your GEMINI_API_KEY and GEMINI_MODEL in Render environment settings."
        }

# Register Gemini provider
AIService.register_provider("gemini", GeminiProvider)

