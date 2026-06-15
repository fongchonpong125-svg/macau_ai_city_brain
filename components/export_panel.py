"""數據匯出面板 — JSON/CSV 下載，參數調整，評分視覺化。"""
from __future__ import annotations

import streamlit as st

from services.export_service import export_analysis_csv, export_city_status_json
from utils.text_utils import clamp


def render_data_lab(city_status: dict) -> None:
    """城市數據實驗室 — 查看和調整數據。"""

    tab1, tab2, tab3, tab4 = st.tabs(["📊 city_status 檢視", "⚖️ 評分權重調整", "📥 數據匯出", "📈 歷史趨勢"])

    with tab1:
        st.markdown("### 當前 city_status 資料結構")
        st.json(city_status, expanded=False)

        st.markdown("### 評分計算過程")
        scores = city_status.get("scores", {})
        st.markdown(f"""
        | 步驟 | 計算方式 | 結果 |
        |------|----------|------|
        | 天氣分 | 100 - 高溫扣分 - 高濕扣分 - 降雨扣分 | **{scores.get('weather_score', '--')}** |
        | 泊車分 | 可用車位 / 總車位 × 140 (上限 100) | **{scores.get('parking_score', '--')}** |
        | 旅遊壓力 | 旅客數 / 120K × 75 + 酒店密度 | **{scores.get('tourism_pressure', '--')}** |
        | 生活便利 | 45 + 餐廳/30 + 酒店/10 + 酒吧/15 | **{scores.get('life_convenience', '--')}** |
        | 城市總分 | 天氣×0.25 + 泊車×0.2 + 人流餘裕×0.2 + 交通×0.2 + 生活×0.15 | **{scores.get('city_score', '--')}** |
        """)

    with tab2:
        st.markdown("### ⚖️ 調整評分權重")
        st.caption("拖動滑桿調整各項權重，即時查看對城市總分的影響。")

        default_weights = {"天氣": 25, "泊車": 20, "人流餘裕": 20, "交通": 20, "生活便利": 15}
        new_weights = {}
        cols = st.columns(5)
        for i, (name, default) in enumerate(default_weights.items()):
            with cols[i]:
                new_weights[name] = st.slider(
                    name, 0, 50, default, 1,
                    key=f"weight_{name}",
                    help=f"{name}在總分中的權重"
                )

        total = sum(new_weights.values())
        if total > 0:
            normalized = {k: v / total for k, v in new_weights.items()}
            new_score = clamp(
                scores.get("weather_score", 70) * normalized["天氣"]
                + scores.get("parking_score", 50) * normalized["泊車"]
                + (100 - scores.get("tourism_pressure", 40)) * normalized["人流餘裕"]
                + scores.get("transport_score", 65) * normalized["交通"]
                + scores.get("life_convenience", 60) * normalized["生活便利"]
            )

            st.markdown(f"""
            <div class="advice">
              <b>重新計算的城市總分：{new_score}/100</b>（原始分：{scores.get('city_score', '--')}）<br>
              調整後權重：天氣 {normalized['天氣']:.2f} · 泊車 {normalized['泊車']:.2f} ·
              人流餘裕 {normalized['人流餘裕']:.2f} · 交通 {normalized['交通']:.2f} · 生活便利 {normalized['生活便利']:.2f}
            </div>
            """, unsafe_allow_html=True)

    with tab3:
        st.markdown("### 📥 數據匯出")

        c1, c2 = st.columns(2)
        with c1:
            json_data = export_city_status_json(city_status)
            st.download_button(
                label="📦 下載 city_status JSON",
                data=json_data,
                file_name=f"macau_city_status_{city_status['meta']['last_updated'].replace(' ', '_').replace(':', '-')}.json",
                mime="application/json",
                use_container_width=True,
            )
            st.caption("完整的 city_status 資料結構（JSON 格式）")

        with c2:
            csv_data = export_analysis_csv(city_status)
            st.download_button(
                label="📊 下載分析報告 CSV",
                data=csv_data,
                file_name=f"macau_analysis_{city_status['meta']['last_updated'].replace(' ', '_').replace(':', '-')}.csv",
                mime="text/csv",
                use_container_width=True,
            )
            st.caption("關鍵指標分析報告（CSV 格式）")

        st.markdown("### 參數調整測試")
        st.caption("調整天氣、泊車、人流參數，觀察城市總分變化。")

        c1, c2, c3 = st.columns(3)
        with c1:
            test_temp = st.slider("🌡️ 測試溫度", 10, 40, 29, 1)
        with c2:
            test_visitors = st.slider("👥 測試旅客量", 0, 200000, 92400, 1000)
        with c3:
            test_parking_avail = st.slider("🅿️ 測試可用車位", 0, 2000, 500, 10)

        # 簡化版重算
        test_weather_score = clamp(100 - max(0, test_temp - 27) * 5)
        test_tourism = clamp(test_visitors / 120000 * 75)
        test_parking = clamp(test_parking_avail / 2000 * 140)
        test_city = clamp(test_weather_score * 0.25 + test_parking * 0.2 + (100 - test_tourism) * 0.2 + 65 * 0.2 + 60 * 0.15)

        st.markdown(f"""
        <div class="glass-panel">
          <b>參數調整結果</b><br>
          天氣分：{test_weather_score}｜泊車分：{test_parking}｜旅遊壓力：{test_tourism}<br>
          <b>模擬城市總分：{test_city}/100</b>
        </div>
        """, unsafe_allow_html=True)

    with tab4:
        st.markdown("### 📈 城市狀態歷史趨勢")
        st.caption("Demo 模式下顯示近 7 日示意數據。連接真實 API 後會累積真實歷史。")

        from components.charts import historical_line_chart
        st.plotly_chart(historical_line_chart([]), use_container_width=True)

        st.caption("💡 提示：接入真實 API 後，每日的 city_status 將自動存入 SQLite，此處可顯示真實歷史趨勢。")
