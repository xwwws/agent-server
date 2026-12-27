
from datetime import datetime

from app.tools.base import BaseTool



class GetCurrentTimeTool(BaseTool):
    def __init__(self) -> None:
            super().__init__()
    name = "get_current_time"
    description = "获取当前时间"
    parameters = {}
    def  executor(self, **kwargs):
        return datetime.now().strftime("%Y-%m-%d  %H:%M:%S")
