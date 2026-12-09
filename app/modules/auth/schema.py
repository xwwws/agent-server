from pydantic import BaseModel

class LoginRequest(BaseModel):
    # 登录请求参数
    username: str
    password: str
        
class LoginResponse(BaseModel):
    # 登录响应参数
    token: str
    status_code: int = 200
