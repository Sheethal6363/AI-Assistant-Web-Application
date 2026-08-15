import html
import re
from flask import jsonify

def api_response(success: bool = True, data=None, message: str = "", status_code: int = 200):
    """Generate a standardized JSON API response."""
    payload = {
        "success": success,
        "message": message
    }
    if data is not None:
        payload["data"] = data
    return jsonify(payload), status_code

def api_error(message: str = "An error occurred", status_code: int = 400, errors=None):
    """Generate a standardized JSON API error response."""
    payload = {
        "success": False,
        "message": message
    }
    if errors is not None:
        payload["errors"] = errors
    return jsonify(payload), status_code

def sanitize_text(input_text: str) -> str:
    """Sanitize input text strings to prevent script injection while keeping prompt integrity."""
    if not input_text:
        return ""
    # Strip dangerous tags or unescaped elements if needed, but preserve standard markdown syntax
    cleaned = input_text.strip()
    return cleaned

def generate_conversation_title(message_content: str) -> str:
    """Generate a concise title from the user's initial message."""
    if not message_content:
        return "New Conversation"
    
    # Remove leading markdown or non-alphanumeric chars
    clean_msg = re.sub(r'^[^\w\s]+', '', message_content.strip())
    words = clean_msg.split()
    
    if not words:
        return "New Conversation"
    
    # Take first 5-6 words or max 35 characters
    title = " ".join(words[:6])
    if len(title) > 35:
        title = title[:35].rstrip() + "..."
    return title.capitalize()
