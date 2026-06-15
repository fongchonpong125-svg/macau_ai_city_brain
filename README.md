# Macau AI City Brain（v2.0 完整版）

## 項目背景

「澳門 AI 城市綜合分析指揮艙」是高二資訊科技考查作品。本專案以 **Python 為核心運行內核**，整合澳門政府開放數據、Google Maps 及 DeepSeek AI，構建一個包含 **14 個頁面**的城市智慧決策平台。

## 作品目標與功能

- 將天氣、泊車、巴士、旅客、餐廳、酒店、酒吧、景點、醫院、學校、路線資料整合為統一 `city_status` 資料結構。
- 以可解釋規則計算城市總分、出行舒適度、泊車壓力、旅遊熱度、天氣風險、生活便利度等指標。
- 提供 14 個 Streamlit 指揮艙頁面（城市總覽、即時地圖、AI 出行、多交通比較、泊車雷達、巴士中心、旅遊人流、天氣風險、餐飲推薦、學生出行、風險中心、AI 簡報、數據實驗室、資料來源）。
- 使用 DeepSeek `stream=True` 生成繁體中文城市分析。
- 所有 API 失敗時自動切換 Demo fallback，頁面不會崩潰。
- 支援手機、平板、電腦響應式顯示。

## 技術架構

```text
data.gov.mo / Google Maps Platform / DeepSeek API
          ↓
Python services（請求、容錯、JSON/XML 清洗）
          ↓
city_status 統一資料模型 + scoring_service 規則評分
          ↓
student_service / risk_service / transport_service / recommendation_service
          ↓
DeepSeek 串流分析 + Streamlit / Plotly / Google Maps JavaScript API
```

### Python 核心服務層

| 服務檔案 | 功能 |
|---------|------|
| `services/city_data_service.py` | 統一數據收集與路線整合 |
| `services/scoring_service.py` | 城市評分演算法（天氣/泊車/人流/交通/生活） |
| `services/transport_service.py` | 6 種交通方式多維度對比（駕車/步行/巴士/的士/輕軌/共享） |
| `services/student_service.py` | 學生專屬出行建議（上學/放學/考試/天氣） |
| `services/risk_service.py` | 城市風險偵測、分類與建議行動 |
| `services/recommendation_service.py` | 情境化餐廳/景點/活動推薦 |
| `services/export_service.py` | JSON/CSV 數據匯出 |
| `services/deepseek_service.py` | DeepSeek 串流 AI 分析與本地規則 fallback |
| `services/google_maps_service.py` | Google Maps Web Service（Geocoding / Directions） |
| `services/data_gov_service.py` | 澳門政府開放數據通用存取層 |

## 14 個指揮艙頁面

| # | 頁面 | 功能摘要 |
|---|------|---------|
| 1 | 🏠 城市總覽 | KPI 指標、雷達圖、城市事件、API 狀態 |
| 2 | 🗺️ 實時城市地圖 | Google Maps 多分類 Marker、路線、離線雷達 |
| 3 | 🚗 AI 出行決策 | 起訖點輸入、多參數調整、DeepSeek 串流 |
| 4 | 🚦 多交通方式比較 | 6 種交通方式對比圖表與推薦 |
| 5 | 🅿️ AI 泊車雷達 | Top 5 推薦、壓力分級、地圖同步 |
| 6 | 🚌 巴士與公共交通中心 | 路線列表、公交便利度、高壓自動推薦 |
| 7 | 👥 旅遊與人流分析 | 旅遊壓力、熱區分析、時段推薦 |
| 8 | 🌤️ 天氣與戶外風險 | 溫度/濕度/風速、時段建議、學生提醒 |
| 9 | 🍽️ 餐飲與生活推薦 | 天氣感知餐廳/景點/活動推薦 |
| 10 | 🎒 學生智慧出行 | 上學路線、天氣提醒、考試提示、家長泊車 |
| 11 | ⚠️ 城市異常與風險中心 | 風險偵測、級別分類、時間軸、行動建議 |
| 12 | 📋 今日澳門 AI 簡報 | 60 秒城市簡報（DeepSeek 串流） |
| 13 | 🔬 城市數據實驗室 | 數據檢視、權重調整、JSON/CSV 匯出 |
| 14 | 📡 資料來源與項目說明 | API 狀態、架構圖、評分對應、原創聲明 |

## 安裝與運行

需要 Python 3.10+：

```powershell
cd macau_ai_city_brain
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
streamlit run app.py
```

瀏覽器打開 `http://localhost:8501`。

## `.env` 配置

