import json

from fastapi import APIRouter
from app.api.chat.chat_service import ChatService
from app.api.deps import CurrentUser, DB_Dep, OpenAI_Dep, ToolRegistry_Dep
from app.api.chat.chat_schema import StreamChatContent

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", summary="流式会话")
async def stream_chat(
    db: DB_Dep,
    user: CurrentUser,
    chatData: StreamChatContent,
    openai: OpenAI_Dep,
    tool_registry: ToolRegistry_Dep,
):
    return await ChatService(
        db=db, userId=user.id, openai=openai, tool_registry=tool_registry
    ).streamChat(chatData=chatData)
