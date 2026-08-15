from datetime import datetime, timezone
from backend.models import db

class Conversation(db.Model):
    """Conversation metadata database model."""
    __tablename__ = "conversations"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True, index=True)
    session_id = db.Column(db.String(100), nullable=True, index=True)
    title = db.Column(db.String(255), nullable=False, default="New Conversation")
    is_pinned = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    messages = db.relationship(
        "Message",
        backref="conversation",
        lazy=True,
        cascade="all, delete-orphan",
        order_by="Message.timestamp.asc()"
    )

    def to_dict(self, include_messages: bool = False) -> dict:
        """Return dict representation of the conversation."""
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "title": self.title,
            "is_pinned": self.is_pinned,
            "message_count": len(self.messages),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
        if include_messages:
            data["messages"] = [msg.to_dict() for msg in self.messages]
        return data

    def __repr__(self) -> str:
        return f"<Conversation {self.id}: '{self.title}'>"
