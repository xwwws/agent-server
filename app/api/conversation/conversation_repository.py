from sqlalchemy import select
from sqlalchemy.orm import Session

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
