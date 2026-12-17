"""全局异常与统一错误响应。

所有异常最终都变成 ``{code, msg, data}``：

- ``BusinessError``          业务主动抛出，HTTP 状态与 code 一致（如 400 / 401 / 404 / 429）
- ``StarletteHTTPException`` 框架或依赖抛的 HTTPException（401、403、404、405…）
- ``RequestValidationError`` 请求参数校验失败，返回 422
- ``Exception``              兜底，返回 500，msg 带异常类型与信息（便于本地排查）
"""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger("app.error")


class BusinessError(Exception):
    """业务异常：服务层主动 raise，由全局处理器统一转成 {code, msg, data}。"""

    def __init__(self, msg: str, code: int = 400, data=None):
        super().__init__(msg)
        self.msg = msg
        self.code = code
        self.data = data

    @property
    def http_status(self) -> int:
        # code 在 HTTP 状态码范围（4xx/5xx）时直接复用，否则按 400 返回
        return self.code if 400 <= self.code < 600 else 400


def _error_response(status_code: int, msg: str, data=None) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"code": status_code, "msg": msg, "data": data},
    )


def _format_validation_errors(exc: RequestValidationError) -> tuple[str, list[dict]]:
    details = []
    for err in exc.errors():
        # loc 形如 ("body", "email") / ("query", "email")，去掉最前面的来源位置
        loc = [str(p) for p in err.get("loc", []) if p not in ("body", "query", "path", "header", "cookie")]
        field = ".".join(loc) or "参数"
        details.append({"field": field, "msg": err.get("msg", "参数错误")})
    msg = "；".join(f"{d['field']}: {d['msg']}" for d in details) or "请求参数校验失败"
    return msg, details


def register_exception_handlers(app: FastAPI) -> None:
    """在 main.py 中调用，注册全部全局异常处理器。"""

    @app.exception_handler(BusinessError)
    async def business_error_handler(request: Request, exc: BusinessError):
        return _error_response(exc.http_status, exc.msg, exc.data)

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        # HTTPException.detail 可能是字符串，也可能是 dict/list
        msg = exc.detail if isinstance(exc.detail, str) else str(exc.detail)
        return JSONResponse(
            status_code=exc.status_code,
            content={"code": exc.status_code, "msg": msg, "data": None},
            headers=getattr(exc, "headers", None),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        msg, details = _format_validation_errors(exc)
        return _error_response(422, msg, details)

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        logger.exception("未处理的异常 %s %s", request.method, request.url.path)
        # 把具体异常信息放进 msg，前端才能看到真正的报错原因
        detail = str(exc) or repr(exc)
        msg = f"{type(exc).__name__}: {detail}"
        # ResponseValidationError 等带 errors() 的，把字段级错误也一并返回
        errors = getattr(exc, "errors", None)
        data = None
        if callable(errors):
            try:
                data = [
                    {
                        "field": ".".join(str(p) for p in e.get("loc", []) if p != "body"),
                        "msg": e.get("msg", ""),
                    }
                    for e in errors()
                ]
            except Exception:
                data = None
        return _error_response(500, msg, data)
