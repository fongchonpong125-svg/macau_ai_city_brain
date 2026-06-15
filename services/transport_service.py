"""交通方式比較服務 — 駕車、步行、巴士、的士、輕軌、共享交通的多維度對比。
所有計算由 Python 完成，不依賴前端邏輯。
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from utils.text_utils import clamp


@dataclass
class TransportOption:
    mode: str
    mode_zh: str
    icon: str
    time_min: int | None
    cost_mop: float
    walking_distance_km: float
    comfort_score: float
    eco_score: float
    parking_difficulty: float | None
    overall_score: float
    note: str = ""


def calculate_transport_comparison(
    origin: str,
    destination: str,
    route: dict,
    city_status: dict,
    user_prefs: dict | None = None,
) -> list[dict[str, Any]]:
    """根據路線數據與城市狀態，計算所有交通方式的對比分數。

    Returns:
        list[dict]: 每個交通方式的完整對比數據，已按 overall_score 降序排列。
    """
    user_prefs = user_prefs or {}
    distance = route.get("distance_km", 0)
    driving_time = route.get("driving_time_min")
    walking_time = route.get("walking_time_min")
    transit_time = route.get("transit_time_min")
    parking_pressure = city_status.get("parking", {}).get("parking_pressure", "medium")

    options: list[TransportOption] = []

    # --- 駕車 ---
    if driving_time:
        parking_score = 100 if parking_pressure == "low" else 60 if parking_pressure == "medium" else 25
        drive_overall = clamp(
            _time_score(driving_time, distance) * 0.3
            + _comfort_base("driving") * 0.25
            + parking_score * 0.25
            + (100 - _eco_penalty("driving", distance)) * 0.2
        )
        options.append(TransportOption(
            mode="driving", mode_zh="駕車", icon="🚗",
            time_min=driving_time, cost_mop=_estimate_cost("driving", distance),
            walking_distance_km=0, comfort_score=_comfort_base("driving"),
            eco_score=100 - _eco_penalty("driving", distance),
            parking_difficulty=100 - parking_score, overall_score=drive_overall,
            note="泊車壓力" + {"low": "低", "medium": "中", "high": "高"}[parking_pressure],
        ))

    # --- 步行 ---
    if walking_time:
        walk_overall = clamp(
            _time_score(walking_time, distance, max_min=90) * 0.25
            + _comfort_base("walking") * 0.3
            + _weather_impact(city_status) * 0.3
            + 100 * 0.15  # eco bonus
        )
        options.append(TransportOption(
            mode="walking", mode_zh="步行", icon="🚶",
            time_min=walking_time, cost_mop=0,
            walking_distance_km=distance, comfort_score=_comfort_base("walking"),
            eco_score=100, parking_difficulty=None,
            overall_score=walk_overall if distance < 3 else walk_overall * 0.5,
            note="免費、環保" if distance < 3 else "距離較遠，不建議全程步行",
        ))

    # --- 巴士 ---
    bus_time = transit_time or _estimate_bus_time(distance)
    bus_cost = 6.0  # 澳門巴士標準票價
    bus_overall = clamp(
        _time_score(bus_time, distance, max_min=60) * 0.3
        + _comfort_base("bus") * 0.2
        + (100 - _cost_score(bus_cost)) * 0.15
        + (100 - _eco_penalty("bus", distance)) * 0.2
        + _transit_convenience(city_status) * 0.15
    )
    options.append(TransportOption(
        mode="bus", mode_zh="巴士", icon="🚌",
        time_min=bus_time, cost_mop=bus_cost,
        walking_distance_km=0.3, comfort_score=_comfort_base("bus"),
        eco_score=100 - _eco_penalty("bus", distance),
        parking_difficulty=None, overall_score=bus_overall,
        note="澳門巴士路線密集，經濟實惠",
    ))

    # --- 的士 ---
    taxi_time = driving_time or _estimate_drive_time(distance)
    taxi_cost = _estimate_cost("taxi", distance)
    taxi_overall = clamp(
        _time_score(taxi_time, distance) * 0.3
        + _comfort_base("taxi") * 0.35
        + (100 - _cost_score(taxi_cost)) * 0.15
        + (100 - _eco_penalty("driving", distance)) * 0.2
    )
    options.append(TransportOption(
        mode="taxi", mode_zh="的士", icon="🚕",
        time_min=taxi_time, cost_mop=taxi_cost,
        walking_distance_km=0, comfort_score=_comfort_base("taxi"),
        eco_score=100 - _eco_penalty("driving", distance),
        parking_difficulty=None, overall_score=taxi_overall if taxi_cost < 150 else taxi_overall * 0.7,
        note="即時上車，無需泊車",
    ))

    # --- 輕軌 ---
    lrt_time = _estimate_lrt_time(distance)
    lrt_cost = _estimate_cost("lrt", distance)
    lrt_overall = clamp(
        _time_score(lrt_time, distance, max_min=60) * 0.3
        + _comfort_base("lrt") * 0.25
        + (100 - _cost_score(lrt_cost)) * 0.15
        + (100 - _eco_penalty("lrt", distance)) * 0.3
    )
    options.append(TransportOption(
        mode="lrt", mode_zh="輕軌", icon="🚈",
        time_min=lrt_time, cost_mop=lrt_cost,
        walking_distance_km=0.4, comfort_score=_comfort_base("lrt"),
        eco_score=100 - _eco_penalty("lrt", distance),
        parking_difficulty=None, overall_score=lrt_overall,
        note="澳門輕軌，適合氹仔至澳門半島路線",
    ))

    # --- 共享交通（概念性） ---
    share_overall = clamp(
        _time_score(driving_time or _estimate_drive_time(distance), distance) * 0.25
        + _comfort_base("driving") * 0.2
        + 70 * 0.25
        + (100 - _eco_penalty("driving", distance)) * 0.15
        + _transit_convenience(city_status) * 0.15
    )
    options.append(TransportOption(
        mode="share", mode_zh="共享交通", icon="🛴",
        time_min=driving_time, cost_mop=15,
        walking_distance_km=0.1, comfort_score=72,
        eco_score=70, parking_difficulty=30,
        overall_score=share_overall,
        note="共享單車／電單車，短途推薦",
    ))

    # 按綜合推薦指數排序
    options.sort(key=lambda x: x.overall_score, reverse=True)
    return [_option_to_dict(o) for o in options]


def _option_to_dict(o: TransportOption) -> dict:
    return {
        "mode": o.mode, "mode_zh": o.mode_zh, "icon": o.icon,
        "time_min": o.time_min, "cost_mop": o.cost_mop,
        "walking_distance_km": o.walking_distance_km,
        "comfort_score": o.comfort_score, "eco_score": o.eco_score,
        "parking_difficulty": o.parking_difficulty,
        "overall_score": o.overall_score, "note": o.note,
    }


# --- 內部輔助函數 ---

def _time_score(time_min: float, distance_km: float, max_min: float = 60) -> float:
    if time_min <= 0:
        return 50
    ratio = min(time_min / max_min, 1.0)
    return clamp((1 - ratio) * 100)


def _comfort_base(mode: str) -> float:
    return {"driving": 85, "walking": 55, "bus": 60, "taxi": 90, "lrt": 78, "share": 72}.get(mode, 65)


def _eco_penalty(mode: str, distance_km: float) -> float:
    base = {"driving": 70, "bus": 20, "taxi": 65, "lrt": 10, "walking": 0, "share": 40}.get(mode, 50)
    return min(base * (distance_km / 10 + 0.5), 95)


def _cost_score(cost: float) -> float:
    return clamp(cost / 100 * 100)


def _weather_impact(city_status: dict) -> float:
    weather = city_status.get("weather", {})
    score = 80
    if weather.get("temperature", 25) > 30:
        score -= 15
    if weather.get("humidity", 60) > 80:
        score -= 10
    if "雨" in weather.get("condition", ""):
        score -= 20
    return clamp(score)


def _transit_convenience(city_status: dict) -> float:
    parking = city_status.get("parking", {})
    if parking.get("parking_pressure") == "high":
        return 85
    return 65


def _estimate_drive_time(distance_km: float) -> int:
    return max(5, int(distance_km / 0.4 + 2))


def _estimate_bus_time(distance_km: float) -> int:
    return max(10, int(distance_km / 0.25 + 8))


def _estimate_lrt_time(distance_km: float) -> int:
    return max(8, int(distance_km / 0.45 + 5))


def _estimate_cost(mode: str, distance_km: float) -> float:
    costs = {
        "driving": max(5, distance_km * 2.5 + 8),
        "taxi": max(19, distance_km * 8 + 19),
        "bus": 6.0,
        "lrt": max(6, min(distance_km * 2 + 4, 12)),
        "share": max(5, distance_km * 5),
    }
    return round(costs.get(mode, 10), 1)
