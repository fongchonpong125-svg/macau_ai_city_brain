"""Google Maps JavaScript API 地圖 — Python 處理數據，JS 負責顯示。
支援淺色主題、分類篩選、離線雷達 fallback。
"""
from __future__ import annotations

import json

import streamlit.components.v1 as components

from config import (
    AMAP_JS_KEY,
    AMAP_SECURITY_CODE,
    GOOGLE_MAPS_API_KEY,
    GOOGLE_MAP_ID,
    MACAU_CENTER,
    MAP_PROVIDER,
)


def render_map(city_status: dict, height: int = 610, active_filters: dict | None = None) -> None:
    """渲染互動城市地圖。active_filters 控制顯示哪些類型的 Marker。"""
    if active_filters is None:
        active_filters = {}

    # 收集所有 POI 數據
    # Demo 資料不應在地圖上冒充準確地點；只有 Live 資料才顯示城市 POI。
    live_points = city_status.get("meta", {}).get("mode") == "live"
    parking_data = city_status["parking"]["items"] if live_points and active_filters.get("parking", True) else []
    life_pois = city_status["life"].get("nearby_pois", []) if live_points else []

    # 按類型分類 POI
    restaurants = [p for p in life_pois if p["type"] == "餐廳"] if active_filters.get("restaurant", True) else []
    hotels = [p for p in life_pois if p["type"] == "酒店"] if active_filters.get("hotel", True) else []
    bars = [p for p in life_pois if p["type"] == "酒吧"] if active_filters.get("bar", False) else []
    attractions = [p for p in life_pois if p["type"] == "景點"] if active_filters.get("attraction", True) else []
    hospitals = [p for p in life_pois if p["type"] == "醫院"] if active_filters.get("hospital", True) else []
    facilities = [p for p in life_pois if p["type"] == "公共設施"] if active_filters.get("facility", False) else []

    # 學校數據
    from utils.fallback_data import SCHOOLS
    schools = SCHOOLS if live_points and active_filters.get("school", True) else []

    # 路線數據
    route_confirmed = city_status["transport"].get("location_confirmed", False)
    route_path = city_status["transport"].get("route_path", []) if route_confirmed else []
    origin = city_status["transport"].get("origin_location")
    destination = city_status["transport"].get("destination_location")
    origin_poi = city_status["transport"].get("origin_poi")
    destination_poi = city_status["transport"].get("destination_poi")

    data = json.dumps({
        "parking": parking_data,
        "restaurants": restaurants, "hotels": hotels, "bars": bars,
        "attractions": attractions, "hospitals": hospitals,
        "facilities": facilities, "schools": schools,
        "route": route_path, "origin": origin, "destination": destination,
        "originPoi": origin_poi, "destinationPoi": destination_poi,
    }, ensure_ascii=False)

    if MAP_PROVIDER == "amap" and AMAP_JS_KEY:
        _render_amap(data, height)
        return

    key = GOOGLE_MAPS_API_KEY
    map_id = GOOGLE_MAP_ID
    center_lat = MACAU_CENTER[1]
    center_lng = MACAU_CENTER[0]

    has_key = bool(key)

    if has_key:
        script_tag = (
            f'<script async src="https://maps.googleapis.com/maps/api/js?'
            f'key={key}&callback=initMap&language=zh-TW&region=MO"></script>'
        )
    else:
        script_tag = ""

    html = f"""
    <div id="map-shell" style="position:relative;border-radius:20px;overflow:hidden;
        border:1px solid rgba(55,80,120,0.12);box-shadow:0 1px 3px rgba(0,0,0,0.04),0 4px 16px rgba(55,80,120,0.06);
        background:#E8EDF4;">
      <div id="map" style="width:100%;height:{height}px;opacity:{'1' if has_key else '0.75'};"></div>
      {'<div class="radar-pulse"></div>' if not has_key else ''}
      <div style="position:absolute;top:16px;left:18px;z-index:4;padding:8px 14px;border-radius:12px;
        background:rgba(255,255,255,0.9);backdrop-filter:blur(12px);font-size:12px;
        border:1px solid rgba(55,80,120,0.1);color:#68758A;">
        {'🟢 Google Maps 在線' if has_key else '🟠 離線城市雷達'}
      </div>
    </div>
    <style>
    *{{box-sizing:border-box}}body{{margin:0;font-family:'Noto Sans TC',sans-serif}}
    .radar-pulse{{position:absolute;left:50%;top:48%;width:260px;height:260px;
      transform:translate(-50%,-50%);border:1px solid rgba(52,120,246,.2);border-radius:50%;
      pointer-events:none;box-shadow:0 0 70px rgba(52,120,246,.08);}}
    .pulse-dot{{width:17px;height:17px;border-radius:50%;border:2px solid white;
      box-shadow:0 0 0 7px rgba(52,120,246,.12),0 0 22px currentColor;}}
    .gm-info{{color:#172033;min-width:180px;line-height:1.65;font-family:'Noto Sans TC',sans-serif;}}
    .gm-info b{{font-size:14px;}}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/animejs@3.2.2/lib/anime.min.js"></script>
    <script>
    const D={data};
    const center={{lat:{center_lat},lng:{center_lng}}};
    const colors={{low:'#22B573',medium:'#F59E42',high:'#EF5B67',
      restaurant:'#F59E42',hotel:'#8267E8',bar:'#EF5B67',
      attraction:'#8267E8',hospital:'#EF5B67',facility:'#20B8CD',school:'#20B8CD'}};

    function pin(color){{return {{path:google.maps.SymbolPath.CIRCLE,
      scale:9,fillColor:color,fillOpacity:1,strokeColor:'#fff',strokeWeight:2}}}};

    function initMap(){{
      const map=new google.maps.Map(document.getElementById('map'),{{
        zoom:12.5,center:center,mapId:'{map_id}',disableDefaultUI:true,
        zoomControl:true,styles:{json.dumps(_light_styles())}
      }});
      const bounds=new google.maps.LatLngBounds();

      function addMarker(position,title,color,note){{
        const m=new google.maps.Marker({{position,map,icon:pin(color),title}});
        bounds.extend(position);
        const info=new google.maps.InfoWindow({{content:
          '<div class="gm-info"><b>'+title+'</b><br>'+note+'</div>'}});
        m.addListener('click',()=>info.open({{anchor:m,map}}));
      }}

      D.parking.forEach(p=>{{
        addMarker({{lat:p.lat,lng:p.lng}},p.name,colors[p.pressure],
          '空位：'+p.available+' / '+p.total+'<br>泊車壓力：'+p.pressure);
      }});
      D.restaurants.forEach(p=>{{
        addMarker({{lat:p.lat,lng:p.lng}},p.name,colors.restaurant,
          p.type+'<br>'+p.note);
      }});
      D.hotels.forEach(p=>{{
        addMarker({{lat:p.lat,lng:p.lng}},p.name,colors.hotel,
          p.type+'<br>'+p.note);
      }});
      D.bars.forEach(p=>{{
        addMarker({{lat:p.lat,lng:p.lng}},p.name,colors.bar,
          p.type+'<br>'+p.note);
      }});
      D.attractions.forEach(p=>{{
        addMarker({{lat:p.lat,lng:p.lng}},p.name,colors.attraction,
          p.type+'<br>'+p.note);
      }});
      D.hospitals.forEach(p=>{{
        addMarker({{lat:p.lat,lng:p.lng}},p.name,colors.hospital,
          p.type);
      }});
      D.schools.forEach(p=>{{
        addMarker({{lat:p.lat,lng:p.lng}},p.name,colors.school,
          p.type);
      }});
      D.facilities.forEach(p=>{{
        addMarker({{lat:p.lat,lng:p.lng}},p.name,colors.facility,
          p.type+'<br>'+p.note);
      }});

      if(D.route.length){{
        const path=D.route.map(p=>({{lat:p[1],lng:p[0]}}));
        new google.maps.Polyline({{path,map,strokeColor:'#3478F6',
          strokeOpacity:.85,strokeWeight:6}});
        path.forEach(p=>bounds.extend(p));
        if(D.origin)addMarker({{lat:D.origin[1],lng:D.origin[0]}},
          '起點','#3478F6','出發地點');
        if(D.destination)addMarker({{lat:D.destination[1],lng:D.destination[0]}},
          '終點','#EF5B67','目的地');
        map.fitBounds(bounds,55);
      }}
    }}

    if(!{str(has_key).lower()}){{
      const shell=document.getElementById('map-shell');
      D.parking.forEach((p,i)=>{{
        const dot=document.createElement('div');
        dot.className='pulse-dot';
        dot.style.cssText='position:absolute;left:'+(18+(i*11)%68)+'%;top:'+
          (20+(i*17)%60)+'%;color:'+colors[p.pressure]+';background:currentColor';
        dot.title=p.name;
        shell.appendChild(dot);
      }});
      anime({{targets:'.radar-pulse',scale:[.6,1],opacity:[0,1],
        duration:1400,easing:'easeOutExpo'}});
    }}
    </script>{script_tag}"""
    components.html(html, height=height + 10)


