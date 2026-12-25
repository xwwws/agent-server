from enum import Enum

from pydantic import BaseModel, ConfigDict


class StreamChatContent(BaseModel):
    content: str
    conversationId: str | None = None

    model_config=ConfigDict(from_attributes= True)


class StreamResTypeEnum(str, Enum):
    """用户消息落库"""
    MESSAGE_DOWN_DB = "message_down_DB"
    """增量消息"""
    MESSAGE_DELTA = "message_delta"
    """模型回复消息落库"""
    MODEL_DOWN_DB = "model_down_db"
    """会话标题落库"""
    CONVERSATION_TITLE_DOWN_DB = "conversation_title_down_db"
    """思考过程"""
    REASONING = "reasoning"
    """模型请求调用工具"""
    TOOL_CALL = "tool_call"
    """工具执行结果"""
    TOOL_RESULT = "tool_result"