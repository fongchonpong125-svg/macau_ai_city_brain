"""向後兼容層 — 所有功能已整合至 light_dashboard.py。"""
# 保留原有 import 路徑以確保向後兼容
from components.light_dashboard import (
    advice_box,
    event_card,
    glass_card,
    metric_card,
    mode_banner,
    page_header,
    page_header_with_badge,
    render_metrics,
    risk_badge,
    skeleton_metrics,
    top_nav,
)
