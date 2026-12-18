from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette import status

from app.db.entities import Conversation


class ConversationRepository:
    def __init__(_this, db: Session) -> None:
        _this.db = db

    def list_for_user(_this, userId: str):
        return list(_this.db.scalars(
            select(Conversation)
            .where(Conversation.user_id == userId)
            .order_by(Conversation.created_at.desc())
        ))

    def inset_conversation(_this, userId: str, title: str = "新的会话"):
        conversation = Conversation(user_id=userId, title=title)
        _this.db.add(conversation)
        _this.db.commit()
        _this.db.refresh(conversation)
        return conversation

    def del_conversation(_this, userId: str, conversationId: str):
        conversation = _this.db.get(Conversation, conversationId)
        if conversation is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="未查询到该会话")
        if conversation.user_id == userId:
            _this.db.delete(conversation)
            _this.db.commit()
        return True

    def update_conversation_title(self, conversation_id: str, title: str):
        conv = self.db.get(Conversation,conversation_id)
        if not conv:
            return None
        conv.title = title
        self.db.commit()
        self.db.refresh(conv)
        return conv
    def get_conversation_by_id_and_user_id(self, conversation_id: str, user_id: str):
        conv = self.db.execute(
            select(Conversation)
            .where(Conversation.id == conversation_id, Conversation.user_id == user_id)
        ).scalar_one()
        return  conv

        
