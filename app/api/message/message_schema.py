from datetime import datetime

from pydantic import BaseModel, ConfigDict


class MessageResponse(BaseModel):
    id: str
    conversation_id: str
    content: str
    metadata_json: dict
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
