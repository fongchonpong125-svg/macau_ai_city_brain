"""高德 Web Service API：地理編碼、逆地理編碼與路徑規劃。"""
from __future__ import annotations

import requests

from config import AMAP_ENDPOINTS, AMAP_WEB_SERVICE_KEY, REQUEST_TIMEOUT

# 高德對部分澳門地名只返回澳門中心點。這些常用地點先由 Python 本地詞典
# 精確定位，再交給高德 Web Service 計算真實路線。
MACAU_KNOWN_LOCATIONS = {
    "培華中學": [113.5656, 22.1606],
    "官也街": [113.5566, 22.1536],
    "威尼斯人": [113.5617, 22.1484],
    "大三巴": [113.5411, 22.1978],
    "關閘": [113.5505, 22.2124],
    "新馬路": [113.5408, 22.1933],
    "至尊花城": [113.5602, 22.1571],
    "澳門旅遊塔": [113.5371, 22.1803],
    "澳門科學館": [113.5510, 22.1864],
    "澳門大學": [113.5519, 22.1320],
}


def _normalize_place_text(text: str) -> str:
    """統一澳門常見繁簡字與行政區前綴，用於候選相關度排序。"""
    value = text.lower().replace("澳門", "").replace("澳门", "").replace(" ", "")
    conversions = {"華": "华", "關": "关", "閘": "闸", "學": "学", "園": "园", "號": "号", "區": "区"}
    for traditional, simplified in conversions.items():
        value = value.replace(traditional, simplified)
    return value


def _get(endpoint: str, params: dict) -> dict:
    if not AMAP_WEB_SERVICE_KEY:
        return {"data": None, "source_status": "fallback", "error": "未配置 AMAP_WEB_SERVICE_KEY"}
    try:
        response = requests.get(AMAP_ENDPOINTS[endpoint], params={**params, "key": AMAP_WEB_SERVICE_KEY}, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()
        if data.get("status") != "1":
            raise ValueError(data.get("info", "高德 API 返回失敗"))
        return {"data": data, "source_status": "success", "error": None}
    except Exception as exc:
        return {"data": None, "source_status": "fallback", "error": str(exc)}


def geocode(address: str) -> dict:
    """澳門地址可能不接受 city 過濾，因此按可靠度依次嘗試三種查詢。"""
    normalized = address.replace("澳门", "澳門").strip()
    for name, location in MACAU_KNOWN_LOCATIONS.items():
        if name in normalized:
            return {
                "location": location,
                "source_status": "success",
                "source_detail": "python_known_location",
                "error": None,
            }

    last_error = None
    for params in (
        {"address": address, "city": "澳門"},
        {"address": f"澳門 {address}"},
        {"address": address},
    ):
        result = _get("geocode", params)
        if result["data"] and result["data"].get("geocodes"):
            lng, lat = map(float, result["data"]["geocodes"][0]["location"].split(","))
            return {"location": [lng, lat], "source_status": "success", "error": None}
        last_error = result["error"]
    return {"location": None, "source_status": "fallback", "error": last_error}


def search_pois(query: str, limit: int = 8) -> dict:
    """使用高德 POI 關鍵字搜索解析學校、商場、街道、酒店等地點。

    路線導航不應依賴模糊地理編碼。此函數返回高德 POI ID、官方名稱、
    地址及 GCJ-02 坐標，供使用者確認後導航。
    """
    normalized = query.replace("澳門", "").replace("澳门", "").strip()
    normalized_compare = _normalize_place_text(query)
    result = _get(
        "place_text",
        {
            "keywords": normalized,
            "city": "澳门",
            "citylimit": "false",
            "offset": str(max(1, min(limit, 20))),
            "page": "1",
            "extensions": "all",
        },
    )
    pois = []
    if result["data"]:
        for raw in result["data"].get("pois", []):
            location = raw.get("location")
            if not location or "," not in location:
                continue
            lng, lat = map(float, location.split(","))
            name = raw.get("name", "")
            address = raw.get("address")
            if isinstance(address, list):
                address = "、".join(address)
            # 精確名稱優先；公交站和名稱較長的衍生 POI 稍後排列。
            name_compare = _normalize_place_text(name)
            exact = normalized_compare == name_compare
            bus_penalty = 1 if "公交站" in name or "巴士站" in name else 0
            relevance = 100 if exact else 88 if normalized_compare in name_compare else 60
            relevance -= bus_penalty * 12
            pois.append(
                {
                    "id": raw.get("id", ""),
                    "name": name,
                    "address": address or "地址未提供",
                    "type": raw.get("type", ""),
                    "location": [lng, lat],
                    "relevance": relevance,
                    "source": "高德 POI 搜索",
                }
            )
    pois.sort(key=lambda poi: (-poi["relevance"], len(poi["name"])))
    return {
        "query": query,
        "candidates": pois[:limit],
        "total": int(result["data"].get("count", len(pois))) if result["data"] else 0,
        "source_status": "success" if pois else "fallback",
        "error": None if pois else result["error"] or "高德找不到相關地點",
    }


def create_route_from_pois(origin_poi: dict, destination_poi: dict) -> dict | None:
    """只使用已確認的高德 POI 坐標規劃路線。"""
    origin = origin_poi["location"]
    destination = destination_poi["location"]
    driving = plan_route(origin, destination, "driving", origin_poi.get("id"), destination_poi.get("id"))
    walking = plan_route(origin, destination, "walking", origin_poi.get("id"), destination_poi.get("id"))
    route = parse_route(driving, walking, origin, destination)
    if route:
        route.update(
            {
                "origin_poi": origin_poi,
                "destination_poi": destination_poi,
                "origin_name": origin_poi["name"],
                "destination_name": destination_poi["name"],
                "location_confirmed": True,
            }
        )
    return route


def reverse_geocode(location: list[float]) -> dict:
    return _get("regeo", {"location": f"{location[0]},{location[1]}", "extensions": "all"})


def coordinate_convert(location: list[float], coordsys: str = "gps") -> dict:
    return _get("convert", {"locations": f"{location[0]},{location[1]}", "coordsys": coordsys})


def plan_route(
    origin: list[float],
    destination: list[float],
    mode: str,
    origin_id: str | None = None,
    destination_id: str | None = None,
) -> dict:
    endpoint = {"driving": "driving", "walking": "walking", "transit": "transit"}.get(mode, "driving")
    params = {"origin": f"{origin[0]},{origin[1]}", "destination": f"{destination[0]},{destination[1]}"}
    if origin_id:
        params["originid"] = origin_id
    if destination_id:
        params["destinationid"] = destination_id
    if endpoint == "transit":
        params.update({"city": "澳門", "cityd": "澳門"})
    return _get(endpoint, params)


def parse_route(driving: dict, walking: dict, origin: list[float], destination: list[float]) -> dict | None:
    """整理高德駕車與步行回應為統一 route 結構。"""
    try:
        drive_path = driving["data"]["route"]["paths"][0]
        walk_path = walking["data"]["route"]["paths"][0]
        polyline = ";".join(step["polyline"] for step in drive_path["steps"]).split(";")
        return {
            "origin": origin,
            "destination": destination,
            "path": [list(map(float, point.split(","))) for point in polyline if point],
            "distance_km": round(int(drive_path["distance"]) / 1000, 1),
            "driving_time_min": round(int(drive_path["duration"]) / 60),
            "walking_time_min": round(int(walk_path["duration"]) / 60),
            "transit_time_min": None,
            "source_status": "success",
            "provider": "amap",
        }
    except (KeyError, IndexError, TypeError, ValueError):
        return None


def demo_route() -> dict:
    return {
        "origin": None,
        "destination": None,
        "path": [],
        "distance_km": None,
        "driving_time_min": None,
        "walking_time_min": None,
        "transit_time_min": None,
        "source_status": "fallback",
        "location_confirmed": False,
    }
