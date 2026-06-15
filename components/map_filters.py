"""地圖分類篩選器 — 讓用戶控制地圖上顯示的 Marker 類型。"""
from __future__ import annotations

import streamlit as st


CATEGORY_CONFIG = {
    "parking":    {"label": "🅿️ 停車場",   "color": "green",  "default": True},
    "bus":        {"label": "🚌 巴士站",   "color": "blue",   "default": True},
    "restaurant": {"label": "🍜 餐廳",     "color": "yellow", "default": True},
    "hotel":      {"label": "🏨 酒店",     "color": "purple", "default": True},
    "bar":        {"label": "🍸 酒吧",     "color": "pink",   "default": False},
    "attraction": {"label": "📸 景點",     "color": "purple", "default": True},
    "hospital":   {"label": "🏥 醫院",     "color": "red",    "default": True},
    "school":     {"label": "🏫 學校",     "color": "cyan",   "default": True},
    "facility":   {"label": "🏛️ 公共設施", "color": "cyan",   "default": False},
    "heatmap":    {"label": "🔥 人流熱區", "color": "red",    "default": False},
}


def render_map_category_filters() -> dict[str, bool]:
    """渲染地圖分類 Chip 篩選器，返回各分類的開關狀態。"""
    st.markdown('<div class="section-title">🗂️ 地圖圖層</div>', unsafe_allow_html=True)
    st.caption("選擇要在城市地圖上顯示的資料類型")

    active = {}
    cols = st.columns(5)
    for i, (key, config) in enumerate(CATEGORY_CONFIG.items()):
        with cols[i % 5]:
            active[key] = st.checkbox(
                config["label"],
                value=config["default"],
                key=f"map_filter_{key}",
            )

    return active


def get_map_filters_json(active: dict[str, bool]) -> str:
    """生成傳遞給 JavaScript 地圖的篩選器 JSON。"""
    import json
    return json.dumps(active, ensure_ascii=False)
