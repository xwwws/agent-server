import json

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from app.api.chat.chat_service import ChatService
from app.api.conversation.conversation_service import ConversationService
from app.api.deps import CurrentUser, DB_Dep
from app.api.message.message_schema import MessageResponse
from app.common.exceptions import BusinessError
from app.core.config import config
from app.core.openai_config import create_openai_client
from .chat_schema import StreamChatContent, StreamResTypeEnum, streamResType
from openai.types.chat import ChatCompletionAssistantMessageParam, ChatCompletionMessageParam, ChatCompletionUserMessageParam
router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", summary="流式会话")
def streamChat(db: DB_Dep, user: CurrentUser, chatData: StreamChatContent):
    return ChatService(db=db,userId=user.id).streamChat(chatData=chatData)