def _render_amap(data: str, height: int) -> None:
    """使用高德 JS API 顯示澳門城市 Marker 與 Python 計算後的路線。"""
    html = f"""
    <div id="map-shell" style="position:relative;border-radius:20px;overflow:hidden;
      border:1px solid rgba(55,80,120,.12);box-shadow:0 4px 16px rgba(55,80,120,.06);background:#E8EDF4;">
      <div id="map" style="width:100%;height:{height}px;"></div>
      <div style="position:absolute;top:16px;left:18px;z-index:4;padding:8px 14px;border-radius:12px;
        background:rgba(255,255,255,.92);font-size:12px;color:#68758A;">🟢 高德地圖在線</div>
    </div>
    <style>*{{box-sizing:border-box}}body{{margin:0;font-family:'Noto Sans TC',sans-serif}}
    .amap-info-content{{border-radius:12px!important;color:#172033;line-height:1.6}}</style>
    <script>window._AMapSecurityConfig={{securityJsCode:'{AMAP_SECURITY_CODE}'}};</script>
    <script src="https://webapi.amap.com/maps?v=2.0&key={AMAP_JS_KEY}"></script>
    <script>
    const D={data};
    const colors={{low:'#22B573',medium:'#F59E42',high:'#EF5B67',
      restaurant:'#F59E42',hotel:'#8267E8',bar:'#EF5B67',attraction:'#8267E8',
      hospital:'#EF5B67',facility:'#20B8CD',school:'#20B8CD'}};
    const map=new AMap.Map('map',{{zoom:12.5,center:{json.dumps(MACAU_CENTER)},mapStyle:'amap://styles/light'}});
    function marker(p,color,note){{
      const dot=`<div style="width:18px;height:18px;border-radius:50%;background:${{color}};
        border:2px solid white;box-shadow:0 2px 12px ${{color}}88"></div>`;
      const m=new AMap.Marker({{position:[p.lng,p.lat],content:dot,title:p.name}});
      m.on('click',()=>new AMap.InfoWindow({{content:`<b>${{p.name}}</b><br>${{note}}`}}).open(map,m.getPosition()));
      map.add(m);
    }}
    D.parking.forEach(p=>marker(p,colors[p.pressure],`空位：${{p.available}} / ${{p.total}}<br>泊車壓力：${{p.pressure}}`));
    D.restaurants.forEach(p=>marker(p,colors.restaurant,p.note||p.type));
    D.hotels.forEach(p=>marker(p,colors.hotel,p.note||p.type));
    D.bars.forEach(p=>marker(p,colors.bar,p.note||p.type));
    D.attractions.forEach(p=>marker(p,colors.attraction,p.note||p.type));
    D.hospitals.forEach(p=>marker(p,colors.hospital,p.type));
    D.facilities.forEach(p=>marker(p,colors.facility,p.note||p.type));
    D.schools.forEach(p=>marker(p,colors.school,p.type));
    if(D.route.length){{
      const line=new AMap.Polyline({{path:D.route,strokeColor:'#3478F6',strokeWeight:6,showDir:true}});
      map.add(line);
      if(D.origin)marker({{name:(D.originPoi&&D.originPoi.name)||'起點',lng:D.origin[0],lat:D.origin[1]}},'#3478F6',(D.originPoi&&D.originPoi.address)||'已確認起點');
      if(D.destination)marker({{name:(D.destinationPoi&&D.destinationPoi.name)||'終點',lng:D.destination[0],lat:D.destination[1]}},'#EF5B67',(D.destinationPoi&&D.destinationPoi.address)||'已確認目的地');
      map.setFitView(null,false,[55,55,55,55]);
    }}
    </script>"""
    components.html(html, height=height + 10)


def _light_styles() -> list[dict]:
    """Google Maps 淺色城市平台樣式。"""
    return [
        {"elementType": "geometry", "stylers": [{"color": "#F0F4F8"}]},
        {"elementType": "labels.text.stroke", "stylers": [{"color": "#F0F4F8"}]},
        {"elementType": "labels.text.fill", "stylers": [{"color": "#68758A"}]},
        {"featureType": "road", "elementType": "geometry", "stylers": [{"color": "#FFFFFF"}]},
        {"featureType": "road", "elementType": "geometry.stroke", "stylers": [{"color": "#E0E6ED"}]},
        {"featureType": "water", "elementType": "geometry", "stylers": [{"color": "#E4EEFA"}]},
        {"featureType": "poi", "elementType": "labels", "stylers": [{"visibility": "off"}]},
        {"featureType": "transit", "elementType": "geometry", "stylers": [{"color": "#E8EDF4"}]},
        {"featureType": "landscape", "elementType": "geometry", "stylers": [{"color": "#F5F8FC"}]},
        {"featureType": "administrative", "elementType": "geometry.stroke", "stylers": [{"color": "#D0D8E2"}]},
    ]
