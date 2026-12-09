from datetime import datetime
from app.modules.auth.schema import LoginRequest, LoginResponse
def login(request: LoginRequest):
    return LoginResponse(token="123456", status_code=200)
