"""餐廳、酒店與酒吧真實 POI 服務。"""
from __future__ import annotations

from services.amap_service import search_pois


def _as_items(result: dict, poi_type: str) -> list[dict]:
    return [
        {
            "name": poi["name"],
            "type": poi_type,
            "lng": poi["location"][0],
            "lat": poi["location"][1],
            "note": poi.get("address", "高德 POI"),
            "poi_id": poi.get("id"),
        }
        for poi in result["candidates"]
    ]


def get_life(items: list[dict], counts: dict) -> dict:
    restaurants = search_pois("餐廳", 20)
    hotels = search_pois("酒店", 20)
    bars = search_pois("酒吧", 20)
    results = (restaurants, hotels, bars)
    if not all(result["source_status"] == "success" for result in results):
        return {
            "items": items,
            **counts,
            "source_status": "fallback",
            "error": "高德生活 POI 暫時無法取得",
        }
    live_items = (
        _as_items(restaurants, "餐廳")
        + _as_items(hotels, "酒店")
        + _as_items(bars, "酒吧")
    )
    return {
        "items": live_items,
        "restaurants_count": restaurants["total"],
        "hotels_count": hotels["total"],
        "bars_count": bars["total"],
        "source_status": "success",
        "source_name": "高德生活 POI API",
        "error": None,
    }
