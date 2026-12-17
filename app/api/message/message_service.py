import json

from openai import AsyncOpenAI
from sqlalchemy.orm import Session
from openai.types.chat import ChatCompletion
from app.api.conversation.conversation_service import ConversationService
from app.api.message.message_repository import MessageRepository
from app.api.message.message_schema import MessageResponse
from app.core.config import config
from app.db.entities import Message


class MessageService:
    def __init__(
        _this,
        db: Session,
    ) -> None:
        _this.db = db
        _this.conversationService = ConversationService(db)
        _this.messageRepository = MessageRepository(db)

    async def createMessageToConversation(
        _this,
        userId: str,
        conversationId: str | None,
        content: str,
        openai: AsyncOpenAI | None,
        
    ) -> MessageResponse | Message:
        # 判断是否有会话 没有会话创建会话
        if conversationId is None:
            conversationId = _this.conversationService.createConversation(userId).id
        # 保存用户发送的会话
        user_msg = _this.messageRepository.insetMessage(
            conversationId=conversationId, content=content, role="user"
        )
        if openai is None:
            return user_msg
        
        # 将用户会话发送给llm   拿到llm 返回的数据
        llm_res: ChatCompletion = await openai.chat.completions.create(
            model=config.OPENAI_MODEL, messages=[{"role": "user", "content": content}]
        )
        # 将大模型返回的消息添加到用户消息列表
        metadata_json, content = _this._gen_messge_metadata_json(llm_res)
        llm_msg = _this.messageRepository.insetMessage(
            conversationId=conversationId,
            content=content,
            metadata_json=metadata_json,
            role="assistant",
        )

        return MessageResponse.model_validate(llm_msg)

    def getMessagesByConversationId(
        _this,
        userId: str,
        conversationId: str,
    ):
        return _this.messageRepository.getMessagesByConversationId(
            userId=userId, conversationId=conversationId
        )

    def _gen_messge_metadata_json(_this, llm_data: ChatCompletion) -> tuple[dict, str ]:
        meateDataJson = {
            "model": llm_data.model,
            "finish_reason": llm_data.choices[0].finish_reason,
            "useage": (
                {
                    "prompt_tokens": llm_data.usage.prompt_tokens,
                    "completion_tokens": llm_data.usage.completion_tokens,
                    "total_tokens": llm_data.usage.total_tokens,
                }
                if llm_data.usage
                else {}
            ),
            "response_id": llm_data.id,
        }
        return (meateDataJson, llm_data.choices[0].message.content or "")
