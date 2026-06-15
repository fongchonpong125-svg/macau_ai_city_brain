"""離線展示資料。數值為合理示例，不代表官方即時狀態。
提供完整的 Demo 數據驅動所有 14 個頁面。
"""
from __future__ import annotations

from datetime import datetime

PARKING = [
    {"name": "華士古達嘉馬花園停車場", "district": "澳門半島", "lng": 113.5511, "lat": 22.1972, "total": 430, "available": 186},
    {"name": "栢港停車場", "district": "新馬路", "lng": 113.5391, "lat": 22.1932, "total": 320, "available": 42},
    {"name": "望德樓停車場", "district": "氹仔", "lng": 113.5584, "lat": 22.1597, "total": 260, "available": 98},
    {"name": "氹仔中央公園停車場", "district": "氹仔", "lng": 113.5570, "lat": 22.1580, "total": 900, "available": 388},
    {"name": "威尼斯人公眾停車場", "district": "路氹", "lng": 113.5617, "lat": 22.1484, "total": 1200, "available": 164},
    {"name": "青茂口岸停車場", "district": "青洲", "lng": 113.5358, "lat": 22.2094, "total": 510, "available": 273},
    {"name": "亞馬喇前地停車場", "district": "澳門半島", "lng": 113.5492, "lat": 22.1872, "total": 680, "available": 55},
    {"name": "栢蕙停車場", "district": "澳門半島", "lng": 113.5525, "lat": 22.1938, "total": 400, "available": 217},
    {"name": "關閘廣場停車場", "district": "關閘", "lng": 113.5505, "lat": 22.2124, "total": 800, "available": 312},
    {"name": "媽閣交通樞紐停車場", "district": "媽閣", "lng": 113.5310, "lat": 22.1845, "total": 350, "available": 145},
]

LIFE_POIS = [
    {"name": "官也街美食區", "type": "餐廳", "lng": 113.5566, "lat": 22.1536, "note": "餐飲密度高，飯點人流較多"},
    {"name": "新馬路餐飲區", "type": "餐廳", "lng": 113.5408, "lat": 22.1933, "note": "旅遊區餐飲選擇多"},
    {"name": "三盞燈美食區", "type": "餐廳", "lng": 113.5480, "lat": 22.2001, "note": "東南亞美食集中地"},
    {"name": "澳門威尼斯人", "type": "酒店", "lng": 113.5617, "lat": 22.1484, "note": "大型綜合旅遊區"},
    {"name": "澳門銀河", "type": "酒店", "lng": 113.5555, "lat": 22.1497, "note": "酒店與餐飲設施集中"},
    {"name": "澳門葡京人", "type": "酒店", "lng": 113.5452, "lat": 22.1894, "note": "澳門半島地標酒店"},
    {"name": "澳門半島夜生活區", "type": "酒吧", "lng": 113.5532, "lat": 22.1884, "note": "夜間出行注意交通安排"},
    {"name": "路氹夜生活區", "type": "酒吧", "lng": 113.5651, "lat": 22.1457, "note": "夜間人流較集中"},
    {"name": "澳門旅遊塔", "type": "景點", "lng": 113.5371, "lat": 22.1803, "note": "地標景點，觀光餐飲"},
    {"name": "大三巴牌坊", "type": "景點", "lng": 113.5411, "lat": 22.1978, "note": "澳門歷史城區核心"},
    {"name": "澳門科學館", "type": "公共設施", "lng": 113.5510, "lat": 22.1864, "note": "親子科普教育場所"},
    {"name": "塔石體育館", "type": "公共設施", "lng": 113.5475, "lat": 22.2009, "note": "大型體育活動場地"},
    {"name": "仁伯爵綜合醫院", "type": "醫院", "lng": 113.5485, "lat": 22.1942, "note": "政府綜合醫院（山頂醫院）"},
    {"name": "鏡湖醫院", "type": "醫院", "lng": 113.5423, "lat": 22.1998, "note": "私家非牟利醫院"},
]

BUS_ROUTES = [
    {"route": "33", "from": "筷子基", "to": "柯維納馬路", "stops": 18, "frequency": "6-10 分鐘"},
    {"route": "22", "from": "祐漢", "to": "柯維納馬路", "stops": 22, "frequency": "8-12 分鐘"},
    {"route": "MT4", "from": "關閘", "to": "氹仔客運碼頭", "stops": 15, "frequency": "8-15 分鐘"},
    {"route": "25B", "from": "關閘", "to": "橫琴澳方口岸", "stops": 20, "frequency": "6-12 分鐘"},
    {"route": "26A", "from": "筷子基", "to": "黑沙海灘", "stops": 35, "frequency": "8-15 分鐘"},
    {"route": "AP1", "from": "關閘", "to": "澳門機場", "stops": 12, "frequency": "10-20 分鐘"},
    {"route": "8", "from": "工業園街", "to": "回力", "stops": 16, "frequency": "8-12 分鐘"},
    {"route": "11", "from": "媽閣", "to": "氹仔", "stops": 14, "frequency": "10-15 分鐘"},
]

HOT_AREAS = ["大三巴", "官也街", "新馬路", "路氹城", "關閘", "議事亭前地"]

HOSPITALS = [
    {"name": "仁伯爵綜合醫院（山頂醫院）", "lng": 113.5485, "lat": 22.1942, "type": "醫院"},
    {"name": "鏡湖醫院", "lng": 113.5423, "lat": 22.1998, "type": "醫院"},
    {"name": "科大醫院", "lng": 113.5690, "lat": 22.1539, "type": "醫院"},
]

SCHOOLS = [
    {"name": "培華中學", "lng": 113.5656, "lat": 22.1606, "type": "學校"},
    {"name": "澳門大學", "lng": 113.5519, "lat": 22.1320, "type": "學校"},
    {"name": "理工大學", "lng": 113.5485, "lat": 22.1935, "type": "學校"},
]


def fallback_bundle() -> dict:
    """返回一組可直接驅動全部 14 個頁面的離線資料。"""
    return {
        "meta": {
            "mode": "demo",
            "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "data_sources": ["Demo fallback", "本地規則引擎"],
        },
        "weather": {
            "temperature": 29,
            "humidity": 82,
            "wind_speed": 15,
            "condition": "多雲，間中有驟雨",
        },
        "parking_items": PARKING,
        "bus_routes": BUS_ROUTES,
        "tourism": {
            "visitor_count": 92400,
            "hot_areas": HOT_AREAS,
        },
        "life_items": LIFE_POIS,
        "life_counts": {
            "restaurants_count": 846,
            "hotels_count": 142,
            "bars_count": 91,
        },
        "hospitals": HOSPITALS,
        "schools": SCHOOLS,
    }
