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
    def generate():
        # 标准 SSE 帧：data: <json>\n\n，能被浏览器 DevTools 的 EventStream 面板识别
        def sse(payload: dict) -> str:
            return "data: " + json.dumps(payload, ensure_ascii=False) + "\n\n"

        if not chatData.content or not chatData.content.strip():
            raise BusinessError("content 不能为空", code=400)
        chatService = ChatService(db)
        isNewConv = False
        # 没带会话 id 就先建会话；带了的直接用
        if chatData.conversationId is None:
            chatData.conversationId = chatService.createConversation(
                userId=user.id, title="新的会话"
            ).id
            isNewConv = True

        # 1. 用户消息落库 + 首帧把会话 id 告诉前端（新会话必须靠这个拿到 id）
        chatService.createMessage(
            userId=user.id,
            role="user",
            conversationId=chatData.conversationId,
            content=chatData.content,
        )
        yield sse(
            {
                "type": streamResType[StreamResTypeEnum.MESSAGE_DOWN_DB],
                "description": StreamResTypeEnum.MESSAGE_DOWN_DB,
                "conversationId": chatData.conversationId,
            }
        )
        message_his = []
        messages:list[ChatCompletionMessageParam] = [
            {"role": "system", "content": "你是一个有帮助的中文 AI 助手。"},
        ]
        if not isNewConv:
            message_his = chatService.messages_of_conversation(
                conversationId=chatData.conversationId,
                userId=user.id
            )
        for item in message_his:
            if item.role == "user":
                messages.append(ChatCompletionUserMessageParam(role="user", content=item.content))
            elif item.role == "assistant":
                messages.append(ChatCompletionAssistantMessageParam(role="assistant", content=item.content))
        
        # 2. 调模型拿流，逐块吐增量
        stream = create_openai_client().chat.completions.create(
            model=config.OPENAI_MODEL,
            messages=messages,
            stream=True,
            temperature=0.4,
        )
        answer_parts: list[str] = []
        for chunk in stream:
            text = chunk.choices[0].delta.content or ""
            if text:
                answer_parts.append(text)
                yield sse(
                    {
                        "type": streamResType[StreamResTypeEnum.MESSAGE_DELTA],
                        "description": StreamResTypeEnum.MESSAGE_DELTA,
                        "delta": text,
                    }
                )

        # 3. AI 回复整段落库，末帧返回落库后的消息（序列化成 dict）
        answer = "".join(answer_parts)
        message = chatService.createMessage(
            userId=user.id,
            role="assistant",
            conversationId=chatData.conversationId,
            content=answer,
            metadata_json={"model": config.OPENAI_MODEL},
        )
        yield sse(
            {
                "type": streamResType[StreamResTypeEnum.MODEL_DOWN_DB],
                "description": StreamResTypeEnum.MODEL_DOWN_DB,
                "message": MessageResponse.model_validate(message).model_dump(mode="json"),
            }
        )

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
