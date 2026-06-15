"""Macau AI City Brain — Python 驅動的澳門城市綜合分析指揮艙（14 頁完整版）。
Python 為核心運行內核：API 請求、數據清洗、評分計算、AI Prompt 構建、Demo fallback。
JavaScript 僅用於 Google Maps 顯示、Marker、路線繪製與輕量動畫。
"""
from __future__ import annotations

from pathlib import Path

import streamlit as st

# ── 組件導入 ──
from components.ai_panel import stream_analysis
from components.browser_guard import install_browser_guard
from components.charts import (
    gauge,
    historical_line_chart,
    life_donut,
    parking_bar,
    radar,
    scoring_weights_chart,
)
from components.light_dashboard import (
    advice_box,
    event_card,
    glass_card,
    metric_card,
    mode_banner,
    page_header,
    page_header_with_badge,
    render_metrics,
)
from components.map_filters import render_map_category_filters
from components.map_panel import render_map
from components.mobile_navigation import render_mobile_nav
from components.risk_panel import (
    render_risk_list,
    render_risk_summary_banner,
    render_risk_timeline,
)
from components.source_panel import render_source_dashboard
from components.student_panel import render_student_dashboard
from components.transport_panel import (
    render_recommended_transport,
    render_transport_charts,
    render_transport_comparison_table,
)

# ── 服務導入 ──
from config import (
    APP_NAME,
    APP_SUBTITLE,
    BASE_DIR,
    DEFAULT_DESTINATION,
    DEFAULT_ORIGIN,
)
from services.city_data_service import (
    create_route_from_confirmed_pois,
    create_route_from_inputs,
    get_demo_route,
    load_city_bundle,
    search_route_candidates,
)
from services.export_service import export_analysis_csv, export_city_status_json
from services.recommendation_service import calculate_recommendations
from services.scoring_service import build_city_status
from services.transport_service import calculate_transport_comparison
from utils.fallback_data import BUS_ROUTES, SCHOOLS
from utils.text_utils import clamp, risk_zh

