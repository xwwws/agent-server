from enum import StrEnum

from pydantic import BaseModel, ConfigDict


class StreamChatContent(BaseModel):
    content: str
    conversationId: str | None = None

    model_config=ConfigDict(from_attributes= True)


class StreamResTypeEnum(StrEnum):
    """用户消息落库"""
    MESSAGE_DOWN_DB = "用户消息落库"
    """增量消息"""
    MESSAGE_DELTA = "增量消息"
    """模型回复消息落库"""
    MODEL_DOWN_DB = "模型回复消息落库"
    """会话标题落库"""
    CONVERSATION_TITLE_DOWN_DB = "会话标题落库"

streamResType: dict[StreamResTypeEnum, str] = {
    StreamResTypeEnum.MESSAGE_DOWN_DB: "message_down_DB",
    StreamResTypeEnum.MESSAGE_DELTA: "delta",
    StreamResTypeEnum.MODEL_DOWN_DB: "model_down_db",
    StreamResTypeEnum.CONVERSATION_TITLE_DOWN_DB: "conversation_title_down_db"
}