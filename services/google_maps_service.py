"""Google Maps Platform Web Service API。

Python 後端負責地理編碼與路線規劃，避免把核心資料處理放到 JavaScript。
"""
from __future__ import annotations

import requests

from config import GOOGLE_MAPS_API_KEY, GOOGLE_MAPS_ENDPOINTS, REQUEST_TIMEOUT


def _get(endpoint: str, params: dict) -> dict:
    if not GOOGLE_MAPS_API_KEY:
        return {"data": None, "source_status": "fallback", "error": "未配置 GOOGLE_MAPS_API_KEY"}
    try:
        response = requests.get(
            GOOGLE_MAPS_ENDPOINTS[endpoint],
            params={**params, "key": GOOGLE_MAPS_API_KEY, "language": "zh-TW"},
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        data = response.json()
        if data.get("status") not in {"OK", "ZERO_RESULTS"}:
            raise ValueError(data.get("error_message") or data.get("status", "Google Maps API 錯誤"))
        return {"data": data, "source_status": "success", "error": None}
    except Exception as exc:
        return {"data": None, "source_status": "fallback", "error": str(exc)}


def geocode(address: str) -> dict:
    """把澳門地名轉換為 [經度, 緯度]。"""
    result = _get("geocode", {"address": f"{address}, 澳門"})
    records = result["data"].get("results", []) if result["data"] else []
    if records:
        location = records[0]["geometry"]["location"]
        return {
            "location": [float(location["lng"]), float(location["lat"])],
            "formatted_address": records[0].get("formatted_address"),
            "source_status": "success",
            "error": None,
        }
    return {"location": None, "source_status": "fallback", "error": result["error"] or "找不到地點"}


def reverse_geocode(location: list[float]) -> dict:
    return _get("geocode", {"latlng": f"{location[1]},{location[0]}"})


def plan_route(origin: list[float], destination: list[float], mode: str = "driving") -> dict:
    """取得 Google Directions 路線；transit 不可用時由上層 fallback。"""
    google_mode = {"driving": "driving", "walking": "walking", "transit": "transit"}.get(mode, "driving")
    return _get(
        "directions",
        {
            "origin": f"{origin[1]},{origin[0]}",
            "destination": f"{destination[1]},{destination[0]}",
            "mode": google_mode,
            "region": "mo",
        },
    )


def decode_polyline(encoded: str) -> list[list[float]]:
    """解碼 Google encoded polyline，輸出地圖元件使用的 [經度, 緯度]。"""
    points: list[list[float]] = []
    index = lat = lng = 0
    while index < len(encoded):
        for coordinate in ("lat", "lng"):
            shift = result = 0
            while True:
                byte = ord(encoded[index]) - 63
                index += 1
                result |= (byte & 0x1F) << shift
                shift += 5
                if byte < 0x20:
                    break
            delta = ~(result >> 1) if result & 1 else result >> 1
            if coordinate == "lat":
                lat += delta
            else:
                lng += delta
        points.append([lng / 1e5, lat / 1e5])
    return points


def parse_route(driving: dict, walking: dict, origin: list[float], destination: list[float]) -> dict | None:
    try:
        drive_route = driving["data"]["routes"][0]
        drive_leg = drive_route["legs"][0]
        walk_leg = walking["data"]["routes"][0]["legs"][0]
        path = decode_polyline(drive_route["overview_polyline"]["points"])
        return {
            "origin": origin,
            "destination": destination,
            "path": path,
            "distance_km": round(drive_leg["distance"]["value"] / 1000, 1),
            "driving_time_min": round(drive_leg["duration"]["value"] / 60),
            "walking_time_min": round(walk_leg["duration"]["value"] / 60),
            "transit_time_min": None,
            "source_status": "success",
            "provider": "google",
        }
    except (KeyError, IndexError, TypeError):
        return None
