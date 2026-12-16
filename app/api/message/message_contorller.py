from typing import Annotated

from fastapi import APIRouter, Query

from app.api.deps import CurrentUser, DB_Dep
from app.common.response import ApiResponse, success
from .message_service import MessageService

router = APIRouter(prefix="/message", tags=["消息"])


@router.post("")
def sendMessage(
    user: CurrentUser,
    db: DB_Dep,
    content: Annotated[str, Query(description="消息内容")],
    conversation_id: Annotated[str | None, Query(description="消息内容")] = None,
):

    return success(
        MessageService(db).createMessageToConversation(
            conversationId=conversation_id, userId=user.id,content=content
        )
    )
