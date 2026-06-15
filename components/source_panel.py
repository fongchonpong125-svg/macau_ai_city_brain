"""資料來源狀態面板 — 透明展示每個 API 的 LIVE/FALLBACK/FAILED 狀態。"""
import streamlit as st


def render_sources(statuses: dict) -> None:
    """渲染 API 資料來源狀態列表。"""
    for name, value in statuses.items():
        label = {"success": "LIVE", "fallback": "FALLBACK", "failed": "FAILED"}.get(
            value, value.upper()
        )
        st.markdown(
            f'<div class="source-row"><span>{name}</span>'
            f'<b class="{value}">{label}</b></div>',
            unsafe_allow_html=True,
        )


def render_source_dashboard(statuses: dict) -> None:
    """渲染帶統計的資料來源儀表板。"""
    total = len(statuses)
    live = sum(1 for v in statuses.values() if v == "success")
    fallback = sum(1 for v in statuses.values() if v == "fallback")
    failed = sum(1 for v in statuses.values() if v == "failed")

    cols = st.columns(4)
    with cols[0]:
        st.markdown(f"""
        <div class="metric-card" style="min-height:90px;">
          <div class="metric-label">API 總數</div>
          <div class="metric-value" style="font-size:1.5rem;">{total}</div>
          <div class="metric-line cyan"></div>
        </div>
        """, unsafe_allow_html=True)
    with cols[1]:
        st.markdown(f"""
        <div class="metric-card" style="min-height:90px;">
          <div class="metric-label">LIVE</div>
          <div class="metric-value" style="font-size:1.5rem;color:#22B573;">{live}</div>
          <div class="metric-line green"></div>
        </div>
        """, unsafe_allow_html=True)
    with cols[2]:
        st.markdown(f"""
        <div class="metric-card" style="min-height:90px;">
          <div class="metric-label">備援</div>
          <div class="metric-value" style="font-size:1.5rem;color:#F59E42;">{fallback}</div>
          <div class="metric-line orange"></div>
        </div>
        """, unsafe_allow_html=True)
    with cols[3]:
        st.markdown(f"""
        <div class="metric-card" style="min-height:90px;">
          <div class="metric-label">離線</div>
          <div class="metric-value" style="font-size:1.5rem;color:#EF5B67;">{failed}</div>
          <div class="metric-line red"></div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">API 詳細狀態</div>', unsafe_allow_html=True)
    render_sources(statuses)
