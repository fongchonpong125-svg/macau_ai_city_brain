"""城市風險偵測與分類服務 — 從 city_status 中自動識別異常與風險事件。
提供結構化風險列表、時間軸與建議行動。
"""
from __future__ import annotations

from datetime import datetime
from typing import Any


def calculate_risk_events(city_status: dict) -> list[dict[str, Any]]:
    """掃描 city_status 並返回所有活躍風險事件，按嚴重度排序。"""
    events: list[dict] = []

    weather = city_status.get("weather", {})
    parking = city_status.get("parking", {})
    tourism = city_status.get("tourism", {})
    scores = city_status.get("scores", {})
    transport = city_status.get("transport", {})

    # --- 天氣風險 ---
    temp = weather.get("temperature", 25)
    humidity = weather.get("humidity", 60)
    wind = weather.get("wind_speed", 10)
    condition = weather.get("condition", "")

    if temp > 35:
        events.append(_event("weather", "danger", "🌡️ 極端高溫警告",
            f"目前 {temp}°C，已達危險級別。建議避免戶外活動，多補充水分。",
            ["避免中午時段出行", "穿著淺色透氣衣物", "隨身攜帶飲用水"]))
    elif temp > 30:
        events.append(_event("weather", "warning", "☀️ 高溫注意",
            f"溫度 {temp}°C，體感可能較熱。外出注意防曬及補水。",
            ["建議攜帶水壺", "避免長時間曝曬"]))

    if humidity > 90:
        events.append(_event("weather", "warning", "💧 極高濕度",
            f"相對濕度 {humidity}%，體感悶熱不適。",
            ["戶外活動注意休息", "冷氣環境進出注意溫差"]))

    if wind > 35:
        events.append(_event("weather", "danger", "💨 強風警告",
            f"風速達 {wind} km/h，可能影響步行及戶外安全。",
            ["注意高空墜物", "避免海邊及空曠區域"]))

    if "雨" in condition and ("大" in condition or "暴" in condition):
        events.append(_event("weather", "danger", "🌧️ 暴雨風險",
            f"天氣狀況：{condition}。路面可能濕滑或有水浸。",
            ["帶備雨具", "預留額外出行時間", "留意低窪地區水浸"]))
    elif "雨" in condition:
        events.append(_event("weather", "info", "🌦️ 降雨提醒",
            f"天氣狀況：{condition}。建議帶備雨具。",
            ["帶備摺疊傘", "路面可能較濕滑"]))

    # --- 泊車風險 ---
    parking_pressure = parking.get("parking_pressure", "medium")
    high_pressure_carparks = [
        p for p in parking.get("items", [])
        if p.get("pressure") == "high"
    ]

    if parking_pressure == "high":
        events.append(_event("parking", "danger", "🚗 泊車壓力極高",
            f"目前 {len(high_pressure_carparks)} 個停車場已達高壓狀態，全市僅餘 {parking.get('available_spaces_total', 0)} 個空位。",
            ["強烈建議使用公共交通", "如需自駕請先查詢車位", "考慮較遠停車場"]))
    elif parking_pressure == "medium":
        events.append(_event("parking", "info", "🅿️ 泊車壓力中等",
            f"部分停車場已較滿（{len(high_pressure_carparks)} 個高壓），建議出發前確認。",
            ["查看泊車雷達頁面", "熱門區選擇公共停車場"]))

    # --- 人流風險 ---
    visitor_heat = tourism.get("visitor_heat", "low")
    visitor_count_available = tourism.get("visitor_count_available", True)
    hot_areas = tourism.get("hot_areas", [])
    if visitor_heat == "high":
        detail = (
            f"入境旅客達 {tourism.get('visitor_count', 0):,} 人次，熱門區域包括 {'、'.join(hot_areas)}。"
            if visitor_count_available
            else f"根據真實旅遊 POI 與生活密度分析，熱門區域包括 {'、'.join(hot_areas)}。"
        )
        events.append(_event("tourism", "warning", "👥 旅遊人流高峰",
            detail,
            ["避開大三巴及新馬路一帶", "選擇非旅遊區用膳", "過關預留額外時間"]))
    elif visitor_heat == "medium":
        detail = (
            f"入境旅客 {tourism.get('visitor_count', 0):,} 人次。"
            if visitor_count_available
            else "目前沒有官方即時入境人次，熱度依真實旅遊 POI 與生活密度推估。"
        )
        events.append(_event("tourism", "info", "👤 旅遊人流適中",
            detail,
            ["熱門景點人流尚可接受", "仍建議避開飯點高峰"]))

    # --- 綜合城市分數 ---
    city_score = scores.get("city_score", 70)
    if city_score < 40:
        events.append(_event("system", "danger", "⚠️ 城市綜合指數偏低",
            f"城市總分僅 {city_score}/100，多項指標顯示壓力。",
            ["查看各項指標詳情", "重新規劃出行"]))
    elif city_score < 55:
        events.append(_event("system", "warning", "⚡ 城市綜合指數需注意",
            f"城市總分 {city_score}/100，部分指標欠佳。",
            ["關注泊車及人流指標", "靈活調整出行計劃"]))

    # --- 交通建議 ---
    if transport.get("suggest_public_transport"):
        events.append(_event("transport", "info", "🚌 公共交通建議",
            "基於泊車壓力與人流狀況，今日建議優先使用公共交通。",
            ["查看巴士路線", "考慮輕軌出行"]))

    # --- API 數據異常 ---
    source_status = city_status.get("meta", {}).get("source_status", {})
    failed_sources = [
        k for k, v in source_status.items()
        if v not in ("success", "LIVE") and k not in ("DeepSeek AI", "地圖供應商")
    ]
    if failed_sources:
        events.append(_event("data", "warning", "📡 部分數據源離線",
            f"以下 API 暫未連接：{'、'.join(failed_sources)}。數據可能為 Demo 示例。",
            ["數據僅供參考", "網絡恢復後自動切換至 Live"]))

    # 按嚴重度排序
    severity_order = {"danger": 0, "warning": 1, "info": 2}
    events.sort(key=lambda e: severity_order.get(e["level"], 3))

    return events


def get_risk_summary(events: list[dict]) -> dict:
    """生成風險摘要統計。"""
    danger = sum(1 for e in events if e["level"] == "danger")
    warning = sum(1 for e in events if e["level"] == "warning")
    info = sum(1 for e in events if e["level"] == "info")

    if danger > 0:
        overall = "danger"
        overall_zh = "高風險"
    elif warning > 2:
        overall = "warning"
        overall_zh = "需注意"
    elif warning > 0 or info > 2:
        overall = "info"
        overall_zh = "輕微影響"
    else:
        overall = "normal"
        overall_zh = "正常"

    return {
        "total": len(events),
        "danger_count": danger,
        "warning_count": warning,
        "info_count": info,
        "overall_level": overall,
        "overall_level_zh": overall_zh,
        "updated": datetime.now().strftime("%H:%M"),
    }


def _event(category: str, level: str, title: str, description: str, actions: list[str]) -> dict:
    return {
        "category": category,
        "level": level,
        "title": title,
        "description": description,
        "actions": actions,
        "time": datetime.now().strftime("%H:%M"),
    }
