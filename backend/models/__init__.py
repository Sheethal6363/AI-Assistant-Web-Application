from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from backend.models.user import User
from backend.models.conversation import Conversation
from backend.models.message import Message

__all__ = ["db", "User", "Conversation", "Message"]
