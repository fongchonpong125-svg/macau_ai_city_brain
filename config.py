"""集中管理環境變量、API 地址與應用常量。"""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

APP_NAME = "Macau AI City Brain"
APP_SUBTITLE = "澳門 AI 城市綜合分析指揮艙"
APP_MODE = os.getenv("APP_MODE", "demo").lower()
CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "300"))
REQUEST_TIMEOUT = 10

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-v4-flash")

AMAP_WEB_SERVICE_KEY = os.getenv("AMAP_WEB_SERVICE_KEY", "")
AMAP_JS_KEY = os.getenv("AMAP_JS_KEY", "")
AMAP_SECURITY_CODE = os.getenv("AMAP_SECURITY_CODE", "")

GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "")
GOOGLE_MAP_ID = os.getenv("GOOGLE_MAP_ID", "")
MAP_PROVIDER = os.getenv("MAP_PROVIDER", "google").lower()

GOOGLE_MAPS_ENDPOINTS = {
    "geocode": "https://maps.googleapis.com/maps/api/geocode/json",
    "directions": "https://maps.googleapis.com/maps/api/directions/json",
}

AMAP_ENDPOINTS = {
    "geocode": "https://restapi.amap.com/v3/geocode/geo",
    "regeo": "https://restapi.amap.com/v3/geocode/regeo",
    "place_text": "https://restapi.amap.com/v3/place/text",
    "driving": "https://restapi.amap.com/v3/direction/driving",
    "walking": "https://restapi.amap.com/v3/direction/walking",
    "transit": "https://restapi.amap.com/v3/direction/transit/integrated",
    "convert": "https://restapi.amap.com/v3/assistant/coordinate/convert",
}

# 請到 data.gov.mo 對應數據集詳情頁複製 API 調用地址後填入 .env。
DATA_GOV_ENDPOINTS = {
    "parking_spaces": os.getenv("DATA_GOV_PARKING_SPACES_URL", ""),
    "parking_info": os.getenv("DATA_GOV_PARKING_INFO_URL", ""),
    "bus_routes": os.getenv("DATA_GOV_BUS_ROUTES_URL", ""),
    "weather": os.getenv("DATA_GOV_WEATHER_URL", ""),
    "visitors": os.getenv("DATA_GOV_VISITORS_URL", ""),
    "restaurants": os.getenv("DATA_GOV_RESTAURANTS_URL", ""),
    "hotels": os.getenv("DATA_GOV_HOTELS_URL", ""),
    "bars": os.getenv("DATA_GOV_BARS_URL", ""),
}

# 可直接存取的澳門政府官方公開頁面。data.gov.mo 的數據集 API URL
# 仍可在 .env 覆蓋；未配置時，服務層會使用以下官方來源。
SMG_REALTIME_WEATHER_URL = os.getenv(
    "SMG_REALTIME_WEATHER_URL",
    "https://www.smg.gov.mo/webdiss/c_actualweather_xml.php",
)
DSAT_CARPARK_INFO_URL = os.getenv(
    "DSAT_CARPARK_INFO_URL",
    "https://www.dsat.gov.mo/dsat/carpark_info2.aspx",
)

MACAU_CENTER = [113.5439, 22.1987]
DEFAULT_ORIGIN = "培華中學"
DEFAULT_DESTINATION = "官也街"
