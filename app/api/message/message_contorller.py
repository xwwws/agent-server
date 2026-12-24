from typing import Annotated

from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse
from openai.types.chat import ChatCompletion
from app.api.deps import CurrentUser, DB_Dep, OpenAI_Dep
from app.common.response import ApiResponse, success
from .message_schema import MessageResponse
from .message_service import MessageService

router = APIRouter(prefix="/message", tags=["消息"])


@router.get(
    "", summary="获取会话所有消息", response_model=ApiResponse[list[MessageResponse]],
)
def getConversationMessages(
    db: DB_Dep,
    user: CurrentUser,
    conversationId: Annotated[str, Query(description="会话Id")],
):
    return success(
        MessageService(db).getMessagesByConversationId(
            userId=user.id, conversationId=conversationId,
        ),
    )


@router.post("", summary="发送消息", response_model=ApiResponse[MessageResponse])
async def sendMessage(
    user: CurrentUser,
    db: DB_Dep,
    content: Annotated[str, Query(description="消息内容")],
    openai: OpenAI_Dep,
    conversation_id: Annotated[str | None, Query(description="消息内容")] = None,
):

    return success(
        await MessageService(db).createMessageToConversation(
            conversationId=conversation_id,
            userId=user.id,
            content=content,
            openai=openai,
        ),
    )
