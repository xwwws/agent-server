"""FastAPI 应用入口。

提供基础的 GET 与 POST 示例接口，后续会在这里逐步接入
路由、数据库、Agent 核心逻辑等模块。
"""

from typing import Any

from fastapi import FastAPI, Request, APIRouter

# 创建应用实例，title 会显示在自动生成的 Swagger 文档（/docs）中
app = FastAPI(title="AI Agent Server", version="0.1.0")

@app.get("/")
async def root() -> dict[str, str]:
    """根路径：确认服务已经跑起来。"""
    return {"message": "AI Agent Server is running"}


@app.get("/hello")
async def hello() -> dict[str, str]:
    """示例接口：返回一句 hello agent。"""
    return {"message": "hello agent"}


@app.post("/echo")
@app.post("/echo/{path:path}")
async def echo(request: Request) -> dict[str, Any]:
    """回显接口：把请求中的 path、query params、headers 和 body 原样返回。"""
    try:
        body: Any = await request.json()
    except Exception:
        # 没有 body 或 body 不是合法 JSON 时，按空对象处理
        body = {}
    return {
        # path 转换器可捕获含斜杠的多级路径；不带路径时为 ""
        "path": request.path_params.get("path", ""),
        "query_params": dict(request.query_params),
        "headers": dict(request.headers),
        "body": body,
    }

