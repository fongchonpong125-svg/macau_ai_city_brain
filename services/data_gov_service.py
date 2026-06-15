"""澳門特區政府數據開放平台通用存取層。"""
from __future__ import annotations

from typing import Any

import requests

from config import REQUEST_TIMEOUT
from utils.parsers import parse_payload


def fetch_data_gov_api(url: str, data_type: str = "json") -> dict[str, Any]:
    """統一返回 data/source_status/error，任何網絡錯誤都不向上拋出。"""
    if not url:
        return {"data": None, "source_status": "fallback", "error": "尚未配置官方 API URL"}
    try:
        response = requests.get(url, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return {"data": parse_payload(response.text, data_type), "source_status": "success", "error": None}
    except Exception as exc:
        return {"data": None, "source_status": "fallback", "error": str(exc)}
