import os
import logging
from flask import Flask, render_template, session
from flask_cors import CORS
from config import Config
from backend.models import db

def create_app(config_class=Config):
    """Flask application factory."""
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static"
    )
    app.config.from_object(config_class)

    # Enable CORS
    CORS(app)

    # Initialize Database
    db.init_app(app)

    # Register Blueprints
    from backend.routes.auth import auth_bp
    from backend.routes.conversations import conversations_bp
    from backend.routes.chat import chat_bp
    from backend.routes.ai_diag import ai_diag_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(conversations_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(ai_diag_bp)

    # Ensure instance folder exists for SQLite
    os.makedirs(app.config.get("INSTANCE_PATH", "instance"), exist_ok=True)

    # Create Database Tables within context
    with app.app_context():
        db.create_all()

    # Startup Configuration Check Log
    provider_name = app.config.get("AI_PROVIDER", "openai").upper()
    openai_status = "Configured" if app.config.get("OPENAI_API_KEY") else "Not configured"
    gemini_status = "Configured" if app.config.get("GEMINI_API_KEY") else "Not configured"

    print("=" * 60)
    print("NexusAI Backend Initialization:")
    print(f"  Active AI Provider : {provider_name}")
    print(f"  OpenAI API Key    : {openai_status}")
    print(f"  Gemini API Key    : {gemini_status}")
    if openai_status == "Not configured" and gemini_status == "Not configured":
        print("  WARNING: No AI API key configured. Set GEMINI_API_KEY or OPENAI_API_KEY in .env.")
    print("=" * 60)

    # Health check path for Render / Cloud monitoring
    @app.route("/healthz")
    def health_check():
        return "OK", 200

    # Route: Landing Page
    @app.route("/")
    def index():
        return render_template("index.html")

    # Route: Chat Dashboard
    @app.route("/chat")
    def chat():
        return render_template("chat.html")

    # Route: Login Page
    @app.route("/login")
    def login_page():
        return render_template("login.html")

    # Route: Signup Page
    @app.route("/signup")
    def signup_page():
        return render_template("signup.html")

    # Page Error Handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template("index.html"), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template("index.html"), 500

    return app

app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=app.config["DEBUG"])
