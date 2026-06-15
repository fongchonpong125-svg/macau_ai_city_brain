"""淺色城市平台核心 Dashboard 元件 — KPI 卡片、頁首、模式標語。"""
from html import escape

import streamlit as st

from utils.text_utils import risk_zh


def top_nav(mode: str, last_updated: str) -> None:
    """固定頂部導航欄。"""
    dot_class = "demo" if mode == "demo" else ""
    mode_label = "LIVE" if mode == "live" else "DEMO"
    st.markdown(f"""
    <div class="top-nav">
      <div class="top-nav-logo">🧠 Macau AI<span>City Brain</span></div>
      <div class="top-nav-status">
        <div class="top-nav-dot {dot_class}"></div>
        {mode_label} · {last_updated}
      </div>
    </div>
    """, unsafe_allow_html=True)


def page_header(title: str, subtitle: str) -> None:
    """頁面標題與副標題 Hero 區塊。"""
    st.markdown(f"""
    <section class="page-hero">
      <div>
        <h1>{title}</h1>
        <p>{subtitle}</p>
      </div>
    </section>
    """, unsafe_allow_html=True)


def page_header_with_badge(title: str, subtitle: str, mode: str) -> None:
    """含模式 Badge 的頁面標題。"""
    badge_class = "live" if mode == "live" else "demo"
    badge_text = "🟢 LIVE 模式" if mode == "live" else "🟠 DEMO 模式"
    st.markdown(f"""
    <section class="page-hero">
      <div>
        <h1>{title}</h1>
        <p>{subtitle}</p>
      </div>
      <div class="page-hero-badge {badge_class}">
        <span class="orb"></span> {badge_text}
      </div>
    </section>
    """, unsafe_allow_html=True)


def mode_banner(mode: str) -> None:
    """模式提示橫幅。"""
    if mode == "demo":
        st.markdown(
            '<div class="demo-banner">🟠 <b>Demo 模式</b>：部分資料為示範用途。'
            '所有頁面與 AI 功能仍可正常運作。填入 API Key 後自動切換至 Live。</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div class="live-banner">🟢 <b>Live 模式</b>：目前指標由已配置的即時 API 數據驅動。</div>',
            unsafe_allow_html=True,
        )


def metric_card(label: str, value: str | int, detail: str, tone: str = "cyan") -> None:
    """KPI 指標卡片。tone: cyan | violet | orange | red | blue | green"""
    st.markdown(f"""
    <div class="metric-card">
      <div class="metric-label">{label}</div>
      <div class="metric-value">{value}</div>
      <div class="metric-detail">{detail}</div>
      <div class="metric-line {tone}"></div>
    </div>
    """, unsafe_allow_html=True)


def render_metrics(city_status: dict) -> None:
    """渲染六個 KPI 指標卡片矩陣。"""
    scores = city_status["scores"]
    cols = st.columns(6)
    values = [
        ("城市總分", scores["city_score"], "綜合運行指數", "cyan"),
        ("出行舒適度", scores["travel_comfort"], "步行與交通", "violet"),
        ("泊車壓力", risk_zh(city_status["parking"]["parking_pressure"]),
         f'{city_status["parking"]["available_spaces_total"]} 個空位', "orange"),
        ("旅客熱度", risk_zh(city_status["tourism"]["visitor_heat"]),
         f'{city_status["tourism"]["visitor_count"]:,} 人次', "red"),
        ("天氣風險", risk_zh(city_status["weather"]["weather_risk"]),
         city_status["weather"]["condition"], "blue"),
        ("生活便利度", scores["life_convenience"],
         f'{city_status["life"]["restaurants_count"]} 間餐廳', "green"),
    ]
    for col, data in zip(cols, values):
        with col:
            metric_card(*data)


def skeleton_metrics() -> None:
    """Skeleton Loading 佔位效果。"""
    cols = st.columns(6)
    for col in cols:
        with col:
            st.markdown(
                '<div class="metric-card"><div class="skeleton skeleton-title"></div>'
                '<div class="skeleton skeleton-text" style="width:80%"></div>'
                '<div class="skeleton skeleton-text" style="width:50%"></div></div>',
                unsafe_allow_html=True,
            )


def glass_card(content: str, title: str = "") -> None:
    """毛玻璃風格資訊卡片。"""
    title_html = f"<b>{title}</b><br><br>" if title else ""
    st.markdown(
        f'<div class="glass-panel">{title_html}{content}</div>',
        unsafe_allow_html=True,
    )


def advice_box(text: str, title: str = "") -> None:
    """建議提示框。"""
    title_html = f"<b>{title}</b><br>" if title else ""
    st.markdown(
        f'<div class="advice">{title_html}{text}</div>',
        unsafe_allow_html=True,
    )


def risk_badge(level: str) -> str:
    """風險等級 Badge HTML。"""
    labels = {"low": "低", "medium": "中", "high": "高"}
    return f'<span class="badge {level}">{labels.get(level, level)}</span>'


def event_card(event: dict) -> None:
    """城市事件通知卡片。

    兼容完整風險事件（title/description/actions）與學生提醒（msg）。
    外部資料先做 HTML escape，避免 API 文字破壞卡片結構。
    """
    level_class = event.get("level", "info")
    icon = escape(str(event.get("icon", "📌")))
    title = escape(str(event.get("title") or event.get("msg") or "城市提醒"))
    description = escape(str(event.get("description", "")))
    actions = event.get("actions", [])
    if not isinstance(actions, list):
        actions = [actions]
    action_html = "".join(
        f'<span style="display:inline-block;margin:3px 4px 0 0;padding:3px 8px;border-radius:6px;background:rgba(52,120,246,0.06);font-size:0.7rem;">{escape(str(action))}</span>'
        for action in actions
    )
    st.markdown(f"""
    <div class="event-card {level_class}">
      <div class="event-icon">{icon}</div>
      <div>
        <b>{title}</b>
        <p style="margin:4px 0;color:var(--text-secondary);font-size:0.8rem;">{description}</p>
        {action_html}
      </div>
    </div>
    """, unsafe_allow_html=True)
