from typing import Callable


from app.tools.base import BaseTool


class ToolRegistry:
    def __init__(self) -> None:
        self.tools = {}

    def register(self, tool: BaseTool) -> None:
        self.tools[tool.name] = tool

    def get(self, name: str) -> Callable | None:
        tool_call = self.tools.get(name, None)
        if tool_call is None:
            return None
        return tool_call.executor

    def get_all(self):
        return list(self.tools.values())

    def get_openai_tools(self):
        return [
            tool.to_openai_tool()
            for tool in self.tools.values()
        ]
        