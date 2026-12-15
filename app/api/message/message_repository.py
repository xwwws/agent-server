from sqlalchemy.orm import Session

from app.db.entities import Message


class MessageRepository:
    def __init__(_this, db: Session) -> None:
        _this.db = db

    def insetMessage(_this, conversationId: str, content: str) -> Message:
        message = Message(conversation_id=conversationId, content=content)
        _this.db.add(message)
        _this.db.commit()
        _this.db.refresh(message)
        return message