- `DEEPSEEK_API_KEY`：DeepSeek API Key。
- `DEEPSEEK_MODEL`：`deepseek-v4-flash` 或 `deepseek-v4-pro`。
- `GOOGLE_MAPS_API_KEY`：主要地圖 Key，供 Python Geocoding / Directions 與 JavaScript 地圖使用。
- `GOOGLE_MAP_ID`：可選，用於 Google Cloud 自訂地圖樣式。
- `AMAP_WEB_SERVICE_KEY`／`AMAP_JS_KEY`／`AMAP_SECURITY_CODE`：高德地圖備援。
- `MAP_PROVIDER=amap`：使用高德作為主要路線與地圖供應商。澳門常用地點先由 Python 精確坐標詞典定位，再交給高德 Web Service 計算真實路線，避免澳门地名被模糊解析成同一中心點。
- `APP_MODE=demo`：適合現場離線展示。
- `DATA_GOV_*_URL`：澳門政府開放數據 API 地址。

**切勿把 `.env` 上傳或交給其他人。本項目已用 `.gitignore` 排除。**

## Demo 與 Live 模式

- Demo 模式使用 `utils/fallback_data.py`，14 個頁面全部可用。畫面標示「Demo 模式」。
- Live 模式呼叫已配置的 API；API 失敗時自動切換備用資料。
- 沒有 Google Maps Key 時，地圖顯示離線城市雷達（動畫效果）。
- 沒有 DeepSeek Key 時，AI 分析自動切換至 Python 本地規則分析（保留模擬串流）。

## DeepSeek 串流輸出

`services/deepseek_service.py` 使用 OpenAI 兼容的 `/chat/completions` API 與 `stream=True`。AI 只接收 Python 整理後的 summary JSON，不直接接觸原始 API 數據。Prompt 禁止編造數字，資料不足時明確說明。若 Key 或網絡不可用，自動使用本地規則分析並保留模擬串流效果。

## Google Maps 配置

到 [Google Maps Platform](https://developers.google.com/maps/) 建立項目並啟用：
- Maps JavaScript API
- Geocoding API
- Directions API

把 Key 填入 `GOOGLE_MAPS_API_KEY`。所有 API 請求由 Python `services/google_maps_service.py` 完成，JavaScript 只負責地圖顯示、Marker、信息窗與路線繪製。

## 高德準確導航流程

當 `MAP_PROVIDER=amap` 時，系統不會直接猜測使用者輸入地點的坐標：

1. Python 分析並清理使用者輸入文字。
2. 使用高德 POI 關鍵字搜索 API 取得官方候選地點。
3. 頁面顯示 POI 名稱、地址、POI ID 與相關度，讓使用者確認。
4. 確認後才把高德 POI ID 與坐標交給駕車／步行路線 API。
5. 地圖只顯示已確認路線；Demo 停車場與生活設施不會冒充真實地圖點。

AI 負責分析候選與路線建議，但不自行編造坐標。準確坐標與導航路線以高德 API 回傳結果為準。

## data.gov.mo 配置

到 [澳門特區政府數據開放平台](https://data.gov.mo/) 搜尋數據集，複製 API 調用地址到 `.env`。

## 手機響應式設計

- 手機端自動隱藏側邊欄，顯示底部導航列
- KPI 卡片改為兩列佈局
- 圖表自動縮放
- 地圖高度調整為 380px
- 表單欄位單列顯示
- 按鈕全寬
- 不出現橫向滾動條

## 評分算法

| 指標 | 計算方式 | 權重 |
|------|----------|------|
| 天氣分 | 100 - 高溫扣分 - 高濕扣分 - 降雨扣分 | 25% |
| 泊車分 | 可用車位／總車位 × 140 | 20% |
| 人流餘裕 | 100 - 旅遊壓力 | 20% |
| 交通分 | 基礎 62 + 短程加成 | 20% |
| 生活便利 | 45 + 餐廳/30 + 酒店/10 + 酒吧/15 | 15% |

## 原創性聲明

本項目由學生以 Python 自主整合資料、設計評分規則、構建城市狀態模型並設計 AI Prompt。AI 負責根據整理後資料生成解釋，不取代 Python 核心判斷。所有數據來源均為公開 API，引用資料在資料來源頁說明。

## 展示建議

1. 先以 Demo 模式完整展示 14 個頁面
2. 重點展示：城市總覽大屏、即時地圖多分類、路線輸入、DeepSeek 串流、學生模式、風險中心
3. 展示手機響應式效果
4. 展示數據實驗室的參數調整與匯出功能
5. 詳細流程見 `demo_script.md`
