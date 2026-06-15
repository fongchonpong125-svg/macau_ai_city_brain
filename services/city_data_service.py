"""城市數據統一整合服務 — 把所有 API 結果合併為 city_status。
Python 作為核心運行內核，所有數據清洗與整合在此完成。
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from config import AMAP_WEB_SERVICE_KEY, DEEPSEEK_API_KEY, GOOGLE_MAPS_API_KEY, MAP_PROVIDER
from services import amap_service, google_maps_service
from services.amap_service import demo_route as amap_demo_route
from services.life_service import get_life
from services.parking_service import get_parking
from services.tourism_service import get_tourism
from services.weather_service import get_weather
from utils.fallback_data import fallback_bundle


def load_city_bundle() -> dict[str, Any]:
    """從各 API 服務收集原始數據，失敗時自動 fallback。"""
    fallback = fallback_bundle()
    weather = get_weather(fallback["weather"])
    parking = get_parking(fallback["parking_items"])
    tourism = get_tourism(fallback["tourism"])
    life = get_life(fallback["life_items"], fallback["life_counts"])
    return {
        "weather": weather,
        "parking_items": parking["items"],
        "tourism": tourism,
        "life_items": life["items"],
        "life_counts": {
            k: life[k]
            for k in ("restaurants_count", "hotels_count", "bars_count")
        },
        "bus_routes": fallback["bus_routes"],
        "source_statuses": _collect_source_statuses(weather, parking, tourism, life),
    }


def _collect_source_statuses(
    weather: dict, parking: dict, tourism: dict, life: dict
) -> dict[str, str]:
    statuses = {
        "實時天氣簡報": weather["source_status"],
        "停車場資料": parking["source_status"],
        "旅遊熱點 POI": tourism["source_status"],
        "餐廳／酒店／酒吧": life["source_status"],
        "高德 Web Service": "success" if AMAP_WEB_SERVICE_KEY else "fallback",
        "DeepSeek AI": "success" if DEEPSEEK_API_KEY else "fallback",
        "地圖供應商": MAP_PROVIDER,
    }
    if MAP_PROVIDER == "google":
        statuses["Google Maps"] = "success" if GOOGLE_MAPS_API_KEY else "fallback"
    return statuses


def create_route_from_inputs(origin: str, destination: str) -> dict:
    """兼容舊頁面的快速路線函數。

    高德模式只在兩端 POI 都有高相關候選時自動導航；否則返回未確認狀態，
    避免以模糊坐標生成看似準確的錯誤路線。
    """
    if MAP_PROVIDER == "amap":
        origin_result = amap_service.search_pois(origin, 3)
        destination_result = amap_service.search_pois(destination, 3)
        if origin_result["candidates"] and destination_result["candidates"]:
            origin_poi = origin_result["candidates"][0]
            destination_poi = destination_result["candidates"][0]
            if origin_poi["relevance"] >= 80 and destination_poi["relevance"] >= 80:
                route = amap_service.create_route_from_pois(origin_poi, destination_poi)
                if route:
                    return route
        return {
            **amap_demo_route(),
            "source_status": "needs_confirmation",
            "location_confirmed": False,
            "error": "地點需要在實時城市地圖頁選擇高德 POI 候選後確認",
        }

    services = (
        (amap_service, google_maps_service)
        if MAP_PROVIDER == "amap"
        else (google_maps_service, amap_service)
    )
    for service in services:
        origin_geo = service.geocode(origin)
        destination_geo = service.geocode(destination)
        if not origin_geo.get("location") or not destination_geo.get("location"):
            continue
        driving = service.plan_route(origin_geo["location"], destination_geo["location"], "driving")
        walking = service.plan_route(origin_geo["location"], destination_geo["location"], "walking")
        result = service.parse_route(driving, walking, origin_geo["location"], destination_geo["location"])
        if result:
            return result
    return amap_demo_route()


def search_route_candidates(origin: str, destination: str) -> dict:
    """分析使用者文字後，以高德 POI 搜索返回兩端候選。"""
    return {
        "origin": amap_service.search_pois(origin),
        "destination": amap_service.search_pois(destination),
    }


def create_route_from_confirmed_pois(origin_poi: dict, destination_poi: dict) -> dict:
    """使用者確認 POI 後才建立高德導航路線。"""
    return amap_service.create_route_from_pois(origin_poi, destination_poi) or {
        **amap_demo_route(),
        "source_status": "failed",
        "location_confirmed": False,
        "error": "高德路線規劃暫時失敗",
    }


def get_demo_route() -> dict:
    return amap_demo_route()
