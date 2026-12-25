from typing import Any

# 传给 OpenAI 兼容接口的 tools 列表（函数名、描述、参数 JSON Schema）
tools: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "获取当前时间",
            "parameters": {
                "type": "object",
                "properties": {},
                # "required": ["text"]
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_fridge_contents",
            "description": "获取冰箱内容",
            "parameters": {
                "type": "object",
                "properties": {
                    "type": {
                        "type": "string",
                        "description": "1:冷藏  2:冷冻  3:冷藏冷冻都有",
                    }
                },
                "required": ["type"],
            },
        },
    },
]
