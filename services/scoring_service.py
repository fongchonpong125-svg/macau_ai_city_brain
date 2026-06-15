"""城市狀態統一整合與可解釋評分算法。
Python 為核心計算引擎，所有評分規則在此定義。
"""
from __future__ import annotations

from datetime import datetime

from services import risk_service, student_service
from utils.text_utils import clamp


def _level(score: float, reverse: bool = False) -> str:
    value = 100 - score if reverse else score
    return "low" if value >= 70 else "medium" if value >= 40 else "high"


def enrich_parking(items: list[dict]) -> list[dict]:
    enriched = []
    for item in items:
        ratio = item["available"] / max(item["total"], 1)
        pressure = "high" if ratio < 0.15 else "medium" if ratio < 0.4 else "low"
        enriched.append({
            **item,
            "available_ratio": ratio,
            "pressure": pressure,
            "recommendation_score": clamp(ratio * 100),
        })
    return enriched


def build_city_status(
    bundle: dict, route: dict | None = None, user_query: dict | None = None
) -> dict:
    route = route or {}
    user_query = user_query or {}
    weather = bundle["weather"]
    parking_items = enrich_parking(bundle["parking_items"])
    tourism = bundle["tourism"]
    life_counts = bundle["life_counts"]

    # ── 天氣分 ──
    weather_score = 100
    weather_score -= max(0, weather["temperature"] - 27) * 5
    weather_score -= max(0, weather["humidity"] - 70) * 0.8
    weather_score -= max(0, weather["wind_speed"] - 25)
    if "雨" in weather["condition"]:
        weather_score -= 12
    weather_score = clamp(weather_score)

    # ── 泊車分 ──
    total_spaces = sum(x["total"] for x in parking_items)
    available = sum(x["available"] for x in parking_items)
    parking_score = clamp(available / max(total_spaces, 1) * 140)
    parking_pressure = _level(parking_score)

    # ── 旅遊人流分 ──
    visitors = tourism.get("visitor_count") or 0
    tourism_pressure = clamp(
        visitors / 120000 * 75
        + life_counts["hotels_count"] / 200 * 15
        + len(tourism["hot_areas"]) * 2
    )
    visitor_heat = "high" if tourism_pressure >= 70 else "medium" if tourism_pressure >= 40 else "low"

    # ── 生活便利分 ──
    life_score = clamp(
        45
        + life_counts["restaurants_count"] / 30
        + life_counts["hotels_count"] / 10
        + life_counts["bars_count"] / 15
    )

    # ── 交通分 ──
    distance = route.get("distance_km")
    transport_score = 78 if route.get("transit_time_min") else 62
    if distance and distance < 2:
        transport_score += 10
    travel_comfort = clamp(
        weather_score * 0.55 + transport_score * 0.35 + (100 - tourism_pressure) * 0.1
    )

    # ── 城市總分 ──
    city_score = clamp(
        weather_score * 0.25
        + parking_score * 0.2
        + (100 - tourism_pressure) * 0.2
        + transport_score * 0.2
        + life_score * 0.15
    )

    # ── 來源狀態 ──
    source_status = bundle.get("source_statuses", {})
    mode = (
        "live"
        if source_status
        and all(v == "success" for k, v in source_status.items() if k not in ("DeepSeek AI", "地圖供應商"))
        else "demo"
    )

    city_status = {
        "meta": {
            "mode": mode,
            "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "data_sources": list(source_status),
            "source_status": source_status,
        },
        "weather": {
            **weather,
            "weather_risk": _level(weather_score),
            "walking_comfort_score": travel_comfort,
        },
        "parking": {
            "total_carparks": len(parking_items),
            "available_spaces_total": available,
            "high_pressure_count": sum(x["pressure"] == "high" for x in parking_items),
            "medium_pressure_count": sum(x["pressure"] == "medium" for x in parking_items),
            "low_pressure_count": sum(x["pressure"] == "low" for x in parking_items),
            "recommended_carparks": sorted(
                parking_items, key=lambda x: x["recommendation_score"], reverse=True
            )[:5],
            "items": parking_items,
            "parking_pressure": parking_pressure,
        },
        "transport": {
            "route_distance_km": distance,
            "driving_time_min": route.get("driving_time_min"),
            "walking_time_min": route.get("walking_time_min"),
            "transit_time_min": route.get("transit_time_min"),
            "suggest_public_transport": parking_pressure == "high" or visitor_heat == "high",
            "route_path": route.get("path", []),
            "origin_location": route.get("origin"),
            "destination_location": route.get("destination"),
            "origin_poi": route.get("origin_poi"),
            "destination_poi": route.get("destination_poi"),
            "location_confirmed": route.get("location_confirmed", False),
            "route_provider": route.get("provider"),
        },
        "tourism": {**tourism, "visitor_heat": visitor_heat},
        "life": {**life_counts, "nearby_pois": bundle["life_items"]},
        "scores": {
            "city_score": city_score,
            "travel_comfort": travel_comfort,
            "parking_score": parking_score,
            "tourism_pressure": tourism_pressure,
            "weather_score": weather_score,
            "life_convenience": life_score,
            "transport_score": transport_score,
        },
        "user_query": user_query or {
            "origin": "",
            "destination": "",
            "purpose": "",
            "travel_mode_preference": "",
        },
    }

    # ── 學生模塊 ──
    city_status["student"] = student_service.calculate_student_advice(city_status, route)

    # ── 風險模塊 ──
    city_status["risks"] = risk_service.calculate_risk_events(city_status)

    # ── 推薦模塊 ──
    from services.recommendation_service import calculate_recommendations
    city_status["recommendations"] = calculate_recommendations(city_status)

    return city_status
