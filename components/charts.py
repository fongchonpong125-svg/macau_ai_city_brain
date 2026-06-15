"""Plotly 淺色城市平台圖表元件。"""
from __future__ import annotations

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from utils.text_utils import clamp

# ── 淺色主題 ──
COLORS = ["#3478F6", "#8267E8", "#20B8CD", "#22B573", "#F59E42", "#EF5B67", "#FF8FB4"]
LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#172033", family="Noto Sans TC, Inter, sans-serif", size=12),
)

RISK_COLORS = {"low": "#22B573", "medium": "#F59E42", "high": "#EF5B67"}
GRID_COLOR = "rgba(55,80,120,0.08)"


def gauge(value: int, title: str, color: str = "#3478F6") -> go.Figure:
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        number={"suffix": "", "font": {"size": 44, "color": "#172033", "family": "Inter"}},
        title={"text": title, "font": {"size": 14, "color": "#68758A"}},
        gauge={
            "axis": {"range": [0, 100], "tickcolor": "#68758A", "tickfont": {"size": 11}},
            "bar": {"color": color, "thickness": 0.22},
            "bgcolor": "rgba(55,80,120,0.06)",
            "borderwidth": 0,
            "steps": [
                {"range": [0, 40], "color": "rgba(239,91,103,0.10)"},
                {"range": [40, 70], "color": "rgba(245,158,66,0.08)"},
                {"range": [70, 100], "color": "rgba(34,181,115,0.08)"},
            ],
        },
    ))
    fig.update_layout(**LAYOUT, height=285, margin=dict(l=24, r=24, t=50, b=15))
    return fig


def radar(scores: dict) -> go.Figure:
    labels = ["城市總分", "出行舒適", "泊車條件", "人流餘裕", "天氣", "生活便利"]
    values = [
        scores["city_score"],
        scores["travel_comfort"],
        scores["parking_score"],
        100 - scores["tourism_pressure"],
        scores["weather_score"],
        scores["life_convenience"],
    ]
    fig = go.Figure(go.Scatterpolar(
        r=values + [values[0]],
        theta=labels + [labels[0]],
        fill="toself",
        line=dict(color="#3478F6", width=2),
        fillcolor="rgba(52,120,246,0.15)",
    ))
    fig.update_layout(
        **LAYOUT, height=330, margin=dict(l=35, r=35, t=30, b=25),
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(visible=True, range=[0, 100], gridcolor=GRID_COLOR, tickfont={"size": 10}),
            angularaxis=dict(gridcolor=GRID_COLOR, tickfont={"size": 10}),
        ),
        showlegend=False,
    )
    return fig


def parking_bar(items: list[dict]) -> go.Figure:
    ordered = sorted(items, key=lambda x: x["recommendation_score"], reverse=True)
    colors = [RISK_COLORS[x["pressure"]] for x in ordered]
    fig = go.Figure(go.Bar(
        x=[x["recommendation_score"] for x in ordered],
        y=[x["name"] for x in ordered],
        orientation="h",
        marker_color=colors,
        marker_line=dict(color="rgba(255,255,255,0.5)", width=1),
        text=[f'{x["available"]} 空位' for x in ordered],
        textposition="inside",
        textfont=dict(color="white", size=11),
    ))
    fig.update_layout(
        **LAYOUT, height=390, margin=dict(l=20, r=20, t=15, b=25),
        xaxis=dict(range=[0, 100], gridcolor=GRID_COLOR, title=None),
        yaxis=dict(autorange="reversed", gridcolor="rgba(0,0,0,0)", tickfont={"size": 11}),
    )
    return fig


def life_donut(life: dict) -> go.Figure:
    fig = go.Figure(go.Pie(
        labels=["餐廳", "酒店", "酒吧"],
        values=[life["restaurants_count"], life["hotels_count"], life["bars_count"]],
        hole=0.68,
        marker_colors=["#F59E42", "#8267E8", "#EF5B67"],
        textinfo="label+percent",
        textfont={"size": 12},
    ))
    fig.update_layout(
        **LAYOUT, height=300, margin=dict(l=20, r=20, t=20, b=20),
        showlegend=False,
        annotations=[dict(
            text="生活<br>設施", x=0.5, y=0.5,
            showarrow=False, font=dict(color="#172033", size=15),
        )],
    )
    return fig


