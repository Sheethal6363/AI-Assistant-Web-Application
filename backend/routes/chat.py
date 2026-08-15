from flask import Blueprint, request, current_app
from backend.models import db, Conversation, Message
from backend.services.ai_service import AIService
from backend.utils.helpers import api_response, api_error, sanitize_text, generate_conversation_title
from backend.utils.security import get_or_create_session_id, get_current_user_id

chat_bp = Blueprint("chat", __name__, url_prefix="/api/chat")

@chat_bp.route("", methods=["POST"])
def send_message():
    """Process user message, generate AI response with context, and store in DB."""
    data = request.get_json() or {}
    raw_message = data.get("message", "")
    user_message_content = sanitize_text(raw_message)

    if not user_message_content:
        return api_error("Message cannot be empty.", status_code=400)

    conv_id = data.get("conversation_id")
    user_id = get_current_user_id()
    session_id = get_or_create_session_id()

    # Retrieve or create conversation
    conv = None
    if conv_id:
        filter_cond = (Conversation.user_id == user_id) if user_id else (Conversation.session_id == session_id)
        conv = Conversation.query.filter(filter_cond, Conversation.id == conv_id).first()

    if not conv:
        initial_title = generate_conversation_title(user_message_content)
        conv = Conversation(
            title=initial_title,
            user_id=user_id,
            session_id=session_id if not user_id else None
        )
        db.session.add(conv)
        db.session.commit()

    # Save User message to DB
    user_msg_obj = Message(
        conversation_id=conv.id,
        role="user",
        content=user_message_content
    )
    db.session.add(user_msg_obj)
    db.session.commit()

    # Build context history for AI
    max_context = current_app.config.get("MAX_CONTEXT_MESSAGES", 10)
    history_messages = Message.query.filter_by(conversation_id=conv.id).order_by(
        Message.timestamp.asc()
    ).all()

    # Convert to standard format
    formatted_messages = [
        {"role": msg.role, "content": msg.content}
        for msg in history_messages[-max_context:]
    ]

    # Select AI provider strictly according to configuration & API keys
    provider_name = current_app.config.get("AI_PROVIDER", "openai").lower()
    openai_key = current_app.config.get("OPENAI_API_KEY", "")
    gemini_key = current_app.config.get("GEMINI_API_KEY", "")

    selected_provider_name = None
    if provider_name == "gemini" and gemini_key:
        selected_provider_name = "gemini"
        provider = AIService.get_provider("gemini", api_key=gemini_key, model=current_app.config.get("GEMINI_MODEL"))
    elif provider_name == "openai" and openai_key:
        selected_provider_name = "openai"
        provider = AIService.get_provider("openai", api_key=openai_key, model=current_app.config.get("OPENAI_MODEL"))
    elif gemini_key:
        selected_provider_name = "gemini"
        provider = AIService.get_provider("gemini", api_key=gemini_key, model=current_app.config.get("GEMINI_MODEL"))
    elif openai_key:
        selected_provider_name = "openai"
        provider = AIService.get_provider("openai", api_key=openai_key, model=current_app.config.get("OPENAI_MODEL"))
    else:
        current_app.logger.error("[CHAT] Error: Neither GEMINI_API_KEY nor OPENAI_API_KEY is configured.")
        return api_error(
            "AI service unavailable. No AI API key is configured. Please add GEMINI_API_KEY or OPENAI_API_KEY in your .env file.",
            status_code=400
        )

    current_app.logger.info(f"[CHAT] User message received: '{user_message_content[:40]}...'")
    current_app.logger.info(f"[CHAT] Conversation ID: {conv.id}")
    current_app.logger.info(f"[CHAT] Selected Provider: {selected_provider_name}")
    current_app.logger.info("[CHAT] Calling AI provider...")

    system_prompt = current_app.config.get("DEFAULT_SYSTEM_PROMPT", "")
    ai_result = provider.generate_response(formatted_messages, system_prompt=system_prompt)

    # Strictly report error if AI request fails (DO NOT FALL BACK TO MOCK SLIENTLY)
    if not ai_result.get("success"):
        error_msg = ai_result.get("message", "AI provider request failed.")
        current_app.logger.error(f"[CHAT] AI Provider Error: {error_msg}")
        return api_error(
            f"AI service request failed. Details: {error_msg}",
            status_code=500
        )

    current_app.logger.info("[CHAT] AI response received successfully.")

    ai_content = ai_result.get("content", "")
    tokens = ai_result.get("tokens", 0)

    # Save Assistant message to DB
    assistant_msg_obj = Message(
        conversation_id=conv.id,
        role="assistant",
        content=ai_content,
        tokens=tokens
    )
    db.session.add(assistant_msg_obj)
    
    # Touch conversation updated_at timestamp
    conv.updated_at = db.func.now()
    db.session.commit()

    return api_response(
        success=True,
        data={
            "conversation_id": conv.id,
            "conversation_title": conv.title,
            "user_message": user_msg_obj.to_dict(),
            "ai_response": assistant_msg_obj.to_dict(),
            "provider": ai_result.get("provider", "AI")
        },
        message="Message processed successfully."
    )

@chat_bp.route("/regenerate", methods=["POST"])
def regenerate_response():
    """Regenerate the latest AI response in a conversation."""
    data = request.get_json() or {}
    conv_id = data.get("conversation_id")
    if not conv_id:
        return api_error("Conversation ID is required for regeneration.", status_code=400)

    user_id = get_current_user_id()
    session_id = get_or_create_session_id()
    filter_cond = (Conversation.user_id == user_id) if user_id else (Conversation.session_id == session_id)
    
    conv = Conversation.query.filter(filter_cond, Conversation.id == conv_id).first()
    if not conv:
        return api_error("Conversation not found.", status_code=404)

    # Find last assistant message and remove it if present
    last_msg = Message.query.filter_by(conversation_id=conv.id).order_by(Message.timestamp.desc()).first()
    if last_msg and last_msg.role == "assistant":
        db.session.delete(last_msg)
        db.session.commit()

    # Re-fetch history
    max_context = current_app.config.get("MAX_CONTEXT_MESSAGES", 10)
    history_messages = Message.query.filter_by(conversation_id=conv.id).order_by(
        Message.timestamp.asc()
    ).all()

    if not history_messages:
        return api_error("No messages to regenerate.", status_code=400)

    formatted_messages = [
        {"role": msg.role, "content": msg.content}
        for msg in history_messages[-max_context:]
    ]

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
            "AI service unavailable. No AI API key is configured in your .env file.",
            status_code=400
        )

    system_prompt = current_app.config.get("DEFAULT_SYSTEM_PROMPT", "")
    ai_result = provider.generate_response(formatted_messages, system_prompt=system_prompt)

    if not ai_result.get("success"):
        return api_error(
            f"AI response regeneration failed: {ai_result.get('message')}",
            status_code=500
        )

    ai_content = ai_result.get("content", "")
    tokens = ai_result.get("tokens", 0)

    new_assistant_msg = Message(
        conversation_id=conv.id,
        role="assistant",
        content=ai_content,
        tokens=tokens
    )
    db.session.add(new_assistant_msg)
    db.session.commit()

    return api_response(
        success=True,
        data={
            "conversation_id": conv.id,
            "ai_response": new_assistant_msg.to_dict()
        },
        message="Response regenerated successfully."
    )
