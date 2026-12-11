from pydantic import BaseModel, EmailStr, ConfigDict
import uuid
from datetime import datetime

class UserResponse(BaseModel):
    id: uuid.UUID
    email: EmailStr
    status: int
    created_at: datetime
    model_config=ConfigDict(
        from_attributes=True
    )
