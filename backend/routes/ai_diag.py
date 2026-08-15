from flask import Blueprint, request, current_app
from backend.services.ai_service import AIService
from backend.utils.helpers import api_response, api_error

ai_diag_bp = Blueprint("ai_diag", __name__, url_prefix="/api/ai")

@ai_diag_bp.route("/health", methods=["GET"])
def ai_health_check():
    """Diagnostic endpoint to check AI provider configuration status without revealing keys."""
    provider_name = current_app.config.get("AI_PROVIDER", "openai").lower()
    openai_key = current_app.config.get("OPENAI_API_KEY", "")
    gemini_key = current_app.config.get("GEMINI_API_KEY", "")

    configured = False
    active_provider = provider_name

    if provider_name == "gemini":
        configured = bool(gemini_key)
    elif provider_name == "openai":
        configured = bool(openai_key)
    else:
        configured = bool(gemini_key or openai_key)
        if gemini_key:
            active_provider = "gemini"
        elif openai_key:
            active_provider = "openai"

    return api_response(
        success=True,
        data={
            "active_provider": active_provider,
            "configured": configured,
            "openai_configured": bool(openai_key),
            "gemini_configured": bool(gemini_key),
            "openai_model": current_app.config.get("OPENAI_MODEL"),
            "gemini_model": current_app.config.get("GEMINI_MODEL")
        },
        message="AI Configuration Diagnostic Check"
    )

@ai_diag_bp.route("/test", methods=["POST"])
def ai_test_endpoint():
    """Diagnostic endpoint to send a direct test message to the AI provider."""
    data = request.get_json() or {}
    test_message = data.get("message", "What is Python?").strip()

    provider_name = current_app.config.get("AI_PROVIDER", "openai").lower()
    openai_key = current_app.config.get("OPENAI_API_KEY", "")
    gemini_key = current_app.config.get("GEMINI_API_KEY", "")

    if provider_name == "gemini" and gemini_key:
        provider = AIService.get_provider("gemini", api_key=gemini_key, model=current_app.config.get("GEMINI_MODEL"))
    elif provider_name == "openai" and openai_key:
        provider = AIService.get_provider("openai", api_key=openai_key, model=current_app.config.get("OPENAI_MODEL"))
    elif gemini_key:
        provider = AIService.get_provider("gemini", api_key=gemini_key, model=current_app.config.get("GEMINI_MODEL"))
    elif openai_key:
        provider = AIService.get_provider("openai", api_key=openai_key, model=current_app.config.get("OPENAI_MODEL"))
    else:
        return api_error(
            "ERROR: No AI API key configured. Please set GEMINI_API_KEY or OPENAI_API_KEY in your .env file.",
            status_code=400
        )

    system_prompt = current_app.config.get("DEFAULT_SYSTEM_PROMPT", "")
    messages = [{"role": "user", "content": test_message}]

    result = provider.generate_response(messages, system_prompt=system_prompt)

    if not result.get("success"):
        return api_error(result.get("message", "AI provider test failed."), status_code=500, errors=result)

    return api_response(
        success=True,
        data={
            "request_message": test_message,
            "response": result.get("content"),
            "provider": result.get("provider"),
            "model": result.get("model")
        },
        message="AI provider test completed successfully."
    )
