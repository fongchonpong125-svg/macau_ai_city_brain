"""澳門實時天氣服務：優先 data.gov.mo，否則讀取 SMG 官方公開頁面。"""
from __future__ import annotations

import re

import requests
from bs4 import BeautifulSoup

from config import DATA_GOV_ENDPOINTS, REQUEST_TIMEOUT, SMG_REALTIME_WEATHER_URL
from services.data_gov_service import fetch_data_gov_api


def _number_after_label(text: str, label: str) -> float | None:
    match = re.search(rf"{label}.*?(-?\d+(?:\.\d+)?)", text, re.S)
    return float(match.group(1)) if match else None


def _fetch_smg_weather() -> dict:
    response = requests.get(
        SMG_REALTIME_WEATHER_URL,
        timeout=REQUEST_TIMEOUT,
        headers={"User-Agent": "Macau-AI-City-Brain/1.0"},
    )
    response.raise_for_status()
    response.encoding = "utf-8"
    soup = BeautifulSoup(response.text, "html.parser")

    rows = [" ".join(row.stripped_strings) for row in soup.find_all("tr")]
    temperature = humidity = wind_speed = rainfall = None
    for row in rows:
        if temperature is None and "室外氣溫" in row:
            temperature = _number_after_label(row, "室外氣溫")
        elif humidity is None and "相對濕度" in row:
            humidity = _number_after_label(row, "相對濕度")
        elif rainfall is None and "每小時雨量" in row:
            rainfall = _number_after_label(row, "每小時雨量")
        elif wind_speed is None and ("風 速" in row or "風速" in row):
            wind_speed = _number_after_label(row, r"風\s*速")

    if temperature is None or humidity is None or wind_speed is None:
        raise ValueError("SMG 實時天氣欄位解析失敗")
    condition = "有雨" if (rainfall or 0) > 0 else "無明顯降雨"
    return {
        "temperature": temperature,
        "humidity": humidity,
        "wind_speed": wind_speed,
        "condition": condition,
        "rainfall_mm": rainfall or 0,
        "source_name": "澳門地球物理氣象局 SMG",
        "source_url": SMG_REALTIME_WEATHER_URL,
        "source_status": "success",
        "error": None,
    }


def get_weather(fallback: dict) -> dict:
    configured = DATA_GOV_ENDPOINTS["weather"]
    if configured:
        result = fetch_data_gov_api(configured)
        if result["source_status"] == "success":
            # 未知數據集欄位先保留原始資料，並繼續用 SMG 可靠映射顯示數值。
            fallback = {**fallback, "data_gov_raw_available": True}
    try:
        return _fetch_smg_weather()
    except Exception as exc:
        return {**fallback, "source_status": "fallback", "error": str(exc)}
