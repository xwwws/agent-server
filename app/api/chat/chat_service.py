import uuid

from sqlalchemy.orm import Session

from app.db.entities import Conversation, Message


class ChatService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def createMessage(
        self,
        userId: str,
        role: str,
        conversationId: str,
        content: str,
        metadata_json: dict | None = None,
    ) -> Message:
        message = Message(
            role=role,
            conversation_id=conversationId,
            content=content,
            metadata_json=metadata_json,
        )
        self.db.add(message)
        self.db.commit()
        self.db.refresh(message)
        return message
