from sqlalchemy import select
from sqlalchemy.orm import Session
from app.api.conversation.conversation_repository import ConversationRepository
from app.db.entities import Conversation


class ConversationService:
    def __init__(_this, db: Session) -> None:
        _this.db = db
        _this.repository = ConversationRepository(db)

    def getConfersationsByUserID(_this, userId: str):
        """获取当前用户所有会话"""
        return _this.repository.list_for_user(userId)

    def createConversation(_this, userId):
        """创建会话"""
        return _this.repository.inset_conversation(userId)

    def delConversation(_this, userId: str, conversationId: str) -> None:
        """删除用户会话"""
        _this.repository.del_conversation(userId, conversationId)
        return
