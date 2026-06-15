# 資料來源說明

## 澳門特區政府數據開放平台

網址：https://data.gov.mo/

用途：停車場車位資訊、停車場基本資料、巴士路線、實時天氣簡報、入境旅客、餐廳、酒店及酒吧資料。實際 API 地址須由數據集詳情頁複製到 `.env`，避免使用不存在的官方 URL。

## 高德開放平台

網址：https://lbs.amap.com/

用途：地理編碼、逆地理編碼、駕車 / 步行 / 公交路徑規劃、坐標轉換及 JS 互動地圖展示。

## Google Maps Platform

網址：https://developers.google.com/maps/

用途：目前主要地圖供應商。Python 後端使用 Geocoding API 與 Directions API，前端使用 Maps JavaScript API 顯示澳門地圖、Marker、資訊窗與路線。高德服務保留為備用接口。

## DeepSeek API

網址：https://api.deepseek.com/

用途：使用老師提供的 DeepSeek V4 Flash / Pro 模型，對整理後的 `city_status` 做繁體中文 AI 數據分析，並以串流形式輸出。

## 資料可信度與容錯

每個 API 返回 `success`、`fallback` 或 `failed` 狀態。API 錯誤不會令頁面崩潰；系統會顯示「資料暫時無法取得，已切換至備用資料」。Demo 數值只用於離線展示，不代表官方即時狀態。
