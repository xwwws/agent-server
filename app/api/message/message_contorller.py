from typing import Optional

from fastapi import APIRouter, Query

from app.api.deps import CurrentUser, DB_Dep
from app.common.response import ApiResponse, success
from .message_service import MessageService

router = APIRouter(prefix="/message", tags=["消息"])


@router.post("")
def sendMessage(
    user: CurrentUser,
    db: DB_Dep,
    conversation_id: Optional[str] = Query(None, description="可选会话ID"),
    content: str = Query(str, description="消息内容"),
):

    return success(
        MessageService(db).createMessageToConversation(
            conversationId=conversation_id, userId=user.id,content=content
        )
    )
