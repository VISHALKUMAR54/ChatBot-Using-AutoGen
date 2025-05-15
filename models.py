from datetime import datetime
from bson import ObjectId

# These are just model definitions for reference.
# Since we're using MongoDB, we don't need actual model classes like in SQLAlchemy.

class Chat:
    """
    Represents a chat session.
    """
    def __init__(self, title="New Chat", created_at=None, _id=None):
        self._id = _id or ObjectId()
        self.title = title
        self.created_at = created_at or datetime.now()
    
    def to_dict(self):
        return {
            "_id": str(self._id),
            "title": self.title,
            "created_at": self.created_at.isoformat()
        }

class Message:
    """
    Represents a chat message.
    """
    def __init__(self, chat_id, sender, content, timestamp=None, _id=None):
        self._id = _id or ObjectId()
        self.chat_id = chat_id
        self.sender = sender  # 'user' or 'bot'
        self.content = content
        self.timestamp = timestamp or datetime.now()
    
    def to_dict(self):
        return {
            "_id": str(self._id),
            "chat_id": self.chat_id,
            "sender": self.sender,
            "content": self.content,
            "timestamp": self.timestamp.isoformat()
        }
