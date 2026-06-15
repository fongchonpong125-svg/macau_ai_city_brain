"""推薦引擎服務 — 根據城市狀態生成餐廳、景點、活動等情境化建議。
Python 綜合天氣、人流、泊車等因素進行多維度推薦。
"""
from __future__ import annotations

from typing import Any

from utils.fallback_data import LIFE_POIS


def calculate_recommendations(city_status: dict) -> dict[str, list[dict]]:
    """生成分類推薦：餐廳、景點、活動，均附帶 AI 推薦理由。"""
    weather = city_status.get("weather", {})
    tourism = city_status.get("tourism", {})
    parking = city_status.get("parking", {})

    has_rain = "雨" in weather.get("condition", "")
    is_hot = weather.get("temperature", 25) > 30
    is_crowded = tourism.get("visitor_heat") == "high"
    is_parking_hard = parking.get("parking_pressure") == "high"

    restaurants = _recommend_restaurants(has_rain, is_hot, is_crowded, is_parking_hard)
    attractions = _recommend_attractions(has_rain, is_hot, is_crowded)
    activities = _recommend_activities(has_rain, is_crowded, city_status)

    return {
        "restaurants": restaurants,
        "attractions": attractions,
        "activities": activities,
        "general_tip": _general_tip(has_rain, is_hot, is_crowded, is_parking_hard),
    }


def _recommend_restaurants(rain: bool, hot: bool, crowded: bool, parking_hard: bool) -> list[dict]:
    recs = []

    if rain:
        recs.append({
            "name": "氹仔市區室內食肆", "area": "氹仔",
            "reason": "雨天空內用餐，氹仔多間餐廳有遮蓋通道",
            "tip": "建議威尼斯人或銀河內餐廳，不受天氣影響",
            "icon": "🍜",
        })
    elif hot:
        recs.append({
            "name": "冷氣充足的大型商場餐飲區", "area": "路氹",
            "reason": "高溫天氣適合在冷氣環境用餐",
            "tip": "威尼斯人美食廣場或新濠天地",
            "icon": "🍧",
        })

    if not crowded:
        recs.append({
            "name": "官也街美食區", "area": "氹仔",
            "reason": "旅遊人流適中，可享受地道澳門美食",
            "tip": "推薦嘗試豬扒包、水蟹粥、木糠布甸",
            "icon": "🥘",
        })
    else:
        recs.append({
            "name": "筷子基／祐漢社區食肆", "area": "澳門半島",
            "reason": "旅遊區人多，社區食肆性價比高且不用排隊",
            "tip": "本地人飯堂，口味地道價格合理",
            "icon": "🍲",
        })

    recs.append({
        "name": "三盞燈東南亞美食區", "area": "澳門半島",
        "reason": "澳門多元文化美食集中地",
        "tip": "推薦嘗試緬甸撈麵、椰汁雞麵",
        "icon": "🍜",
    })

    return recs


def _recommend_attractions(rain: bool, hot: bool, crowded: bool) -> list[dict]:
    recs = []

    if rain:
        recs.append({
            "name": "澳門科學館", "area": "澳門半島",
            "reason": "室內景點，適合雨天參觀",
            "tip": "適合親子活動，互動展品豐富",
            "icon": "🔬",
        })
        recs.append({
            "name": "澳門博物館", "area": "大炮台",
            "reason": "了解澳門歷史文化，全室內",
            "tip": "可順道參觀大炮台花園（雨停時）",
            "icon": "🏛️",
        })
    elif hot:
        recs.append({
            "name": "威尼斯人購物中心", "area": "路氹",
            "reason": "室內冷氣充足，有人造運河",
            "tip": "適合全家大小，餐飲購物一站式",
            "icon": "🛍️",
        })
    else:
        recs.append({
            "name": "龍環葡韻", "area": "氹仔",
            "reason": "天氣舒適，適合戶外漫步",
            "tip": "葡式建築與濕地景觀，拍照好去處",
            "icon": "📸",
        })

    if not crowded:
        recs.append({
            "name": "路環市區及黑沙海灘", "area": "路環",
            "reason": "遠離旅遊區，寧靜休閒",
            "tip": "可品嚐安德魯葡撻，再到海灘散步",
            "icon": "🏖️",
        })
    else:
        recs.append({
            "name": "二龍喉公園及松山纜車", "area": "澳門半島",
            "reason": "本地人熱門休閒點，旅客較少",
            "tip": "可搭最短纜車上山，俯瞰澳門",
            "icon": "🚠",
        })

    return recs


def _recommend_activities(rain: bool, crowded: bool, city_status: dict) -> list[dict]:
    recs = []
    now_hour = 12  # 預設中午

    if rain:
        recs.append({
            "name": "TeamLab 超自然空間", "area": "威尼斯人",
            "reason": "沉浸式藝術體驗，完全室內",
            "tip": "需購票，建議提前網上預約",
            "icon": "🎨",
        })
    else:
        recs.append({
            "name": "澳門旅遊塔觀光", "area": "南灣",
            "reason": "好天氣時視野極佳",
            "tip": "可考慮空中漫步或高空跳（需預約）",
            "icon": "🗼",
        })

    if not crowded:
        recs.append({
            "name": "氹仔單車徑", "area": "氹仔",
            "reason": "人流不多時騎車最舒適",
            "tip": "可租用共享單車，沿海路線風景好",
            "icon": "🚲",
        })

    recs.append({
        "name": "福隆新街漫步", "area": "澳門半島",
        "reason": "歷史街區，澳門老街風情",
        "tip": "適合下午至傍晚時段，附近有地道小食",
        "icon": "🚶",
    })

    return recs


def _general_tip(rain: bool, hot: bool, crowded: bool, parking_hard: bool) -> str:
    tips = []
    if rain:
        tips.append("🌧️ 帶備雨具，優先選擇室內活動")
    if hot:
        tips.append("☀️ 注意防曬及補充水分")
    if crowded:
        tips.append("👥 旅遊區人流較多，建議前往社區小店")
    if parking_hard:
        tips.append("🚌 泊車位緊張，使用公共交通更方便")
    if not tips:
        tips.append("✨ 今日城市狀況良好，適合各類出行活動")
    return "｜".join(tips)
