from app.tools.base import BaseTool


class ToolExecutor:
    def __init__(self, registry) -> None:
        self.registry = registry
        pass
    async def execute(self, name, args: dict):
        tool:BaseTool = self.registry.get(name)

        if tool is None:
            raise ValueError(f"[tool not found]: {name}")

        return await tool.executor(args)