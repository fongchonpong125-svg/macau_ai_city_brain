"""城市風險面板 — 風險列表、時間軸、級別摘要。"""
from __future__ import annotations

import streamlit as st

from services.risk_service import get_risk_summary


def render_risk_summary_banner(events: list[dict]) -> None:
    """風險摘要橫幅 — 顯示整體風險級別。"""
    summary = get_risk_summary(events)

    level_styles = {
        "normal": ("🟢", "城市狀態正常", "#22B573", "rgba(34,181,115,0.08)"),
        "info": ("🔵", "有輕微影響", "#3478F6", "rgba(52,120,246,0.08)"),
        "warning": ("🟠", "需要注意", "#F59E42", "rgba(245,158,66,0.08)"),
        "danger": ("🔴", "高風險狀態", "#EF5B67", "rgba(239,91,103,0.08)"),
    }
    icon, label, color, bg = level_styles.get(summary["overall_level"], level_styles["normal"])

    st.markdown(f"""
    <div style="background:{bg};border:1px solid {color}33;border-radius:16px;padding:16px 20px;margin-bottom:1rem;">
      <div style="display:flex;align-items:center;gap:12px;">
        <span style="font-size:2rem;">{icon}</span>
        <div>
          <b style="font-size:1.1rem;color:#172033;">城市風險狀態：{label}</b>
          <br><span style="color:#68758A;font-size:0.82rem;">
            {summary['danger_count']} 個高風險 · {summary['warning_count']} 個需注意 · {summary['info_count']} 個提示
            · 更新於 {summary['updated']}
          </span>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)


def render_risk_list(events: list[dict]) -> None:
    """渲染風險事件列表（卡片式）。"""
    if not events:
        st.success("✅ 目前沒有偵測到異常風險，城市各項指標運行正常。")
        return

    from components.light_dashboard import event_card

    for event in events:
        with st.expander(f"{event.get('icon', '📌')} {event['title']} — {_level_label(event['level'])}", expanded=(event["level"] in ("danger", "warning"))):
            st.markdown(f"**說明**：{event['description']}")
            st.markdown(f"**時間**：{event.get('time', '--')} ｜ **類別**：{event.get('category', '--')}")
            if event.get("actions"):
                st.markdown("**建議行動**：")
                for action in event["actions"]:
                    st.markdown(f"- {action}")


def render_risk_timeline(events: list[dict]) -> None:
    """渲染風險時間軸視覺。"""
    st.markdown('<div class="section-title">📋 風險時間軸</div>', unsafe_allow_html=True)

    timeline_html = ""
    for e in events:
        level_class = e.get("level", "info")
        timeline_html += f"""
        <div class="timeline-item {level_class}">
          <div class="timeline-time">{e.get('time', '--')}</div>
          <div class="timeline-content">
            <b>{e['title']}</b><br>
            <small style="color:#68758A;">{e.get('description', '')}</small>
          </div>
        </div>"""

    st.markdown(timeline_html, unsafe_allow_html=True)


def _level_label(level: str) -> str:
    labels = {"danger": "🔴 高風險", "warning": "🟠 需注意", "info": "🔵 提示", "normal": "🟢 正常"}
    return labels.get(level, level)
