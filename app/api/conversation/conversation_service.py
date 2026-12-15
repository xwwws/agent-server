from sqlalchemy import select
from sqlalchemy.orm import Session
from app.api.conversation.conversation_repository import ConversationRepository
from app.db.entities import Conversation

class ConversationService:
    def __init__(_this,db:Session) -> None:
        _this.db = db
        _this.repository = ConversationRepository(db)

    def getConfersationsByUserID(_this, userId):
        '''获取当前用户所有会话 '''
        return _this.repository.list_for_user(userId)
    def createConversation(_this, userId):
        return _this.repository.inset_conversation(userId)

