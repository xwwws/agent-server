import inspect
import json
from typing import Any

from fastapi.responses import StreamingResponse
from openai import AsyncOpenAI
from openai.types.chat import (
    ChatCompletionAssistantMessageParam,
    ChatCompletionMessageParam,
    ChatCompletionToolMessageParam,
    ChatCompletionUserMessageParam,
)
from sqlalchemy.orm import Session

from app.api.chat.chat_repository import ChatRepository
from app.api.chat.chat_schema import StreamChatContent, StreamResTypeEnum
from app.api.conversation.conversation_repository import ConversationRepository
from app.api.conversation.conversation_schema import ConversationResponse
from app.api.llm.llm_service import llm_service
from app.api.message.message_schema import MessageResponse
from app.common.exceptions import BusinessError
from app.core.config import config
from app.tools.tool_json import tools
from app.tools.tools import TOOL_REGISTRY


class ChatService:
    def __init__(self, db: Session, userId: str, openai: AsyncOpenAI) -> None:
        self.chatRepository = ChatRepository(db)
        self.conversationRepository = ConversationRepository(db)
        self.userId = userId
        self.openai = openai

    async def _generate(self, chatData: StreamChatContent):
        def sse(payload: dict) -> str:
            return f"data:{json.dumps(payload, ensure_ascii=False)}\n\n"

        if not chatData.content or not chatData.content.strip():
            raise BusinessError("content 不能为空", code=400)

        # 没带会话 id 就先建会话；带了的直接用
        conv = None
        if chatData.conversationId is None:
            conv_title = await llm_service(
                openai=self.openai
            ).generate_conv_title(chatData.content)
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
        yield sse(
            {
                "type": StreamResTypeEnum.MESSAGE_DOWN_DB,
                "conversationInfo": ConversationResponse.model_validate(
                    conv
                ).model_dump(mode="json"),
            }
        )

        messages: list[ChatCompletionMessageParam] = [
            {"role": "system", "content": "你是一个有帮助的中文 AI 助手。"},
        ]
        message_his = self.chatRepository.messages_of_conversation(
            conversationId=chatData.conversationId, userId=self.userId
        )
        for item in message_his:
            if item.role == "user":
                messages.append(
                    ChatCompletionUserMessageParam(role="user", content=item.content)
                )
            elif item.role == "assistant":
                messages.append(
                    ChatCompletionAssistantMessageParam(
                        role="assistant", content=item.content
                    )
                )

        answer_parts: list[str] = []

        # 2. 多轮循环：模型要调工具 → 执行工具 → 把结果塞回 messages 再问模型；
        #    直到模型不再发 tool_calls（或达到 AGENT_MAX_LOOP 上限）
        for _ in range(config.AGENT_MAX_LOOP):
            stream = await self.openai.chat.completions.create(
                model=config.OPENAI_MODEL,
                messages=messages,
                stream=True,
                temperature=0.4,
                tools=tools,
            )

            round_text_parts: list[str] = []
            # 流式 tool_calls 按 index 分片下发：首片带 id / name，后续片只带 arguments 片段，
            # 必须按 index 聚合拼完整，不能直接 append 分片对象
            tool_calls: dict[int, dict[str, str]] = {}

            async for chunk in stream:
                if not chunk.choices:
                    continue
                delta = chunk.choices[0].delta

                # 思考过程（不同厂商字段名不同，两种都兼容）
                reasoning = getattr(delta, "reasoning_content", None) or getattr(
                    delta, "reasoning", None
                )
                if reasoning:
                    yield sse(
                        {"type": StreamResTypeEnum.REASONING, "data": reasoning}
                    )

                # 回答文本增量
                text = delta.content or ""
                if text:
                    round_text_parts.append(text)
                    answer_parts.append(text)
                    yield sse(
                        {"type": StreamResTypeEnum.MESSAGE_DELTA, "data": text}
                    )

                # 收集函数调用分片
                for tool_call in getattr(delta, "tool_calls", None) or []:
                    index = (
                        tool_call.index
                        if tool_call.index is not None
                        else len(tool_calls)
                    )
                    entry = tool_calls.setdefault(
                        index, {"id": "", "name": "", "arguments": ""}
                    )
                    if tool_call.id:
                        entry["id"] = tool_call.id
                    function = tool_call.function
                    if function is not None:
                        if function.name:
                            entry["name"] = function.name
                        if function.arguments:
                            entry["arguments"] += function.arguments

            # 本轮没有工具调用 → 这就是最终回答，退出循环
            if not tool_calls:
                break

            ordered_calls = [tool_calls[i] for i in sorted(tool_calls)]
            round_text = "".join(round_text_parts)

            # 把「带 tool_calls 的 assistant 消息」放进上下文，
            # 否则后面的 tool 消息找不到对应的 tool_call_id，接口会报错
            messages.append(
                ChatCompletionAssistantMessageParam(
                    role="assistant",
                    content=round_text or None,
                    tool_calls=[
                        {
                            "id": call["id"],
                            "type": "function",
                            "function": {
                                "name": call["name"],
                                "arguments": call["arguments"] or "{}",
                            },
                        }
                        for call in ordered_calls
                    ],
                )
            )

            # 逐个执行工具，结果以 role="tool" 回填上下文
            for call in ordered_calls:
                yield sse(
                    {
                        "type": StreamResTypeEnum.TOOL_CALL,
                        "data": {
                            "id": call["id"],
                            "name": call["name"],
                            "arguments": call["arguments"],
                        },
                    }
                )
                result = await self.use_tools(call["name"], call["arguments"])
                yield sse(
                    {
                        "type": StreamResTypeEnum.TOOL_RESULT,
                        "data": {
                            "id": call["id"],
                            "name": call["name"],
                            "result": result,
                        },
                    }
                )
                messages.append(
                    ChatCompletionToolMessageParam(
                        role="tool",
                        tool_call_id=call["id"],
                        content=result,
                    )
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
                "type": StreamResTypeEnum.MODEL_DOWN_DB,
                "data": MessageResponse.model_validate(message).model_dump(
                    mode="json"
                ),
            }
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

    async def use_tools(self, tool_name: str, arguments: str | None) -> str:
        """按名字执行工具：模型给的 arguments 是 JSON 字符串，工具可同步也可 async。
        出错不抛异常，而是把错误文本作为工具结果回给模型，让它自己修正或解释。"""
        function = TOOL_REGISTRY.get(tool_name)
        if function is None:
            return f"工具不存在：{tool_name}"

        try:
            kwargs: Any = (
                json.loads(arguments) if arguments and arguments.strip() else {}
            )
            if not isinstance(kwargs, dict):
                raise ValueError("工具参数必须是 JSON 对象")
        except (json.JSONDecodeError, ValueError) as exc:
            return f"工具参数解析失败：{exc}"

        try:
            result = function(**kwargs)
            if inspect.isawaitable(result):
                result = await result
        except Exception as exc:  # noqa: BLE001 工具内部异常要交还给模型
            return f"工具执行失败：{exc}"

        if isinstance(result, str):
            return result
        return json.dumps(result, ensure_ascii=False, default=str)
