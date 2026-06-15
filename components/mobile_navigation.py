"""手機端底部導航欄 — 在小螢幕設備上顯示。"""
import streamlit as st


def render_mobile_nav(current_page: str = "") -> None:
    """在手機尺寸設備上渲染底部導航欄。
    使用 CSS media query 自動隱藏／顯示。
    """
    nav_items = [
        {"id": "overview", "label": "總覽", "icon": "🏠", "page": "城市總覽 Dashboard"},
        {"id": "map", "label": "地圖", "icon": "🗺️", "page": "實時城市地圖"},
        {"id": "travel", "label": "出行", "icon": "🚗", "page": "AI 出行決策"},
        {"id": "parking", "label": "泊車", "icon": "🅿️", "page": "AI 泊車雷達"},
        {"id": "brief", "label": "簡報", "icon": "📋", "page": "今日澳門 AI 簡報"},
    ]

    items_html = ""
    for item in nav_items:
        active = "active" if current_page and item["page"] in current_page else ""
        items_html += f"""
        <div class="mobile-nav-item {active}">
          <span class="mobile-nav-icon">{item['icon']}</span>
          {item['label']}
        </div>"""

    st.markdown(f"""
    <div class="mobile-nav">
      <div class="mobile-nav-inner">
        {items_html}
      </div>
    </div>
    """, unsafe_allow_html=True)


def mobile_page_switcher() -> str | None:
    """在側邊欄被隱藏時，提供手機端頁面選擇下拉選單。
    放在主內容區頂部。
    """
    from config import APP_NAME

    pages = [
        "城市總覽 Dashboard", "實時城市地圖", "AI 出行決策",
        "多交通方式比較", "AI 泊車雷達", "巴士與公共交通中心",
        "旅遊與人流分析", "天氣與戶外風險", "餐飲與生活推薦",
        "學生智慧出行", "城市異常與風險中心", "今日澳門 AI 簡報",
        "城市數據實驗室", "資料來源與項目說明",
    ]

    selected = st.selectbox(
        "📱 導航選單",
        pages,
        label_visibility="collapsed",
        key="mobile_nav_select",
    )
    return selected
