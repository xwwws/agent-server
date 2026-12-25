from datetime import datetime


def get_current_time():
    return datetime.now().strftime("%Y-%m-%d  %H:%M:%S")


_FRIDGE = {
    "1": ["牛奶", "鸡蛋", "西兰花"],      # 冷藏
    "2": ["速冻水饺", "冰淇淋", "虾仁"],  # 冷冻
}


def get_fridge_contents(type: str = "3"):
    """type: 1 冷藏 / 2 冷冻 / 3 冷藏冷冻都有（模型按 schema 传字符串）"""
    key = str(type).strip()
    if key in _FRIDGE:
        return _FRIDGE[key]
    if key == "3":
        return {"冷藏": _FRIDGE["1"], "冷冻": _FRIDGE["2"]}
    return f"未知的冰箱类型：{type}，可选 1 冷藏、2 冷冻、3 全部"


# 工具名 → 实际执行函数；模型返回的 function.name 必须在这里能找到
TOOL_REGISTRY = {
    "get_current_time": get_current_time,
    "get_fridge_contents": get_fridge_contents,
}