# ── 頁面配置 ──
st.set_page_config(
    page_title=APP_NAME,
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── 載入 CSS ──
st.markdown(
    f"<style>{(BASE_DIR / 'assets' / 'style.css').read_text(encoding='utf-8')}</style>",
    unsafe_allow_html=True,
)
install_browser_guard()

# ── 數據加載（Streamlit cache）──
@st.cache_data(ttl=300, show_spinner=False)
def load_city_data() -> dict:
    return load_city_bundle()


# ── 初始化 session state ──
bundle = load_city_data()

if "route" not in st.session_state:
    st.session_state.route = get_demo_route()

if "query" not in st.session_state:
    st.session_state.query = {
        "origin": DEFAULT_ORIGIN,
        "destination": DEFAULT_DESTINATION,
        "purpose": "上學",
        "travel_mode_preference": "最快",
    }
if "route_candidates" not in st.session_state:
    st.session_state.route_candidates = None


def poi_label(poi: dict) -> str:
    """候選地點選單文字：官方 POI 名稱 + 地址 + 相關度。"""
    return f"{poi['name']}｜{poi['address']}｜高德 POI {poi['id']}｜相關度 {poi['relevance']}"

city_status = build_city_status(
    bundle,
    st.session_state.route,
    st.session_state.query,
)

# ── 側邊欄導航 ──
with st.sidebar:
    st.markdown("# 🧠 MACAU / AI")
    st.caption("Python City Intelligence Core")

    pages = {
        "🏠 城市總覽 Dashboard": "overview",
        "🗺️ 實時城市地圖": "map",
        "🚗 AI 出行決策": "travel",
        "🚦 多交通方式比較": "compare",
        "🅿️ AI 泊車雷達": "parking",
        "🚌 巴士與公共交通中心": "bus",
        "👥 旅遊與人流分析": "tourism",
        "🌤️ 天氣與戶外風險": "weather",
        "🍽️ 餐飲與生活推薦": "dining",
        "🎒 學生智慧出行": "student",
        "⚠️ 城市異常與風險中心": "risk",
        "📋 今日澳門 AI 簡報": "brief",
        "🔬 城市數據實驗室": "lab",
        "📡 資料來源與項目說明": "sources",
    }

    page = st.radio(
        "指揮艙導航",
        list(pages.keys()),
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.caption(f"最後更新：{city_status['meta']['last_updated']}")
    st.caption(f"模式：{city_status['meta']['mode'].upper()}")
    st.caption("核心：Python + Streamlit + DeepSeek")

# ── 頂部導航與模式提示 ──
mode_banner(city_status["meta"]["mode"])

# ── 手機端導航 ──
render_mobile_nav(page)

# ═══════════════════════════════════════════
# 頁面 1：城市總覽 Dashboard
# ═══════════════════════════════════════════
if page == "🏠 城市總覽 Dashboard":
    page_header_with_badge(APP_NAME, APP_SUBTITLE, city_status["meta"]["mode"])
    render_metrics(city_status)

    left, right = st.columns([1, 1.45])
    with left:
        st.plotly_chart(
            gauge(city_status["scores"]["city_score"], "城市綜合運行指數", "#3478F6"),
            use_container_width=True,
        )
    with right:
        st.plotly_chart(radar(city_status["scores"]), use_container_width=True)

    # AI 一句話建議
    advice = (
        "泊車與旅遊人流壓力偏高，建議熱門地區優先使用公共交通。"
        if city_status["transport"]["suggest_public_transport"]
        else "全市出行狀況平穩，可按目的地靈活選擇交通方式。"
    )
    advice_box(f"<b>今日澳門 AI 一句話建議</b><br>{advice}")

    # 今日重點事件
    st.markdown('<div class="section-title">📌 今日重點事件</div>', unsafe_allow_html=True)
    risks = city_status.get("risks", [])[:5]
    if risks:
        for event in risks:
            event_card(event)
    else:
        st.success("✅ 今日沒有重大城市事件，各項指標運行正常。")

    # API 在線狀態
    st.markdown('<div class="section-title">📡 API 在線狀態</div>', unsafe_allow_html=True)
    status_cols = st.columns(7)
    source_status = city_status["meta"]["source_status"]
    status_items = list(source_status.items())
    for i, (name, value) in enumerate(status_items):
        with status_cols[i % 7]:
            color = {"success": "#22B573", "fallback": "#F59E42", "failed": "#EF5B67"}.get(value, "#94A0B5")
            label = {"success": "LIVE", "fallback": "FALLBACK", "failed": "FAILED"}.get(value, value.upper())
            st.markdown(
                f'<div style="text-align:center;padding:8px;font-size:0.7rem;">'
                f'<div style="width:8px;height:8px;border-radius:50%;background:{color};margin:0 auto 4px;"></div>'
                f'{name}<br><small style="color:{color};">{label}</small></div>',
                unsafe_allow_html=True,
            )

# ═══════════════════════════════════════════
# 頁面 2：實時城市地圖
# ═══════════════════════════════════════════
elif page == "🗺️ 實時城市地圖":
    page_header("實時城市地圖", "停車場、巴士站、餐廳、酒店、景點與路線 — 投射到澳門城市空間")

    # 路線搜尋表單
    with st.form("map_route_form"):
        a, b, c = st.columns([2, 2, 1])
        origin = a.text_input("起點", st.session_state.query["origin"])
        destination = b.text_input("終點", st.session_state.query["destination"])
        submitted = c.form_submit_button("🔍 搜尋高德地點", use_container_width=True)

    if submitted:
        st.session_state.route_candidates = search_route_candidates(origin, destination)
        st.session_state.query.update({"origin": origin, "destination": destination})
        st.session_state.pop("confirmed_origin_poi", None)
        st.session_state.pop("confirmed_destination_poi", None)
        st.rerun()

    candidates = st.session_state.route_candidates
    if candidates:
        origin_candidates = candidates["origin"]["candidates"]
        destination_candidates = candidates["destination"]["candidates"]
        if not origin_candidates or not destination_candidates:
            st.error("高德未找到足夠的相關地點。請輸入更完整名稱，例如「澳門培華中學」或「澳門威尼斯人」。")
        else:
            st.info("AI／Python 已分析輸入文字並完成高德 POI 搜尋。請確認官方地點候選後，系統才會建立導航路線。")
            p1, p2 = st.columns(2)
            origin_options = {poi_label(poi): poi for poi in origin_candidates}
            destination_options = {poi_label(poi): poi for poi in destination_candidates}
            if st.session_state.get("confirmed_origin_poi") not in origin_options:
                st.session_state.pop("confirmed_origin_poi", None)
            if st.session_state.get("confirmed_destination_poi") not in destination_options:
                st.session_state.pop("confirmed_destination_poi", None)
            selected_origin_label = p1.selectbox(
                "確認起點（高德 POI）",
                list(origin_options),
                key="confirmed_origin_poi",
            )
            selected_destination_label = p2.selectbox(
                "確認終點（高德 POI）",
                list(destination_options),
                key="confirmed_destination_poi",
            )
            if st.button("✅ 確認地點並建立高德導航路線", type="primary", use_container_width=True):
                selected_origin = origin_options[selected_origin_label]
                selected_destination = destination_options[selected_destination_label]
                st.session_state.route = create_route_from_confirmed_pois(selected_origin, selected_destination)
                st.session_state.query.update(
                    {"origin": selected_origin["name"], "destination": selected_destination["name"]}
                )
                st.rerun()

    # 地圖分類篩選
    active_filters = render_map_category_filters()

    # 地圖 + 路線資訊
    map_col, info_col = st.columns([1.65, 1])
    with map_col:
        render_map(city_status, 580, active_filters)

    with info_col:
        st.plotly_chart(
            gauge(city_status["scores"]["travel_comfort"], "路線舒適度", "#8267E8"),
            use_container_width=True,
        )
        if city_status["transport"].get("location_confirmed"):
            origin_poi = city_status["transport"].get("origin_poi") or {}
            destination_poi = city_status["transport"].get("destination_poi") or {}
            glass_card(
                f"<b>{origin_poi.get('name')}</b><br><small>{origin_poi.get('address')}</small>"
                f"<br><br>→<br><br><b>{destination_poi.get('name')}</b><br><small>{destination_poi.get('address')}</small>"
                f"<br><br>距離：{city_status['transport']['route_distance_km']} km<br>"
                f"駕車：約 {city_status['transport']['driving_time_min']} 分鐘<br>"
                f"步行：約 {city_status['transport']['walking_time_min']} 分鐘",
                "已確認高德導航路線",
            )
        else:
            advice_box("尚未確認高德 POI。搜尋並選擇正確起點、終點後，才會顯示導航路線。", "等待地點確認")
        stream_analysis(city_status, "地圖路線分析", "生成路線 AI 判斷", "map_ai")

# ═══════════════════════════════════════════
# 頁面 3：AI 出行決策
# ═══════════════════════════════════════════
elif page == "🚗 AI 出行決策":
    page_header("AI 出行決策", "以 Python 整理後的 city_status 驅動 DeepSeek 綜合出行分析")

    with st.form("decision_form"):
        c1, c2, c3 = st.columns(3)
        origin = c1.text_input("起點", st.session_state.query["origin"])
        destination = c2.text_input("終點", st.session_state.query["destination"])
        purpose = c3.selectbox("出行目的", ["上學", "吃飯", "旅遊", "泊車", "過關", "其他"])

        c4, c5, c6 = st.columns(3)
        preference = c4.selectbox("交通偏好", ["最快", "最省力", "最少步行", "最容易泊車", "避開人多"])
        with_luggage = c5.checkbox("🧳 攜帶行李")
        with_elder_child = c6.checkbox("👨‍👩‍👧 與老人／兒童同行")

        c7, c8 = st.columns(2)
        accept_walking = c7.checkbox("🚶 接受步行", value=True)
        max_walk = c8.slider("最大可接受步行時間（分鐘）", 5, 60, 15) if accept_walking else 0

        if st.form_submit_button("🔍 更新出行情境", use_container_width=True):
            st.session_state.query = {
                "origin": origin,
                "destination": destination,
                "purpose": purpose,
                "travel_mode_preference": preference,
                "with_luggage": with_luggage,
                "with_elder_child": with_elder_child,
                "max_walk_min": max_walk,
            }
            st.session_state.route = create_route_from_inputs(origin, destination)
            st.rerun()

    render_metrics(city_status)

    # 出行摘要
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("駕車時間", f"{city_status['transport'].get('driving_time_min', '--')} 分鐘", "預計", "cyan")
    with c2:
        metric_card("步行時間", f"{city_status['transport'].get('walking_time_min', '--')} 分鐘", "預計", "violet")
    with c3:
        metric_card("路線距離", f"{city_status['transport'].get('route_distance_km', '--')} km", "單程", "blue")
    with c4:
        suggest = "✅ 建議公交" if city_status["transport"]["suggest_public_transport"] else "✅ 可自駕"
        metric_card("交通建議", suggest, "綜合判斷", "green")

    stream_analysis(city_status, "AI 出行綜合決策", "開始 AI 綜合分析", "travel_ai")

# ═══════════════════════════════════════════
# 頁面 4：多交通方式比較
# ═══════════════════════════════════════════
elif page == "🚦 多交通方式比較":
    page_header("多交通方式比較", "駕車、步行、巴士、的士、輕軌、共享交通 — 六維度綜合對比")

    # 計算交通比較
    transport_options = calculate_transport_comparison(
        st.session_state.query.get("origin", ""),
        st.session_state.query.get("destination", ""),
        st.session_state.route,
        city_status,
        st.session_state.query,
    )

    # 推薦最佳方式
    if transport_options:
        top = transport_options[0]
        render_recommended_transport(top, city_status)

    # 比較圖表
    render_transport_charts(transport_options)

    # 詳細比較表
    st.markdown('<div class="section-title">📊 詳細比較</div>', unsafe_allow_html=True)
    render_transport_comparison_table(transport_options)

    # AI 分析
    stream_analysis(city_status, "交通方式對比分析", "生成交通對比 AI 分析", "compare_ai")

# ═══════════════════════════════════════════
# 頁面 5：AI 泊車雷達
# ═══════════════════════════════════════════
elif page == "🅿️ AI 泊車雷達":
    page_header("AI 泊車雷達", "即時車位、壓力分級與泊車成功率決策")

    left, right = st.columns([1.25, 1])
    with left:
        st.plotly_chart(
            parking_bar(city_status["parking"]["items"]),
            use_container_width=True,
        )
        render_map(city_status, 420)

    with right:
        st.markdown('<div class="section-title">✅ 推薦停車場 Top 5</div>', unsafe_allow_html=True)
        for p in city_status["parking"]["recommended_carparks"]:
            st.markdown(
                f'<div class="parking-card"><h4>{p["name"]} '
                f'<span class="badge {p["pressure"]}">{risk_zh(p["pressure"])}壓</span></h4>'
                f'<p>可用 {p["available"]} / {p["total"]} · 推薦指數 {p["recommendation_score"]}</p></div>',
                unsafe_allow_html=True,
            )

        with st.expander("⚠️ 不建議停車場 Top 5"):
            for p in sorted(
                city_status["parking"]["items"],
                key=lambda x: x["recommendation_score"],
            )[:5]:
                st.markdown(
                    f'<div class="parking-card"><h4>{p["name"]} '
                    f'<span class="badge {p["pressure"]}">{risk_zh(p["pressure"])}壓</span></h4>'
                    f'<p>僅餘 {p["available"]} 個車位 · 建議準備替代方案</p></div>',
                    unsafe_allow_html=True,
                )

    # 泊車統計
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("總停車場", city_status["parking"]["total_carparks"], "個", "cyan")
    with c2:
        metric_card("可用車位", city_status["parking"]["available_spaces_total"], "個", "green")
    with c3:
        metric_card("高壓停車場", city_status["parking"]["high_pressure_count"], "個", "red")
    with c4:
        metric_card("泊車成功率", str(clamp((1 - city_status["parking"]["high_pressure_count"] / max(city_status["parking"]["total_carparks"], 1)) * 100)), "%", "blue")

    stream_analysis(city_status, "AI 泊車策略", "生成泊車策略", "parking_ai")

# ═══════════════════════════════════════════
# 頁面 6：巴士與公共交通中心
# ═══════════════════════════════════════════
elif page == "🚌 巴士與公共交通中心":
    page_header("巴士與公共交通中心", "澳門巴士路線查詢、推薦路線與公共交通便利度分析")

    # 公共交通便利度
    c1, c2 = st.columns([1, 1.5])
    with c1:
        transit_score = 75 if city_status["parking"]["parking_pressure"] == "high" else 60
        st.plotly_chart(
            gauge(transit_score, "公共交通便利度", "#20B8CD"),
            use_container_width=True,
        )
    with c2:
        parking_pressure = city_status["parking"]["parking_pressure"]
        if parking_pressure == "high":
            advice_box(
                "🚌 目前泊車壓力較高，<b>強烈建議使用公共交通</b>。"
                f'可用空位僅 {city_status["parking"]["available_spaces_total"]} 個。',
                "公共交通建議",
            )
        else:
            advice_box(
                "🚌 公共交通是一個經濟且環保的選擇。"
                "澳門巴士網絡密集，大多數路線班次為 5-15 分鐘。",
                "公共交通建議",
            )

    # 巴士路線列表
    st.markdown('<div class="section-title">🚌 巴士路線列表</div>', unsafe_allow_html=True)

    bus_routes = bundle.get("bus_routes", BUS_ROUTES)
    route_cols = st.columns(4)
    for i, route in enumerate(bus_routes[:8]):
        with route_cols[i % 4]:
            st.markdown(f"""
            <div class="parking-card">
              <h4>🚌 路線 {route['route']}</h4>
              <p>{route['from']} → {route['to']}</p>
              <p style="font-size:0.7rem;">約 {route.get('stops', '--')} 站 · {route.get('frequency', '--')}</p>
            </div>
            """, unsafe_allow_html=True)

    st.caption("巴士路線資料來源：data.gov.mo 開放數據。目前為 Demo 示例路線。")

    # 泊車壓力高時自動推薦
    if city_status["parking"]["parking_pressure"] == "high":
        st.markdown('<div class="section-title">⚠️ 泊車壓力高 — 推薦替代巴士路線</div>', unsafe_allow_html=True)
        st.info("由於泊車壓力較高，建議考慮以下巴士路線取代自駕。請在 AI 出行決策頁面輸入起訖點獲取具體建議。")

    stream_analysis(city_status, "公共交通分析", "生成公共交通 AI 分析", "bus_ai")

# ═══════════════════════════════════════════
# 頁面 7：旅遊與人流分析
# ═══════════════════════════════════════════
elif page == "👥 旅遊與人流分析":
    page_header("旅遊與人流分析", "結合入境旅客與生活設施密度推估城市熱區與人流分佈")

    c1, c2 = st.columns([1, 1.3])
    with c1:
        st.plotly_chart(
            gauge(city_status["scores"]["tourism_pressure"], "旅遊人流壓力", "#EF5B67"),
            use_container_width=True,
        )
    with c2:
        st.plotly_chart(life_donut(city_status["life"]), use_container_width=True)

    # 避開人流建議
    hot_areas = city_status["tourism"]["hot_areas"]
    advice_box(
        f"熱門區域：{'、'.join(hot_areas)}。"
        f'旅遊熱度為「{risk_zh(city_status["tourism"]["visitor_heat"])}」，'
        f"建議避開午餐及傍晚尖峰。",
        "本地居民避開人流建議",
    )

    # 推薦時段
    st.markdown(
        '<div class="glass-panel"><b>⏰ 遊客推薦時段</b><br><br>'
        '大三巴／新馬路：建議上午 09:00 前到訪<br>'
        '官也街：建議避開 12:00–14:00<br>'
        '威尼斯人／路氹：傍晚人流增加，預留交通時間<br>'
        '關閘：出入境高峰為 08:00–09:30 及 17:30–19:00</div>',
        unsafe_allow_html=True,
    )

    # 地點分析
    st.markdown('<div class="section-title">📍 主要地點分析</div>', unsafe_allow_html=True)
    locations = [
        {"name": "大三巴牌坊", "area": "澳門半島", "peak": "10:00–16:00", "tip": "建議早上 9 點前到達"},
        {"name": "官也街", "area": "氹仔", "peak": "11:00–15:00", "tip": "飯點人多，下午較適合"},
        {"name": "威尼斯人", "area": "路氹", "peak": "14:00–20:00", "tip": "室內冷氣，全天候適合"},
        {"name": "新馬路", "area": "澳門半島", "peak": "11:00–17:00", "tip": "旅遊團集中，午後高峰"},
        {"name": "關閘", "area": "關閘", "peak": "08:00–09:30, 17:30–19:00", "tip": "避開通勤高峰"},
        {"name": "路氹城", "area": "路氹", "peak": "15:00–21:00", "tip": "娛樂場及購物中心集中"},
    ]
    loc_cols = st.columns(3)
    for i, loc in enumerate(locations):
        with loc_cols[i % 3]:
            st.markdown(f"""
            <div class="parking-card">
              <h4>{loc['name']}</h4>
              <p>{loc['area']} · 高峰：{loc['peak']}</p>
              <p style="color:#3478F6;">💡 {loc['tip']}</p>
            </div>
            """, unsafe_allow_html=True)

    stream_analysis(city_status, "旅遊與人流分析", "生成旅遊人流判斷", "tourism_ai")

# ═══════════════════════════════════════════
# 頁面 8：天氣與戶外風險
# ═══════════════════════════════════════════
elif page == "🌤️ 天氣與戶外風險":
    page_header("天氣與戶外風險", "當前天氣、步行舒適度、不同時段出行建議與戶外風險分析")

    weather = city_status["weather"]
    scores = city_status["scores"]

    # 天氣指標卡片
    w1, w2, w3, w4 = st.columns(4)
    with w1:
        metric_card("🌡️ 溫度", f"{weather['temperature']}°C", "當前氣溫", "red")
    with w2:
        metric_card("💧 濕度", f"{weather['humidity']}%", "相對濕度", "blue")
    with w3:
        metric_card("💨 風速", f"{weather['wind_speed']} km/h", "當前風速", "cyan")
    with w4:
        metric_card("🌤️ 天氣", weather["condition"], "天氣狀況", "green")

    c1, c2 = st.columns([1, 1.3])
    with c1:
        st.plotly_chart(
            gauge(scores["weather_score"], "天氣舒適分數", "#20B8CD"),
            use_container_width=True,
        )
    with c2:
        # 天氣風險評估
        w_risk = weather["weather_risk"]
        risk_details = {
            "low": "天氣狀況良好，適合各類戶外活動。",
            "medium": "天氣狀況一般，部分戶外活動需留意。",
            "high": "天氣狀況欠佳，建議減少戶外活動。",
        }
        advice_box(
            f'天氣風險級別：<b>{risk_zh(w_risk)}</b><br>'
            f'{risk_details.get(w_risk, "")}<br>'
            f'步行舒適度：{scores["travel_comfort"]}/100',
            "天氣總結",
        )

    # 時段建議
    st.markdown('<div class="section-title">⏰ 不同時段出行建議</div>', unsafe_allow_html=True)
    time_slots = [
        {"time": "早上 06:00–09:00", "advice": "溫度較低，適合晨運及上學", "risk": "low"},
        {"time": "上午 09:00–12:00", "advice": "適合戶外活動及旅遊", "risk": "low"},
        {"time": "中午 12:00–14:00", "advice": "溫度最高，建議避免長時間曝曬" if weather["temperature"] > 30 else "適合午餐及室內活動", "risk": "medium" if weather["temperature"] > 30 else "low"},
        {"time": "下午 14:00–17:00", "advice": "注意午後雷雨" if "雨" in weather["condition"] else "適合下午茶及室內景點", "risk": "medium" if "雨" in weather["condition"] else "low"},
        {"time": "傍晚 17:00–20:00", "advice": "溫度回落，適合晚餐及散步", "risk": "low"},
        {"time": "晚間 20:00–23:00", "advice": "夜間出行注意安全，濕度較高" if weather["humidity"] > 80 else "夜間出行宜穿薄外套", "risk": "medium" if weather["humidity"] > 80 else "low"},
    ]
    slot_cols = st.columns(3)
    for i, slot in enumerate(time_slots):
        with slot_cols[i % 3]:
            risk_emoji = {"low": "🟢", "medium": "🟠", "high": "🔴"}
            st.markdown(f"""
            <div class="event-card {slot['risk']}">
              <div class="event-icon">{risk_emoji[slot['risk']]}</div>
              <div>
                <b>{slot['time']}</b>
                <br><small style="color:#68758A;">{slot['advice']}</small>
              </div>
            </div>
            """, unsafe_allow_html=True)

    # 學生上學天氣提醒
    st.markdown('<div class="section-title">🎒 學生上學天氣提醒</div>', unsafe_allow_html=True)
    student = city_status.get("student", {})
    alerts = student.get("weather_alerts", [])
    if alerts:
        for alert in alerts:
            event_card(alert)
    else:
        st.success("天氣狀況良好，學生可按正常時間上學。")

    stream_analysis(city_status, "天氣與戶外風險分析", "生成天氣 AI 分析", "weather_ai")

# ═══════════════════════════════════════════
# 頁面 9：餐飲與生活推薦
# ═══════════════════════════════════════════
elif page == "🍽️ 餐飲與生活推薦":
    page_header("餐飲與生活推薦", "根據天氣、人流、泊車情況，智能推薦餐廳與休閒活動")

    recs = city_status.get("recommendations", {})

    # 一般建議
    if recs.get("general_tip"):
        advice_box(recs["general_tip"], "💡 今日推薦摘要")

    # 餐廳推薦
    if recs.get("restaurants"):
        st.markdown('<div class="section-title">🍜 餐廳推薦</div>', unsafe_allow_html=True)
        rest_cols = st.columns(3)
        for i, r in enumerate(recs["restaurants"]):
            with rest_cols[i % 3]:
                st.markdown(f"""
                <div class="parking-card">
                  <h4>{r['icon']} {r['name']}</h4>
                  <p>{r['area']} · {r['reason']}</p>
                  <p style="color:#3478F6;">💡 {r['tip']}</p>
                </div>
                """, unsafe_allow_html=True)

    # 景點推薦
    if recs.get("attractions"):
        st.markdown('<div class="section-title">📸 景點推薦</div>', unsafe_allow_html=True)
        attr_cols = st.columns(3)
        for i, a in enumerate(recs["attractions"]):
            with attr_cols[i % 3]:
                st.markdown(f"""
                <div class="parking-card">
                  <h4>{a['icon']} {a['name']}</h4>
                  <p>{a['area']} · {a['reason']}</p>
                  <p style="color:#3478F6;">💡 {a['tip']}</p>
                </div>
                """, unsafe_allow_html=True)

    # 活動推薦
    if recs.get("activities"):
        st.markdown('<div class="section-title">🎯 活動推薦</div>', unsafe_allow_html=True)
        act_cols = st.columns(3)
        for i, a in enumerate(recs["activities"]):
            with act_cols[i % 3]:
                st.markdown(f"""
                <div class="parking-card">
                  <h4>{a['icon']} {a['name']}</h4>
                  <p>{a['area']} · {a['reason']}</p>
                  <p style="color:#3478F6;">💡 {a['tip']}</p>
                </div>
                """, unsafe_allow_html=True)

    # 生活設施分佈
    st.markdown('<div class="section-title">📊 生活設施分佈</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(life_donut(city_status["life"]), use_container_width=True)
    with c2:
        st.markdown(f"""
        <div class="glass-panel">
          <b>🏙️ 澳門生活設施概覽</b><br><br>
          餐廳：{city_status['life']['restaurants_count']} 間<br>
          酒店：{city_status['life']['hotels_count']} 間<br>
          酒吧：{city_status['life']['bars_count']} 間<br><br>
          <small style="color:#68758A;">
          熱門區：官也街、新馬路、三盞燈<br>
          安靜區：筷子基、路環、氹仔舊城區
          </small>
        </div>
        """, unsafe_allow_html=True)

    stream_analysis(city_status, "餐飲與生活推薦分析", "生成餐飲推薦 AI 分析", "dining_ai")

# ═══════════════════════════════════════════
# 頁面 10：學生智慧出行
# ═══════════════════════════════════════════
elif page == "🎒 學生智慧出行":
    page_header("學生智慧出行", "專為澳門學生設計 — 上學路線、天氣提醒、巴士建議、考試提示")

    student = city_status.get("student", {})
    render_student_dashboard(student)

    # 學校周邊交通壓力地圖
    st.markdown('<div class="section-title">🗺️ 學校周邊交通壓力</div>', unsafe_allow_html=True)
    school_filters = {"parking": True, "school": True, "bus": True, "restaurant": False,
                      "hotel": False, "bar": False, "attraction": False, "hospital": False, "facility": False}
    render_map(city_status, 380, school_filters)

    stream_analysis(city_status, "學生智慧出行分析", "生成學生出行 AI 分析", "student_ai")

# ═══════════════════════════════════════════
# 頁面 11：城市異常與風險中心
# ═══════════════════════════════════════════
elif page == "⚠️ 城市異常與風險中心":
    page_header("城市異常與風險中心", "即時偵測天氣、泊車、人流、數據異常，生成風險摘要與建議行動")

    risks = city_status.get("risks", [])

    # 風險摘要橫幅
    render_risk_summary_banner(risks)

    # 風險列表
    col1, col2 = st.columns([1.2, 1])
    with col1:
        st.markdown('<div class="section-title">🚨 活躍風險事件</div>', unsafe_allow_html=True)
        render_risk_list(risks)

    with col2:
        st.markdown('<div class="section-title">📋 風險時間軸</div>', unsafe_allow_html=True)
        render_risk_timeline(risks)

    # 風險等級說明
    st.markdown('<div class="section-title">ℹ️ 風險等級說明</div>', unsafe_allow_html=True)
    level_cols = st.columns(4)
    levels = [
        ("🟢 正常", "所有指標在可接受範圍內", "#22B573"),
        ("🔵 提示", "部分指標需留意，不影響出行", "#3478F6"),
        ("🟠 注意", "部分區域壓力偏高，建議調整計劃", "#F59E42"),
        ("🔴 高風險", "多項指標超標，強烈建議調整出行", "#EF5B67"),
    ]
    for i, (title, desc, color) in enumerate(levels):
        with level_cols[i]:
            st.markdown(f"""
            <div style="background:rgba(255,255,255,0.8);border-left:3px solid {color};padding:10px 14px;
              border-radius:8px;margin:4px 0;">
              <b>{title}</b><br><small style="color:#68758A;">{desc}</small>
            </div>
            """, unsafe_allow_html=True)

    stream_analysis(city_status, "城市風險綜合分析", "生成風險 AI 分析", "risk_ai")

# ═══════════════════════════════════════════
# 頁面 12：今日澳門 AI 簡報
# ═══════════════════════════════════════════
elif page == "📋 今日澳門 AI 簡報":
    page_header("今日澳門 AI 簡報", "一鍵生成適合 60 秒播報的城市狀態摘要 — 由 DeepSeek 串流生成")

    render_metrics(city_status)

    # 簡報編輯台
    st.markdown(
        '<div class="glass-panel"><b>📋 簡報編輯台</b><br><br>'
        '輸出順序：天氣摘要 → 交通／泊車 → 旅遊人流 → 飲食生活 → 學生提醒 → 今日總結</div>',
        unsafe_allow_html=True,
    )

    # 五個重點標籤
    points = st.columns(5)
    focus_items = [
        ("🌧️", "驟雨備傘"),
        ("🚌", "熱門區公交分流"),
        ("🅿️", "泊車先查位"),
        ("🎒", "學生提早出門"),
        ("🚶", "優先公共交通"),
    ]
    for col, (emoji, text) in zip(points, focus_items):
        with col:
            st.markdown(
                f'<div class="parking-card" style="text-align:center;"><b>{emoji} {text}</b></div>',
                unsafe_allow_html=True,
            )

    # DeepSeek 串流輸出
    stream_analysis(
        city_status,
        "今日澳門 60 秒簡報",
        "🎙️ 生成今日澳門 60 秒簡報",
        "brief_ai",
    )

# ═══════════════════════════════════════════
# 頁面 13：城市數據實驗室
# ═══════════════════════════════════════════
elif page == "🔬 城市數據實驗室":
    page_header("城市數據實驗室", "查看評分計算、調整參數、匯出數據 — 展示 Python 數據分析能力")

    from components.export_panel import render_data_lab
    render_data_lab(city_status)

# ═══════════════════════════════════════════
# 頁面 14：資料來源與項目說明
# ═══════════════════════════════════════════
elif page == "📡 資料來源與項目說明":
    page_header("資料來源與項目說明", "透明展示 API、架構、容錯策略與資訊考查評分對應")

    a, b = st.columns([1, 1.3])
    with a:
        st.markdown('<div class="section-title">📡 API 運行狀態</div>', unsafe_allow_html=True)
        render_source_dashboard(city_status["meta"]["source_status"])

    with b:
        glass_card(
            "<b>外部 API</b> → Python Services → JSON／XML 清洗 → "
            "<b>city_status</b> 統一模型 → 規則評分引擎 → "
            "DeepSeek 串流分析 → Streamlit 指揮艙",
            "🏗️ Python 核心架構",
        )

        glass_card(
            "完整性 40%：14 頁、3+ 類 API、容錯、完整文檔<br>"
            "創新性 20%：城市大腦多源決策、學生模式、風險中心<br>"
            "可行性 20%：本地一鍵運行與完整 Demo fallback<br>"
            "先進性 20%：AI 串流、地圖多分類、多源資料融合",
            "📊 評分對應",
        )

        advice_box(
            "本項目由學生以 Python 自主整合資料、設計評分規則、"
            "構建城市狀態模型並設計 AI Prompt；AI 負責根據整理後資料生成解釋，"
            "不取代 Python 核心判斷。<br><br>"
            "所有數據來源均為公開 API（澳門政府數據開放平台、"
            "Google Maps Platform、DeepSeek API），Demo 數值為合理示例。",
            "📝 原創性說明",
        )

    # 技術細節
    st.markdown('<div class="section-title">🔧 技術細節</div>', unsafe_allow_html=True)
    tech_cols = st.columns(3)
    with tech_cols[0]:
        glass_card(
            "<b>DeepSeek 串流</b><br>使用 OpenAI 兼容 API，stream=True。<br>"
            "AI 只接收 Python 整理後的 summary JSON。<br>"
            "Prompt 禁止編造，缺失資料需明確說明。",
        )
    with tech_cols[1]:
        glass_card(
            "<b>Google Maps</b><br>Web Service API 由 Python services/ 處理。<br>"
            "JavaScript 只負責地圖顯示、Marker 與路線。<br>"
            "無 Key 時顯示離線城市雷達。",
        )
    with tech_cols[2]:
        glass_card(
            "<b>Demo Fallback</b><br>所有 API 失敗自動切換備用資料。<br>"
            "支援 timeout 10 秒、try/except 容錯。<br>"
            "頁面不會因 API 錯誤崩潰。",
        )

    # DeepSeek Prompt 說明
    with st.expander("🤖 DeepSeek AI Prompt 設計說明"):
        st.markdown("""
        **System Prompt**
        - 角色：澳門城市智慧分析助手
        - 限制：使用繁體中文、不編造數字、資料不足時明確說明
        - 輸出：一句話總結、城市狀態評級、出行／泊車／天氣／人流建議、最終行動建議

        **User Prompt**
        - 只包含 Python 整理後的 city_status summary JSON
        - 包含任務類型（如「今日澳門 60 秒簡報」）
        - 若 mode 為 demo，要求 AI 說明分析基於示例資料

        **串流機制**
        - `stream=True`，使用 `st.write_stream()` 或 `st.markdown()` 逐段顯示
        - 失敗時自動切換至 Python 本地規則分析（保留模擬串流效果）
        """)

    # 評分算法說明
    with st.expander("⚖️ 城市評分算法完整說明"):
        st.markdown("""
        | 指標 | 計算方式 | 權重 |
        |------|----------|------|
        | 天氣分 | 100 - (溫度-27)×5 - (濕度-70)×0.8 - 風速懲罰 - 降雨懲罰 | 25% |
        | 泊車分 | 可用車位／總車位 × 140（上限 100） | 20% |
        | 人流餘裕 | 100 - 旅遊壓力分 | 20% |
        | 交通分 | 基礎 62 + 短程加成 + 公交可用加分 | 20% |
        | 生活便利 | 45 + 餐廳數/30 + 酒店數/10 + 酒吧數/15 | 15% |
        """)

    # Google Maps 配置說明
    with st.expander("🗺️ Google Maps 配置說明"):
        st.markdown("""
        前往 [Google Maps Platform](https://developers.google.com/maps/)：
        1. 建立 Google Cloud 專案並啟用計費
        2. 啟用：Maps JavaScript API、Geocoding API、Directions API
        3. 建立 API Key 並填入 `.env` 的 `GOOGLE_MAPS_API_KEY`
        4. 可選：在 Google Cloud 建立自訂地圖樣式並填入 `GOOGLE_MAP_ID`

        Python services/google_maps_service.py 負責：
        - `geocode()`：地理編碼（地址 → 座標）
        - `reverse_geocode()`：逆地理編碼（座標 → 地址）
        - `plan_route()`：路線規劃（driving／walking／transit）
        - `parse_route()`：解析路線、解碼 polyline
        - `decode_polyline()`：Google 編碼 polyline → 座標列表
        """)
