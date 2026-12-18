import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.entities import Conversation, Message


class ChatService:
    def __init__(self, db: Session) -> None:
        self.db = db
    def createConversation(
        self,
        userId: str,
        title: str,
    ):
        conv = Conversation(
            user_id=userId,
            title=title

        )
        self.db.add(conv)
        self.db.commit()
        self.db.refresh(conv)
        return conv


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

    def messages_of_conversation(
        self,
        conversationId:str,
        userId:str
    ):
        stmt = (
            select(Message)
            .join(Conversation,Conversation.id == Message.conversation_id)
            .where(
                Conversation.user_id == userId,
                Conversation.id == conversationId,
            )
            .order_by(Conversation.created_at.asc())
            .limit(100)
            .offset(0)
        )
        return self.db.execute(stmt).scalars().all()
