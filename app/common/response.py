"""统一响应格式：{code, msg, data}。"""

from typing import Any, Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    """用于 OpenAPI 文档展示与响应校验的统一外壳。"""

    code: int = 200
    msg: str = "ok"
    data: T | None = None


def success(data: Any = None, msg: str = "ok", code: int = 200) -> dict:
    """构造成功响应。路由里直接 ``return success(...)`` 即可。"""
    return {"code": code, "msg": msg, "data": data}


def fail(msg: str = "请求失败", code: int = 400, data: Any = None) -> dict:
    """构造失败响应（一般不需要手写，抛 BusinessError 让全局处理器生成）。"""
    return {"code": code, "msg": msg, "data": data}
