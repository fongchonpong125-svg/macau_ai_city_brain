"""學生智慧出行面板 — 專為澳門學生設計的界面元件。"""
from __future__ import annotations

import streamlit as st


def render_student_dashboard(student: dict) -> None:
    """渲染學生專屬儀表板。"""
    school = student.get("school_name", "培華中學")
    district = student.get("school_district", "氹仔")

    # ── 學校資訊卡片 ──
    st.markdown(f"""
    <div class="glass-panel">
      <b>🏫 {school}</b> · {district}<br>
      <small style="color:#68758A;">{student.get('student_brief', '')}</small>
    </div>
    """, unsafe_allow_html=True)

    # ── 天氣提醒 ──
    alerts = student.get("weather_alerts", [])
    if alerts:
        st.markdown('<div class="section-title">🌤️ 天氣提醒</div>', unsafe_allow_html=True)
        for alert in alerts:
            level_class = alert.get("level", "info")
            st.markdown(f"""
            <div class="event-card {level_class}">
              <div class="event-icon">{alert['icon']}</div>
              <div><b>{alert['msg']}</b></div>
            </div>
            """, unsafe_allow_html=True)

    # ── 出行建議 ──
    st.markdown('<div class="section-title">🚸 出行建議</div>', unsafe_allow_html=True)

    cols = st.columns(3)
    with cols[0]:
        leave_early = student.get("leave_early", False)
        extra = student.get("extra_minutes", 0)
        early_text = f"⚠️ 建議提早 {extra} 分鐘出門" if leave_early else "✅ 可按正常時間出門"
        rec_time = student.get("recommended_departure", "07:30")
        st.markdown(f"""
        <div class="metric-card" style="min-height:100px;">
          <div class="metric-label">建議出發時間</div>
          <div class="metric-value" style="font-size:1.5rem;">{rec_time}</div>
          <div class="metric-detail">{early_text}</div>
          <div class="metric-line blue"></div>
        </div>
        """, unsafe_allow_html=True)

    with cols[1]:
        zone = student.get("school_zone_pressure", {})
        level = zone.get("level_zh", "--")
        st.markdown(f"""
        <div class="metric-card" style="min-height:100px;">
          <div class="metric-label">學校周邊壓力</div>
          <div class="metric-value" style="font-size:1.5rem;">{level}</div>
          <div class="metric-detail">{zone.get('nearby_parking_count', 0)} 個附近停車場</div>
          <div class="metric-line orange"></div>
        </div>
        """, unsafe_allow_html=True)

    with cols[2]:
        is_exam = student.get("is_exam_season", False)
        exam_text = "⚠️ 考試月，請提前準備" if is_exam else "✅ 正常上課週"
        st.markdown(f"""
        <div class="metric-card" style="min-height:100px;">
          <div class="metric-label">學期狀態</div>
          <div class="metric-value" style="font-size:1.5rem;">{'📝' if is_exam else '📚'}</div>
          <div class="metric-detail">{exam_text}</div>
          <div class="metric-line violet"></div>
        </div>
        """, unsafe_allow_html=True)

    # ── 提早出門原因 ──
    reasons = student.get("leave_early_reasons", [])
    if reasons:
        st.markdown('<div class="section-title">⚠️ 提早出門原因</div>', unsafe_allow_html=True)
        for r in reasons:
            st.markdown(f"- {r}")

    # ── 交通建議 ──
    transport_sug = student.get("transport_suggestions", [])
    if transport_sug:
        st.markdown('<div class="section-title">🚗 交通方式建議</div>', unsafe_allow_html=True)
        for sug in sorted(transport_sug, key=lambda x: x.get("priority", 99)):
            st.markdown(f"""
            <div class="event-card info">
              <div class="event-icon">{sug['icon']}</div>
              <div>
                <b>{sug['text']}</b>
                <br><small style="color:#68758A;">{sug.get('detail', '')}</small>
              </div>
            </div>
            """, unsafe_allow_html=True)

    # ── 家長接送建議 ──
    parent_advice = student.get("parent_parking_advice", "")
    if parent_advice:
        st.markdown('<div class="section-title">👨‍👩‍👧 家長接送泊車建議</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="advice">{parent_advice}</div>', unsafe_allow_html=True)

    # ── 考試提示 ──
    exam_tips = student.get("exam_tips", [])
    if exam_tips:
        st.markdown('<div class="section-title">📝 考試期間提示</div>', unsafe_allow_html=True)
        for tip in exam_tips:
            st.markdown(f"- {tip}")

    # ── 放學後建議 ──
    after = student.get("after_school_suggestions", [])
    if after:
        st.markdown('<div class="section-title">🌤️ 放學後建議</div>', unsafe_allow_html=True)
        for s in after:
            st.markdown(f"- {s}")
