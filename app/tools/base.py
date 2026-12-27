from typing import Optional
from openai.types.chat import ChatCompletionFunctionToolParam
"""
parameters: {
    "key1": {
        type: 'string',
        description: 'balabala...'
    },
    "key2": {
        type: 'string',
        description: 'balabala...'
    },
    required: ['key']
}

"""
class BaseTool:
    name: str
    description: str
    parameters: dict
    strict: Optional[bool] = False

    def to_openai_tool(self) -> ChatCompletionFunctionToolParam:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
                "strict": self.strict,
                # strict: true：模型输出的函数参数必须完全符合 parameters 中定义的 Schema，减少参数缺失、类型错误或多余字段的情况。
                # strict: false 或省略：模型会尽量遵循 Schema，但可能产生偏差。Chat Completions 接口默认是非严格模式。
            },
        }

    async def executor(self, **kwargs):
        raise NotImplementedError
