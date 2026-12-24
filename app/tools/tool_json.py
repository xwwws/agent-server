from openai.types.chat import ChatCompletionCustomToolParam

tools = ChatCompletionCustomToolParam = [
    {
        "type": "function",
        "function": {
            "name": "get_curent_time",
            "description": "获取当前时间",
            "parameters": {
                "type": "object",
                "properties": {},
                # "required": ["text"]
            }
        }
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
                        "description": "1:冷藏  2:冷冻  3:冷藏冷冻都有"
                    }
                },
                "required": ["type"]
            }
        }
    }
]
