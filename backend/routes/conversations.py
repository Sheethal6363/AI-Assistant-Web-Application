from flask import Blueprint, request, session, make_response
from backend.models import db, Conversation, Message
from backend.utils.helpers import api_response, api_error
from backend.utils.security import get_or_create_session_id, get_current_user_id

conversations_bp = Blueprint("conversations", __name__, url_prefix="/api/conversations")

def _get_conversation_scope():
    """Helper to return query filter for user_id or session_id."""
    user_id = get_current_user_id()
    if user_id:
        return Conversation.user_id == user_id
    session_id = get_or_create_session_id()
    return Conversation.session_id == session_id

@conversations_bp.route("", methods=["GET"])
def list_conversations():
    """List all conversations ordered by recent activity."""
    filter_cond = _get_conversation_scope()
    conversations = Conversation.query.filter(filter_cond).order_by(
        Conversation.is_pinned.desc(),
        Conversation.updated_at.desc()
    ).all()

    return api_response(
        success=True,
        data=[c.to_dict() for c in conversations]
    )

@conversations_bp.route("", methods=["POST"])
def create_conversation():
    """Create a new empty conversation."""
    data = request.get_json() or {}
    title = data.get("title", "New Conversation").strip()
    
    user_id = get_current_user_id()
    session_id = get_or_create_session_id()

    conv = Conversation(
        title=title,
        user_id=user_id,
        session_id=session_id if not user_id else None
    )
    db.session.add(conv)
    db.session.commit()

    return api_response(
        success=True,
        data=conv.to_dict(include_messages=True),
        message="Conversation created successfully.",
        status_code=201
    )

@conversations_bp.route("/<int:conv_id>", methods=["GET"])
def get_conversation(conv_id):
    """Retrieve full details and messages of a specific conversation."""
    filter_cond = _get_conversation_scope()
    conv = Conversation.query.filter(filter_cond, Conversation.id == conv_id).first()

    if not conv:
        return api_error("Conversation not found.", status_code=404)

    return api_response(
        success=True,
        data=conv.to_dict(include_messages=True)
    )

@conversations_bp.route("/<int:conv_id>", methods=["PUT"])
def update_conversation(conv_id):
    """Update title or pinned status of a conversation."""
    filter_cond = _get_conversation_scope()
    conv = Conversation.query.filter(filter_cond, Conversation.id == conv_id).first()

    if not conv:
        return api_error("Conversation not found.", status_code=404)

    data = request.get_json() or {}
    if "title" in data:
        new_title = data["title"].strip()
        if new_title:
            conv.title = new_title

    if "is_pinned" in data:
        conv.is_pinned = bool(data["is_pinned"])

    db.session.commit()

    return api_response(
        success=True,
        data=conv.to_dict(),
        message="Conversation updated successfully."
    )

@conversations_bp.route("/<int:conv_id>", methods=["DELETE"])
def delete_conversation(conv_id):
    """Delete a conversation and all its messages."""
    filter_cond = _get_conversation_scope()
    conv = Conversation.query.filter(filter_cond, Conversation.id == conv_id).first()

    if not conv:
        return api_error("Conversation not found.", status_code=404)

    db.session.delete(conv)
    db.session.commit()

    return api_response(
        success=True,
        message="Conversation deleted successfully."
    )

@conversations_bp.route("/search", methods=["GET"])
def search_conversations():
    """Search conversations by title or message content."""
    query_str = request.args.get("q", "").strip()
    if not query_str:
        return list_conversations()

    filter_cond = _get_conversation_scope()
    
    # Subquery for searching message contents
    matched_convs = Conversation.query.filter(filter_cond).join(Message).filter(
        (Conversation.title.ilike(f"%{query_str}%")) | (Message.content.ilike(f"%{query_str}%"))
    ).distinct().order_by(Conversation.updated_at.desc()).all()

    return api_response(
        success=True,
        data=[c.to_dict() for c in matched_convs]
    )

@conversations_bp.route("/<int:conv_id>/export", methods=["GET"])
def export_conversation(conv_id):
    """Export conversation content as Markdown file download."""
    filter_cond = _get_conversation_scope()
    conv = Conversation.query.filter(filter_cond, Conversation.id == conv_id).first()

    if not conv:
        return api_error("Conversation not found.", status_code=404)

    fmt = request.args.get("format", "md").lower()
    
    lines = [f"# {conv.title}", f"*Exported on: {conv.updated_at}*\n", "---"]
    for msg in conv.messages:
        role_label = "👤 You" if msg.role == "user" else "🤖 AI Assistant"
        lines.append(f"### {role_label} ({msg.timestamp.strftime('%Y-%m-%d %H:%M')})")
        lines.append(f"{msg.content}\n")
    
    export_content = "\n".join(lines)
    
    response = make_response(export_content)
    file_ext = "md" if fmt == "md" else "txt"
    safe_title = "".join(c for c in conv.title if c.isalnum() or c in (" ", "_", "-")).rstrip()
    filename = f"{safe_title or 'chat_export'}.{file_ext}"
    
    response.headers["Content-Type"] = "text/markdown; charset=utf-8" if fmt == "md" else "text/plain; charset=utf-8"
    response.headers["Content-Disposition"] = f"attachment; filename=\"{filename}\""
    return response
