"""旅遊熱點服務：以高德真實景點 POI 建立當前熱點清單。"""
from __future__ import annotations

from services.amap_service import search_pois


def get_tourism(fallback: dict) -> dict:
    result = search_pois("旅遊景點", 20)
    if result["source_status"] != "success":
        return {**fallback, "source_status": "fallback", "error": result["error"]}
    return {
        # 高德不提供入境人次，使用 0 避免把 Demo 數字冒充官方即時數據。
        "visitor_count": 0,
        "visitor_count_available": False,
        "hot_areas": [poi["name"] for poi in result["candidates"][:6]],
        "tourism_poi_count": result["total"],
        "source_status": "success",
        "source_name": "高德旅遊景點 POI API",
        "error": None,
    }
