from sqlalchemy.orm import Session

from app.api.conversation.conversation_service import ConversationService
from app.api.message.message_repository import MessageRepository


class MessageService:
    def __init__(_this, db: Session, ) -> None:
        _this.db = db
        _this.conversationService = ConversationService(db)
        _this.messageRepository = MessageRepository(db)

    def createMessageToConversation(
        _this, userId: str, conversationId: str | None, content: str
    ):
        if conversationId is None:
            conversationId = _this.conversationService.createConversation(userId).id
        return _this.messageRepository.insetMessage(
            conversationId=conversationId, content=content
        )
    def getMessagesByConversationId(
        _this,
        userId: str,
        conversationId: str,
    ):
        return _this.messageRepository.getMessagesByConversationId(
            userId=userId,
            conversationId=conversationId
        )
        
