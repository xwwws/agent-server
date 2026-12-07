# AI Agent Server

基于 FastAPI 的 Python 后端服务，作为 AI Agent 学习项目的后端骨架。

## 环境要求

- Python 3.10 及以上（当前开发使用 3.13.12）

## 本地运行

### 1. 进入项目目录

```bash
cd /Users/wz/Desktop/agent-dev/agent-server
```

### 2. 创建并激活虚拟环境（推荐）

macOS / Linux：

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows（PowerShell）：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

激活成功后，终端提示符前面会出现 `(.venv)` 标记。

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 启动服务

```bash
uvicorn app.main:app --reload
```

- `app.main:app` 指的是 `app/main.py` 里的 `app` 实例。
- `--reload` 表示代码改动后自动重启，**仅开发时使用**。

### 5. 验证服务

浏览器打开：

- 示例接口：<http://127.0.0.1:8000/hello>
- 自动生成的接口文档（Swagger）：<http://127.0.0.1:8000/docs>

`GET /hello` 正常返回：

```json
{ "message": "hello agent" }
```

测试 POST 回显接口（携带 path、query params、自定义 header 和 JSON body）：

```bash
curl -X POST "http://127.0.0.1:8000/echo/user/123?name=alice&age=18" \
  -H "X-Token: abc123" \
  -H "Content-Type: application/json" \
  -d '{"city": "shenzhen", "level": 3}'
```

返回示例（实际 `headers` 里还会包含更多默认请求头；不带 path 时 `path` 为 `""`，不带 body 时 `body` 为 `{}`）：

```json
{
  "path": "user/123",
  "query_params": {
    "name": "alice",
    "age": "18"
  },
  "headers": {
    "host": "127.0.0.1:8000",
    "user-agent": "curl/8.0",
    "accept": "*/*",
    "content-type": "application/json",
    "x-token": "abc123"
  },
  "body": {
    "city": "shenzhen",
    "level": 3
  }
}
```

`{path:path}` 可以捕获含 `/` 的多级路径，例如 `/echo/a/b/c` 的 `path` 为 `"a/b/c"`。

## 接口列表

| 方法 | 路径 | 说明 | 返回示例 |
| --- | --- | --- | --- |
| GET | `/` | 健康检查 | `{"message": "AI Agent Server is running"}` |
| GET | `/hello` | 示例接口 | `{"message": "hello agent"}` |
| POST | `/echo` | 回显 query params、headers、body，`path` 为 `""` | `{"path": "", "query_params": {...}, "headers": {...}, "body": {...}}` |
| POST | `/echo/{path}` | 同上，并回显 path（支持多级路径） | `{"path": "user/123", ...}` |

## 项目结构

```text
agent-server/
├── app/
│   ├── __init__.py      # 包标记
│   └── main.py          # FastAPI 入口与接口定义
└── requirements.txt     # Python 依赖列表
```

## 常见问题

**端口 8000 被占用？** 换一个端口：

```bash
uvicorn app.main:app --reload --port 8001
```

**提示 `ModuleNotFoundError: No module named 'fastapi'`？** 说明依赖没装到当前环境，先确认虚拟环境已激活，再执行一次 `pip install -r requirements.txt`。

**如何退出服务？** 在终端按 `Ctrl + C`。
