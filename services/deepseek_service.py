"""DeepSeek OpenAI-compatible streaming service with local rule fallback."""
from __future__ import annotations

import json
import time
from collections.abc import Generator

import requests

from config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL, REQUEST_TIMEOUT

SYSTEM_PROMPT = """你是「Macau AI City Brain」的澳門城市智慧分析助手。
你需要根據系統提供的澳門真實 API 數據，提供客觀、實用、具體的出行、泊車、
人流、天氣和生活建議。必須使用繁體中文，不能編造不存在的資料；資料不足時
必須明確說明。分析要像城市指揮中心決策報告，包含結論、原因、風險和行動建議。"""


def local_rule_analysis(city_status: dict, task_type: str) -> str:
    parking = city_status["parking"]["parking_pressure"]
    heat = city_status["tourism"]["visitor_heat"]
    weather = city_status["weather"]["weather_risk"]
    public = city_status["transport"]["suggest_public_transport"]
    action = "建議優先使用公共交通" if public else "可考慮自駕，出發前再次確認路況"
    estimate_note = (
        "泊車空位為依交通事務局最新平均泊車率估算。"
        if any(x.get("availability_is_estimate") for x in city_status["parking"]["items"])
        else ""
    )
    return f"""### 本地規則分析：{task_type}

**一句話總結**：目前泊車壓力為「{parking}」、旅遊熱度為「{heat}」、天氣風險為「{weather}」，{action}。

**城市狀態評級**：城市總分 {city_status['scores']['city_score']}/100，出行舒適度 {city_status['scores']['travel_comfort']}/100。

**出行與泊車建議**：系統顯示可用車位合計 {city_status['parking']['available_spaces_total']} 個。{estimate_note}

**天氣與戶外風險**：{city_status['weather']['condition']}，溫度 {city_status['weather']['temperature']}°C，濕度 {city_status['weather']['humidity']}%。

**旅遊人流提醒**：熱點包括 {"、".join(city_status['tourism']['hot_areas'])}。目前沒有官方即時入境人次 API，熱度依真實 POI 與生活密度計算。

**最終行動建議**：{action}。"""


def _simulate_stream(text: str) -> Generator[str, None, None]:
    for part in text.splitlines(keepends=True):
        yield part
        time.sleep(0.035)


def generate_city_analysis_stream(
    city_status: dict, task_type: str = "城市綜合分析"
) -> Generator[str, None, None]:
    """Use DeepSeek stream=True; automatically fall back to local rules."""
    fallback_text = (
        "> DeepSeek API 暫時無法連接，以下為本地規則分析示例。\n\n"
        + local_rule_analysis(city_status, task_type)
    )
    if not DEEPSEEK_API_KEY:
        yield from _simulate_stream(fallback_text)
        return

    prompt = f"""以下是系統整理好的澳門城市即時資料 summary JSON：
{json.dumps(city_status, ensure_ascii=False, default=str)}

任務類型：{task_type}

請按以下格式輸出：
1. 一句話總結
2. 城市狀態評級
3. 出行建議
4. 泊車建議
5. 天氣與戶外風險
6. 旅遊人流提醒
7. 餐飲／生活建議
8. 最終行動建議

只使用繁體中文，不要編造數字。若 visitor_count_available 為 false，必須說明目前
沒有官方即時入境人次；若 availability_is_estimate 為 true，必須說明泊車空位是
依官方泊車率估算。"""
    try:
        with requests.post(
            f"{DEEPSEEK_BASE_URL.rstrip('/')}/chat/completions",
            headers={
                "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": DEEPSEEK_MODEL,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                "stream": True,
            },
            timeout=(REQUEST_TIMEOUT, 90),
            stream=True,
        ) as response:
            response.raise_for_status()
            emitted = False
            for line in response.iter_lines(decode_unicode=True):
                if not line or not line.startswith("data: "):
                    continue
                data = line[6:]
                if data == "[DONE]":
                    break
                chunk = json.loads(data)
                content = chunk["choices"][0].get("delta", {}).get("content")
                if content:
                    emitted = True
                    yield content
            if not emitted:
                raise ValueError("DeepSeek 串流沒有返回正文")
    except Exception:
        yield from _simulate_stream(fallback_text)
