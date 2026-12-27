
from typing import Annotated

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer, OAuth2PasswordBearer
import jwt
from openai import AsyncOpenAI,OpenAI
from sqlalchemy.orm import Session
from starlette import status

from app.core.database import get_db
from app.core.security import decode_access_token
from app.db.entities import User
from app.tools.registry import ToolRegistry


# oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")
security = HTTPBearer()
#  
DB_Dep = Annotated[Session, Depends(get_db)]

def get_current_user(credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)], db: DB_Dep) -> User:
    try:
        user_id = decode_access_token(credentials.credentials)
    except (jwt.InvalidTokenError, ValueError, KeyError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无效或过期的访问令牌",
                            headers={"WWW-Authenticate": "Bearer"})
    user = db.get(User, str(user_id))
    if not user:
        raise HTTPException(status_code=401, detail="用户不存在或已停用")
    return user

CurrentUser = Annotated[User, Depends(get_current_user)]


def get_async_openai_client(request: Request) -> AsyncOpenAI:
    return request.app.state.openai

OpenAI_Dep = Annotated[AsyncOpenAI,Depends(get_async_openai_client)]


def get_tool_registry(request: Request) -> ToolRegistry:
    return request.app.state.tool_registry

ToolRegistry_Dep = Annotated[ToolRegistry, Depends(get_tool_registry)]