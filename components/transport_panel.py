"""交通方式比較面板 — 多維度對比表、推薦卡片與圖表整合。"""
from __future__ import annotations

import streamlit as st

from components.charts import transport_comparison_chart, transport_radar


def render_transport_comparison_table(options: list[dict]) -> None:
    """渲染交通方式比較表 — 清晰的對比型表格。"""
    if not options:
        st.info("暫無交通方式數據可供比較。")
        return

    # 表格標頭
    header_cols = st.columns([1.2, 1, 0.9, 0.9, 0.8, 0.8, 1.1])
    headers = ["交通方式", "⏱ 時間", "💰 費用", "🚶 步行", "🛋️ 舒適", "🌱 環保", "⭐ 推薦"]
    for col, h in zip(header_cols, headers):
        with col:
            st.markdown(f"<small style='color:#68758A;font-weight:600;'>{h}</small>", unsafe_allow_html=True)
    st.markdown("<hr style='margin:4px 0;border-color:rgba(55,80,120,0.08);'>", unsafe_allow_html=True)

    # 表格行
    rank = 1
    for opt in options:
        row_cols = st.columns([1.2, 1, 0.9, 0.9, 0.8, 0.8, 1.1])
        medals = {1: "🥇", 2: "🥈", 3: "🥉"}
        medal = medals.get(rank, "")
        with row_cols[0]:
            st.markdown(f"{medal} **{opt['icon']} {opt['mode_zh']}**", unsafe_allow_html=True)
        with row_cols[1]:
            t = opt.get("time_min")
            st.markdown(f"{t} 分鐘" if t else "—")
        with row_cols[2]:
            st.markdown(f"MOP {opt['cost_mop']:.1f}")
        with row_cols[3]:
            st.markdown(f"{opt['walking_distance_km']:.1f} km")
        with row_cols[4]:
            _score_bar(opt.get("comfort_score", 50))
        with row_cols[5]:
            _score_bar(opt.get("eco_score", 50), "green")
        with row_cols[6]:
            _score_bar(opt["overall_score"], "primary")
        rank += 1


def render_recommended_transport(top_option: dict, city_status: dict) -> None:
    """推薦交通方式大卡片。"""
    if not top_option:
        return

    st.markdown(f"""
    <div class="advice">
      <b>{top_option['icon']} 推薦交通方式：{top_option['mode_zh']}</b><br><br>
      綜合推薦指數：<b>{top_option['overall_score']}/100</b><br>
      預計時間：<b>{top_option.get('time_min', '--')} 分鐘</b>｜預計費用：<b>MOP {top_option['cost_mop']:.1f}</b><br>
      舒適度：{top_option.get('comfort_score', '--')}｜環保指數：{top_option.get('eco_score', '--')}<br>
      <small>{top_option.get('note', '')}</small>
    </div>
    """, unsafe_allow_html=True)


def render_transport_charts(options: list[dict]) -> None:
    """渲染比較圖表 — 柱狀圖 + 雷達圖。"""
    if not options:
        return
    c1, c2 = st.columns([1, 1.2])
    with c1:
        st.plotly_chart(transport_comparison_chart(options), use_container_width=True)
    with c2:
        st.plotly_chart(transport_radar(options), use_container_width=True)


def _score_bar(score: float, color: str = "primary") -> None:
    """微型分數進度條。"""
    colors = {
        "primary": "#3478F6",
        "green": "#22B573",
        "orange": "#F59E42",
        "red": "#EF5B67",
    }
    c = colors.get(color, "#3478F6")
    st.markdown(
        f'<div style="background:rgba(55,80,120,0.06);border-radius:6px;height:6px;width:100%;margin:4px 0;">'
        f'<div style="background:{c};height:100%;width:{score}%;border-radius:6px;"></div></div>'
        f'<small style="color:#68758A;">{score:.0f}/100</small>',
        unsafe_allow_html=True,
    )
