import uuid
from functools import wraps
from flask import session
from backend.utils.helpers import api_error

def get_or_create_session_id() -> str:
    """Retrieve existing session ID or generate a unique anonymous session ID."""
    if "session_id" not in session:
        session["session_id"] = str(uuid.uuid4())
    return session["session_id"]

def get_current_user_id():
    """Retrieve current logged in user ID or None."""
    return session.get("user_id")

def login_required(f):
    """Decorator requiring a logged-in user session for protected routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return api_error("Authentication required. Please log in.", status_code=401)
        return f(*args, **kwargs)
    return decorated_function
