from pydantic import BaseModel, Field

class LoginRequest(BaseModel):
    # 登录请求参数
    username: str = Field(description="用户名")
    password: str = Field(description="密码")
        
class LoginResponse(BaseModel):
    # 登录响应参数
    token: str = Field(description="登录凭证")
    status_code: int = Field(description="状态码", default=200, ge=200, le=299)
