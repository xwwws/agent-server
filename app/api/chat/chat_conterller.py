import json

from fastapi import APIRouter
from app.api.chat.chat_service import ChatService
from app.api.deps import CurrentUser, DB_Dep
from app.api.chat.chat_schema import StreamChatContent
router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", summary="流式会话")
def stream_chat(db: DB_Dep, user: CurrentUser, chatData: StreamChatContent):
    return ChatService(db=db,userId=user.id).streamChat(chatData=chatData)
