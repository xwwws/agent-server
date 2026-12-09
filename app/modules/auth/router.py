from fastapi import APIRouter

from app.modules.auth.schema import LoginRequest, LoginResponse
from app.modules.auth.service import login as login_service


router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/login", summary="登录", response_model=LoginResponse)
def login(request: LoginRequest):
    return login_service(request)
