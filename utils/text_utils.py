"""顯示文字與風險標籤工具。"""

RISK_ZH = {"low": "低", "medium": "中", "high": "高", None: "未知"}
RISK_COLOR = {"low": "#2ee6a6", "medium": "#ffb84d", "high": "#ff5f72", None: "#8ea0b8"}


def risk_zh(value: str | None) -> str:
    return RISK_ZH.get(value, str(value))


def clamp(value: float, low: float = 0, high: float = 100) -> int:
    return int(max(low, min(high, value)))
