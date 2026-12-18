import json

from fastapi.responses import StreamingResponse
from openai import AsyncOpenAI
from sqlalchemy.orm import Session
from app.api.chat.chat_repository import ChatRepository
from app.api.chat.chat_schema import StreamChatContent, StreamResTypeEnum, streamResType
from app.api.conversation.conversation_repository import ConversationRepository
from app.api.conversation.conversation_schema import ConversationResponse
from app.api.llm.llm_service import llm_service
from app.api.message.message_schema import MessageResponse
from app.common.exceptions import BusinessError
from openai.types.chat import (
    ChatCompletionMessageParam,
    ChatCompletionAssistantMessageParam,
    ChatCompletionUserMessageParam,
)

from app.core.config import config


class ChatService:
    def __init__(self, db: Session, userId: str, openai: AsyncOpenAI) -> None:
        self.chatRepository = ChatRepository(db)
        self.conversationRepository = ConversationRepository(db)
        self.userId = userId
        self.openai = openai

    async def _generate(self, chatData: StreamChatContent):
        def sse(payload: dict,event: str = "message") -> str:
            return f"event: {event}\n\ndata:{json.dumps(payload, ensure_ascii=False)}\n\n"

        if not chatData.content or not chatData.content.strip():
            raise BusinessError("content 不能为空", code=400)
        # 没带会话 id 就先建会话；带了的直接用
        conv = None
        if chatData.conversationId is None:
            conv_title = await llm_service(openai=self.openai).generate_conv_title(chatData.content)
            conv = self.chatRepository.createConversation(
                userId=self.userId, title=conv_title or "新的会话"
            )
            chatData.conversationId = conv.id
        else:
            conv = self.conversationRepository.get_conversation_by_id_and_user_id(
                user_id=self.userId, conversation_id=chatData.conversationId
            )
        assert chatData.conversationId is not None

        # 1. 用户消息落库 + 首帧把会话 id 告诉前端（新会话必须靠这个拿到 id）
        self.chatRepository.createMessage(
            role="user",
            conversationId=chatData.conversationId,
            content=chatData.content,
        )
        first_result = {
            "type": streamResType[StreamResTypeEnum.MESSAGE_DOWN_DB],
            "description": StreamResTypeEnum.MESSAGE_DOWN_DB,
            "conversationInfo": ConversationResponse.model_validate(conv).model_dump(mode="json")
        }
        yield sse(
            first_result, event="conv_title"
        )
        messages: list[ChatCompletionMessageParam] = [
            {"role": "system", "content": "你是一个有帮助的中文 AI 助手。"},
        ]
        message_his = self.chatRepository.messages_of_conversation(
            conversationId=chatData.conversationId,
            userId=self.userId
        )
        for item in message_his:
            if item.role == "user":
                messages.append(ChatCompletionUserMessageParam(role="user", content=item.content))
            elif item.role == "assistant":
                messages.append(ChatCompletionAssistantMessageParam(role="assistant", content=item.content))

        # 2. 调模型拿流，逐块吐增量（注入的是 AsyncOpenAI，必须 await 创建流再 async for）
        stream = await self.openai.chat.completions.create(
            model=config.OPENAI_MODEL,
            messages=messages,
            stream=True,
            temperature=0.4,
        )
        answer_parts: list[str] = []
        async for chunk in stream:
            if not chunk.choices:
                continue
            text = chunk.choices[0].delta.content or ""
            if text:
                answer_parts.append(text)
                yield sse(
                    {
                        "type": streamResType[StreamResTypeEnum.MESSAGE_DELTA],
                        "description": StreamResTypeEnum.MESSAGE_DELTA,
                        "delta": text,
                    },
                    event= "sdfsdfsdfsdfsdfsdfsdf"
                )

        # 3. AI 回复整段落库，末帧返回落库后的消息（序列化成 dict）
        answer = "".join(answer_parts)
        message = self.chatRepository.createMessage(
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
            },
            event="rtyurtyurtyu"
        )

    async def streamChat(self, chatData: StreamChatContent):
        # 参数校验放在建流之前，才能正常返回 400 而不是流中途断掉
        if not chatData.content or not chatData.content.strip():
            raise BusinessError("content 不能为空", code=400)

        # _generate 是异步生成器：直接交对象给 StreamingResponse，不能 await
        return StreamingResponse(
            self._generate(chatData),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )
