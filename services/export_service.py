"""數據匯出服務 — 將 city_status 匯出為 JSON 或 CSV。
所有格式轉換由 Python 完成。
"""
from __future__ import annotations

import csv
import json
from datetime import datetime
from io import StringIO
from typing import Any


def export_city_status_json(city_status: dict) -> str:
    """將 city_status 導出為格式化的 JSON 字串。"""
    export = {
        "export_time": datetime.now().isoformat(),
        "mode": city_status.get("meta", {}).get("mode", "unknown"),
        "city_status": _make_serializable(city_status),
    }
    return json.dumps(export, ensure_ascii=False, indent=2, default=str)


def export_analysis_csv(city_status: dict) -> str:
    """將關鍵指標匯出為 CSV 字串。"""
    output = StringIO()
    writer = csv.writer(output)

    scores = city_status.get("scores", {})
    weather = city_status.get("weather", {})
    parking = city_status.get("parking", {})
    tourism = city_status.get("tourism", {})
    transport = city_status.get("transport", {})
    life = city_status.get("life", {})

    writer.writerow(["指標", "數值", "備註"])
    writer.writerow(["城市總分", scores.get("city_score", "N/A"), "綜合運行指數"])
    writer.writerow(["出行舒適度", scores.get("travel_comfort", "N/A"), "步行與交通綜合"])
    writer.writerow(["泊車分數", scores.get("parking_score", "N/A"), f'空位 {parking.get("available_spaces_total", 0)} 個'])
    writer.writerow(["旅遊人流壓力", scores.get("tourism_pressure", "N/A"), f'旅客 {tourism.get("visitor_count", 0):,} 人次'])
    writer.writerow(["天氣分數", scores.get("weather_score", "N/A"), weather.get("condition", "")])
    writer.writerow(["生活便利度", scores.get("life_convenience", "N/A"), f'餐廳 {life.get("restaurants_count", 0)} 間'])
    writer.writerow(["溫度", weather.get("temperature", "N/A"), "°C"])
    writer.writerow(["濕度", weather.get("humidity", "N/A"), "%"])
    writer.writerow(["風速", weather.get("wind_speed", "N/A"), "km/h"])
    writer.writerow(["路線距離", transport.get("route_distance_km", "N/A"), "km"])
    writer.writerow(["駕車時間", transport.get("driving_time_min", "N/A"), "分鐘"])
    writer.writerow(["步行時間", transport.get("walking_time_min", "N/A"), "分鐘"])
    writer.writerow(["數據模式", city_status.get("meta", {}).get("mode", "N/A"), ""])
    writer.writerow(["更新時間", city_status.get("meta", {}).get("last_updated", "N/A"), ""])

    return output.getvalue()


def _make_serializable(obj: Any) -> Any:
    """遞迴轉換為可 JSON 序列化的物件。"""
    if isinstance(obj, dict):
        return {k: _make_serializable(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_make_serializable(v) for v in obj]
    if hasattr(obj, "isoformat"):
        return obj.isoformat()
    return obj
