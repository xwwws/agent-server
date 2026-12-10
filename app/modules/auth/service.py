import random
from .schema import LoginRequest
"""
判断用户是否为新用户
"""
async def _isNewUser():
    return random.choice([True, False])



"""
注册服务
"""
async def _register():
    return {"message": "注册"}

"""
登录服务
"""
async def handleLogin(userForm: LoginRequest):
    if await _isNewUser():
        return await _register()
    print(userForm)
    return {"message": "登录"}
    