def transport_comparison_chart(options: list[dict]) -> go.Figure:
    """橫向對比條形圖：顯示各交通方式的綜合分數、時間、成本。"""
    names = [o["mode_zh"] for o in options]
    scores = [o["overall_score"] for o in options]
    times = [o.get("time_min") or 0 for o in options]
    costs = [o["cost_mop"] for o in options]

    bar_colors = ["#3478F6", "#20B8CD", "#22B573", "#F59E42", "#8267E8", "#EF5B67"][:len(names)]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="綜合推薦指數", x=names, y=scores,
        marker_color=bar_colors, marker_line=dict(color="rgba(255,255,255,0.5)", width=1),
        text=[f"{s}分" for s in scores], textposition="outside", textfont=dict(color="#172033", size=12),
    ))
    fig.update_layout(
        **LAYOUT, height=340, margin=dict(l=20, r=20, t=20, b=20),
        xaxis=dict(gridcolor=GRID_COLOR, tickfont={"size": 11}),
        yaxis=dict(range=[0, 105], gridcolor=GRID_COLOR, title="推薦指數"),
        showlegend=False,
    )
    return fig


def transport_radar(options: list[dict]) -> go.Figure:
    """交通方式多維度雷達圖：時間、成本、舒適、環保、泊車。"""
    categories = ["省時", "省錢", "舒適", "環保", "便利", "綜合"]
    fig = go.Figure()

    bar_colors = ["#3478F6", "#20B8CD", "#22B573", "#F59E42", "#8267E8", "#EF5B67"]

    for i, opt in enumerate(options[:6]):
        time_score = clamp_inv(opt.get("time_min") or 60, 60)
        cost_score = clamp_inv(opt.get("cost_mop", 50), 100)
        values = [
            time_score,
            cost_score,
            opt.get("comfort_score", 50),
            opt.get("eco_score", 50),
            100 - (opt.get("parking_difficulty") or 30),
            opt.get("overall_score", 50),
        ]
        fig.add_trace(go.Scatterpolar(
            r=values + [values[0]],
            theta=categories + [categories[0]],
            fill="toself",
            name=opt["mode_zh"],
            line=dict(color=bar_colors[i % len(bar_colors)], width=1.5),
            fillcolor=bar_colors[i % len(bar_colors)].replace(")", ",0.08)"),
        ))

    fig.update_layout(
        **LAYOUT, height=380, margin=dict(l=35, r=35, t=30, b=25),
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(visible=True, range=[0, 100], gridcolor=GRID_COLOR),
            angularaxis=dict(gridcolor=GRID_COLOR, tickfont={"size": 10}),
        ),
        legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5),
    )
    return fig


def risk_timeline_chart(events: list[dict]) -> go.Figure:
    """風險時間軸視覺化。"""
    if not events:
        fig = go.Figure()
        fig.update_layout(**LAYOUT, height=200)
        return fig

    level_colors = {"danger": "#EF5B67", "warning": "#F59E42", "info": "#3478F6"}
    levels = [e["level"] for e in events]
    names = [e["title"] for e in events]
    y_pos = list(range(len(events)))

    fig = go.Figure()
    for i, (level, name) in enumerate(zip(levels, names)):
        fig.add_trace(go.Scatter(
            x=[0], y=[i],
            mode="markers+text",
            marker=dict(size=14, color=level_colors.get(level, "#94A0B5")),
            text=name, textposition="middle right", textfont=dict(size=11, color="#172033"),
            name=name,
        ))

    fig.update_layout(
        **LAYOUT, height=max(180, len(events) * 40),
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis=dict(visible=False),
        yaxis=dict(visible=False, autorange="reversed"),
        showlegend=False,
    )
    return fig


def scoring_weights_chart() -> go.Figure:
    """評分權重分佈圖。"""
    weights = {
        "天氣": 0.25, "泊車": 0.20, "人流餘裕": 0.20,
        "交通": 0.20, "生活便利": 0.15,
    }
    fig = go.Figure(go.Pie(
        labels=list(weights.keys()),
        values=[v * 100 for v in weights.values()],
        hole=0.55,
        marker_colors=["#20B8CD", "#3478F6", "#EF5B67", "#F59E42", "#22B573"],
        textinfo="label+percent",
        textfont={"size": 12},
    ))
    fig.update_layout(
        **LAYOUT, height=300, margin=dict(l=20, r=20, t=20, b=20),
        showlegend=False,
    )
    return fig


