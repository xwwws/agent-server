from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.entities import Message, Conversation


class MessageRepository:
    def __init__(_this, db: Session) -> None:
        _this.db = db

    def insetMessage(
        _this,
        conversationId: str,
        content: str,
        role: str,
        metadata_json: dict | None = None,
    ) -> Message:
        message = Message(
            conversation_id=conversationId,
            content=content,
            role=role,
            metadata_json=metadata_json,
        )
        _this.db.add(message)
        _this.db.commit()
        _this.db.refresh(message)
        return message

    def getMessagesByConversationId(
        _this,
        userId: str,
        conversationId: str,
    ):
        stmt = (
            select(Message)
            .join(Conversation, Conversation.id == Message.conversation_id)
            .where(
                Message.conversation_id == conversationId,
                Conversation.user_id == userId,
            )
            .order_by(Message.created_at.asc())
        )
        return _this.db.execute(stmt).scalars().all()
