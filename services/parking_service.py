"""泊車服務：DSAT 官方泊車率 + 高德停車場準確座標。"""
from __future__ import annotations

import re

import requests
from bs4 import BeautifulSoup

from config import DSAT_CARPARK_INFO_URL, REQUEST_TIMEOUT
from services.amap_service import search_pois


def _official_average_occupancy() -> float:
    response = requests.get(
        DSAT_CARPARK_INFO_URL,
        timeout=REQUEST_TIMEOUT,
        headers={"User-Agent": "Macau-AI-City-Brain/1.0"},
    )
    response.raise_for_status()
    response.encoding = "utf-8"
    soup = BeautifulSoup(response.text, "html.parser")
    table = soup.find("table")
    if table is None:
        raise ValueError("DSAT 停車場表格不存在")
    rates = []
    for row in table.find_all("tr")[3:-1]:
        cells = [" ".join(cell.stripped_strings) for cell in row.find_all("td")]
        if len(cells) < 7:
            continue
        # 表格中第一個百分比是輕型車輛平均泊車率。
        percentage = next((x for x in cells if re.fullmatch(r"\d{1,3}%", x)), None)
        if percentage:
            rates.append(int(percentage[:-1]) / 100)
    if not rates:
        raise ValueError("DSAT 泊車率解析失敗")
    return sum(rates) / len(rates)


def get_parking(fallback: list[dict]) -> dict:
    try:
        occupancy = _official_average_occupancy()
        pois = search_pois("停車場", 20)
        if pois["source_status"] != "success":
            raise ValueError(pois["error"])

        items = []
        for poi in pois["candidates"]:
            if poi["name"].strip() in {"停車場", "停车场"}:
                continue
            # 高德不提供實時車位，容量採保守展示基準；可用量依 DSAT 官方
            # 最新平均泊車率估算，前端與 AI summary 都會保留估算標記。
            total = 100
            items.append(
                {
                    "name": poi["name"],
                    "district": poi.get("address", "澳門"),
                    "lng": poi["location"][0],
                    "lat": poi["location"][1],
                    "total": total,
                    "available": round(total * (1 - occupancy)),
                    "poi_id": poi.get("id"),
                    "availability_is_estimate": True,
                }
            )
        return {
            "items": items,
            "source_status": "success",
            "source_name": "交通事務局 DSAT + 高德 POI",
            "availability_is_estimate": True,
            "error": None,
        }
    except Exception as exc:
        return {"items": fallback, "source_status": "fallback", "error": str(exc)}