def historical_line_chart(
    data=None,
    x=None,
    y=None,
    title: str = "歷史趨勢圖",
    height: int = 360,
    **kwargs,
) -> go.Figure:
    """城市狀態歷史折線圖 — 健壯版。

    支援多種輸入格式：
    - list[dict]（舊版兼容）
    - pandas DataFrame
    - 空值 → 自動生成 Demo 示意數據

    Args:
        data: 歷史數據（list[dict] 或 DataFrame 或 None）
        x: x 軸欄位名（可選，自動偵測）
        y: y 軸欄位名（可選，自動偵測第一個數值欄位）
        title: 圖表標題
        height: 圖表高度
        **kwargs: 兼容額外參數（color, label, subtitle 等，會被忽略）

    Returns:
        plotly.graph_objects.Figure
    """
    # ── 處理 DataFrame ──
    if isinstance(data, pd.DataFrame):
        df = data
        if df.empty:
            st.info("暫無歷史數據可顯示")
            return go.Figure()

        # 自動偵測 x 軸
        x_candidates = ["time", "date", "datetime", "timestamp", "created_at"]
        if x is None:
            for col in x_candidates:
                if col in df.columns:
                    x = col
                    break
            if x is None:
                x = df.columns[0]  # fallback: 第一欄

        # 自動偵測 y 軸
        if y is None:
            numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
            if x in numeric_cols:
                numeric_cols.remove(x)
            if numeric_cols:
                y = numeric_cols  # 畫所有數值欄
            else:
                st.warning(f"無法識別數值欄位，顯示原始數據")
                st.dataframe(df)
                return go.Figure()

        y_list = y if isinstance(y, list) else [y]
        fig = go.Figure()
        for y_col in y_list:
            fig.add_trace(go.Scatter(
                x=df[x], y=df[y_col],
                mode="lines+markers", name=str(y_col),
                line=dict(width=2), marker=dict(size=6),
            ))
        fig.update_layout(
            **LAYOUT, height=height, margin=dict(l=20, r=20, t=30, b=20),
            xaxis=dict(gridcolor=GRID_COLOR),
            yaxis=dict(gridcolor=GRID_COLOR),
            title=dict(text=title, font=dict(size=14, color="#172033")),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
            hovermode="x unified",
        )
        return fig

    # ── 處理 list[dict] 或空值 ──
    if data is None:
        data = []

    if not isinstance(data, list):
        st.warning(f"不支援的數據類型：{type(data).__name__}，顯示原始數據")
        st.dataframe(data)
        return go.Figure()

    if len(data) == 0:
        # 生成 Demo 示意數據
        from datetime import datetime, timedelta

        today = datetime.now()
        data = []
        for i in range(7):
            d = today - timedelta(days=6 - i)
            data.append({
                "date": d.strftime("%m/%d"),
                "city_score": 68 + (i % 3) * 5,
                "travel_comfort": 72 + (i % 2) * 8,
                "parking_score": 55 + (i % 4) * 7,
            })

    # ── 自動偵測 x 欄位 ──
    x_candidates = ["date", "time", "datetime", "timestamp", "created_at"]
    if x is None:
        sample_keys = list(data[0].keys()) if data else []
        for candidate in x_candidates:
            if candidate in sample_keys:
                x = candidate
                break
        if x is None:
            x = sample_keys[0] if sample_keys else "date"

    # ── 自動偵測 y 欄位 ──
    if y is None:
        sample_keys = list(data[0].keys()) if data else []
        numeric_keys = [
            k for k in sample_keys
            if k != x and isinstance(data[0].get(k), (int, float))
        ]
        if numeric_keys:
            y = numeric_keys
        else:
            # 排除 x，其餘都算
            y = [k for k in sample_keys if k != x]

    y_list = y if isinstance(y, list) else [y]

    # ── 繪圖 ──
    fig = go.Figure()
    line_colors = ["#3478F6", "#20B8CD", "#22B573", "#F59E42", "#8267E8", "#EF5B67"]
    for i, y_col in enumerate(y_list):
        try:
            x_vals = [d[x] for d in data]
            y_vals = [d[y_col] for d in data]
            fig.add_trace(go.Scatter(
                x=x_vals, y=y_vals,
                mode="lines+markers", name=str(y_col),
                line=dict(color=line_colors[i % len(line_colors)], width=2.5),
                marker=dict(size=7),
            ))
        except (KeyError, TypeError, IndexError):
            continue

    fig.update_layout(
        **LAYOUT, height=height, margin=dict(l=20, r=20, t=30, b=20),
        xaxis=dict(gridcolor=GRID_COLOR, title=x if x else None),
        yaxis=dict(gridcolor=GRID_COLOR, title="數值"),
        title=dict(text=title, font=dict(size=14, color="#172033")),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        hovermode="x unified",
    )
    return fig


def clamp_inv(value: float, max_val: float) -> float:
    """反向映射：值越小分數越高。"""
    if value <= 0:
        return 50
    return clamp((1 - min(value, max_val) / max_val) * 100)
