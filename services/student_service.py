"""學生出行專屬服務 — 為澳門學生提供上學／放學路線建議與提醒。
Python 根據天氣、交通、泊車狀況為學生量身定制出行方案。
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from utils.text_utils import clamp, risk_zh

# 培華中學相關常數
SCHOOL_NAME = "培華中學"
SCHOOL_LOCATION = [113.5656, 22.1606]
SCHOOL_DISTRICT = "氹仔"

# 上學相關時間段
MORNING_RUSH_START = 7
MORNING_RUSH_END = 8
AFTERNOON_DISMISSAL = 16
EVENING_DISMISSAL = 17


def calculate_student_advice(city_status: dict, route: dict | None = None) -> dict[str, Any]:
    """根據當前城市狀態為學生生成出行建議。"""
    weather = city_status.get("weather", {})
    parking = city_status.get("parking", {})
    transport = city_status.get("transport", {})
    scores = city_status.get("scores", {})

    # 天氣提醒
    weather_alerts = _student_weather_alerts(weather)

    # 出行時間建議
    leave_early = False
    extra_minutes = 0
    reasons = []

    if "雨" in weather.get("condition", ""):
        leave_early = True
        extra_minutes += 10
        reasons.append("雨天路況較差")

    if weather.get("temperature", 25) > 32:
        leave_early = True
        extra_minutes += 5
        reasons.append("高溫天氣，步行需預留更多時間")

    if parking.get("parking_pressure") == "high":
        reasons.append("泊車壓力高，建議使用公共交通")

    if city_status.get("tourism", {}).get("visitor_heat") == "high":
        reasons.append("旅遊人流較多，關閘／新馬路一帶較擠塞")

    # 交通建議
    transport_suggestions = _student_transport_suggestions(city_status)

    # 考試日提醒（模擬：6 月為考試月）
    now = datetime.now()
    is_exam_season = now.month in (1, 6)

    # 放學後建議
    after_school = _after_school_suggestions(city_status)

    return {
        "school_name": SCHOOL_NAME,
        "school_location": SCHOOL_LOCATION,
        "school_district": SCHOOL_DISTRICT,
        "weather_alerts": weather_alerts,
        "leave_early": leave_early,
        "extra_minutes": extra_minutes,
        "leave_early_reasons": reasons,
        "transport_suggestions": transport_suggestions,
        "recommended_departure": _suggest_departure_time(leave_early, extra_minutes),
        "is_exam_season": is_exam_season,
        "exam_tips": _exam_tips() if is_exam_season else [],
        "after_school_suggestions": after_school,
        "school_zone_pressure": _school_zone_pressure(city_status),
        "parent_parking_advice": _parent_parking_advice(parking),
        "student_brief": _generate_student_brief(city_status),
    }


def _student_weather_alerts(weather: dict) -> list[dict]:
    alerts = []
    temp = weather.get("temperature", 25)
    humidity = weather.get("humidity", 60)
    condition = weather.get("condition", "")
    wind = weather.get("wind_speed", 10)

    if temp > 32:
        alerts.append({"level": "warning", "icon": "🌡️", "msg": f"高溫 {temp}°C，建議帶水壺及穿淺色校服"})
    elif temp > 28:
        alerts.append({"level": "info", "icon": "☀️", "msg": f"溫度 {temp}°C，可穿夏季校服"})
    elif temp < 12:
        alerts.append({"level": "warning", "icon": "🥶", "msg": f"低溫 {temp}°C，可穿冬季校服及外套"})

    if "雨" in condition:
        alerts.append({"level": "warning", "icon": "🌧️", "msg": "有雨，請帶備雨傘並穿防水鞋"})

    if humidity > 85:
        alerts.append({"level": "info", "icon": "💧", "msg": f"濕度 {humidity}%，體感較悶熱"})

    if wind > 30:
        alerts.append({"level": "warning", "icon": "💨", "msg": f"強風 {wind} km/h，步行注意安全"})

    return alerts


def _student_transport_suggestions(city_status: dict) -> list[dict]:
    suggestions = []
    parking = city_status.get("parking", {})

    if parking.get("parking_pressure") == "high":
        suggestions.append({
            "priority": 1, "mode": "bus", "icon": "🚌",
            "text": "今日泊車壓力高，強烈建議搭巴士返學",
            "detail": f'目前僅餘 {parking.get("available_spaces_total", 0)} 個公眾車位',
        })
    else:
        suggestions.append({
            "priority": 1, "mode": "car", "icon": "🚗",
            "text": "泊車壓力尚可，家長可駕車接送",
            "detail": "建議提前 10 分鐘出發避開學校區擠塞",
        })

    suggestions.append({
        "priority": 2, "mode": "walk", "icon": "🚶",
        "text": "住在氹仔的同學可步行或踩單車",
        "detail": "注意過馬路安全，使用行人天橋",
    })

    return suggestions


def _after_school_suggestions(city_status: dict) -> list[str]:
    weather = city_status.get("weather", {})
    tourism = city_status.get("tourism", {})
    suggestions = []

    has_rain = "雨" in weather.get("condition", "")
    heat = tourism.get("visitor_heat", "low")

    if has_rain:
        suggestions.append("放學後建議直接回家，避免戶外活動")
    else:
        if heat != "high":
            suggestions.append("氹仔中央公園適合放學後運動")
        suggestions.append("官也街附近有許多小食選擇")
        suggestions.append("可到澳門圖書館氹仔分館溫習")

    suggestions.append("放學後如需過關，建議避開 17:30-18:30 高峰")
    return suggestions


def _school_zone_pressure(city_status: dict) -> dict:
    scores = city_status.get("scores", {})
    parking = city_status.get("parking", {})

    pressure_score = clamp(
        (100 - scores.get("travel_comfort", 70)) * 0.5
        + (100 - scores.get("parking_score", 50)) * 0.3
        + (scores.get("tourism_pressure", 30)) * 0.2
    )

    level = "low" if pressure_score < 33 else "medium" if pressure_score < 66 else "high"
    return {
        "pressure_score": pressure_score,
        "level": level,
        "level_zh": risk_zh(level),
        "nearby_parking_count": sum(
            1 for p in parking.get("items", [])
            if p.get("district") == "氹仔"
        ),
    }


def _parent_parking_advice(parking: dict) -> str:
    pressure = parking.get("parking_pressure", "medium")
    if pressure == "high":
        return "學校附近泊車位緊張，建議使用雙閃燈短暫停靠讓學生下車，或停在氹仔中央公園停車場步行前往。"
    elif pressure == "medium":
        return "學校周邊泊車尚可，但仍建議預留 5-10 分鐘找車位時間。"
    return "泊車狀況良好，可從容接送。"


def _suggest_departure_time(leave_early: bool, extra_minutes: int) -> str:
    base = "07:30"
    if leave_early:
        total = extra_minutes
        if total >= 15:
            return "07:15 或更早"
        return "07:20"
    return base


def _exam_tips() -> list[str]:
    return [
        "📝 考試期間請提前 15 分鐘到校",
        "💧 帶備清水，保持頭腦清醒",
        "📱 檢查計算機及文具是否帶齊",
        "😴 前一晚請提早休息，保證充足睡眠",
        "🍳 一定要食早餐",
    ]


def _generate_student_brief(city_status: dict) -> str:
    weather = city_status.get("weather", {})
    scores = city_status.get("scores", {})

    parts = [
        f"溫度 {weather.get('temperature', '--')}°C，{weather.get('condition', '--')}",
    ]

    travel = scores.get("travel_comfort", 70)
    if travel >= 70:
        parts.append("出行舒適度良好")
    elif travel >= 40:
        parts.append("出行舒適度一般")
    else:
        parts.append("出行較不便，建議提早出門")

    return "｜".join(parts)
