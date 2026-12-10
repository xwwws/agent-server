from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/auth", tags=["认证"])

class LoginRequest(BaseModel):
    username: str
    password: str
@router.post("/login", summary="登录")
def login(request: LoginRequest):
    print(request)
    return {"message": "登录"}