from datetime import datetime, timezone
from backend.models import db

class Message(db.Model):
    """Chat message database model."""
    __tablename__ = "messages"

    id = db.Column(db.Integer, primary_key=True)
    conversation_id = db.Column(
        db.Integer,
        db.ForeignKey("conversations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    role = db.Column(db.String(20), nullable=False)  # 'user', 'assistant', 'system'
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    tokens = db.Column(db.Integer, nullable=True, default=0)

    def to_dict(self) -> dict:
        """Return dict representation of the message."""
        return {
            "id": self.id,
            "conversation_id": self.conversation_id,
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "tokens": self.tokens
        }

    def __repr__(self) -> str:
        return f"<Message {self.id} ({self.role})>"
