import re
from flask import Blueprint, request, session
from backend.models import db, User
from backend.utils.helpers import api_response, api_error

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

@auth_bp.route("/signup", methods=["POST"])
def signup():
    """Register a new user account."""
    data = request.get_json() or {}
    username = data.get("username", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    confirm_password = data.get("confirm_password", "")

    # Validation
    errors = {}
    if not username or len(username) < 3:
        errors["username"] = "Username must be at least 3 characters long."
    elif not re.match(r"^[a-zA-Z0-9_]+$", username):
        errors["username"] = "Username can only contain letters, numbers, and underscores."

    if not email or not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        errors["email"] = "Please enter a valid email address."

    if not password or len(password) < 6:
        errors["password"] = "Password must be at least 6 characters long."

    if confirm_password and password != confirm_password:
        errors["confirm_password"] = "Passwords do not match."

    if errors:
        return api_error("Registration validation failed", status_code=400, errors=errors)

    # Check uniqueness
    if User.query.filter_by(username=username).first():
        return api_error("Username is already taken.", status_code=409)

    if User.query.filter_by(email=email).first():
        return api_error("An account with this email already exists.", status_code=409)

    # Create User
    new_user = User(username=username, email=email)
    new_user.set_password(password)

    db.session.add(new_user)
    db.session.commit()

    # Log user in via session
    session["user_id"] = new_user.id
    session["username"] = new_user.username

    return api_response(
        success=True,
        data=new_user.to_dict(),
        message="Account created successfully!",
        status_code=201
    )

@auth_bp.route("/login", methods=["POST"])
def login():
    """Authenticate existing user."""
    data = request.get_json() or {}
    email_or_username = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email_or_username or not password:
        return api_error("Please provide both email/username and password.", status_code=400)

    user = User.query.filter(
        (User.email == email_or_username) | (User.username == email_or_username)
    ).first()

    if not user or not user.check_password(password):
        return api_error("Invalid credentials. Please check your email and password.", status_code=401)

    # Set session
    session["user_id"] = user.id
    session["username"] = user.username

    return api_response(
        success=True,
        data=user.to_dict(),
        message="Logged in successfully!"
    )

@auth_bp.route("/logout", methods=["POST"])
def logout():
    """Log out current user."""
    session.pop("user_id", None)
    session.pop("username", None)
    return api_response(success=True, message="Logged out successfully!")

@auth_bp.route("/me", methods=["GET"])
def get_current_user():
    """Get current session user data."""
    user_id = session.get("user_id")
    if not user_id:
        return api_response(
            success=True,
            data={"authenticated": False, "user": None},
            message="Guest user session."
        )

    user = User.query.get(user_id)
    if not user:
        session.pop("user_id", None)
        return api_response(
            success=True,
            data={"authenticated": False, "user": None}
        )

    return api_response(
        success=True,
        data={"authenticated": True, "user": user.to_dict()}
    )
