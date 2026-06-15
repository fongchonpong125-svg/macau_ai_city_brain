"""JSON/XML 與政府資料通用解析工具。"""
from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from typing import Any


def parse_payload(text: str, data_type: str = "json") -> Any:
    if data_type.lower() == "xml":
        return _element_to_dict(ET.fromstring(text))
    return json.loads(text)


def _element_to_dict(element: ET.Element) -> dict:
    children = list(element)
    if not children:
        return {element.tag: element.text}
    result: dict[str, Any] = {}
    for child in children:
        value = _element_to_dict(child)
        key, content = next(iter(value.items()))
        if key in result:
            if not isinstance(result[key], list):
                result[key] = [result[key]]
            result[key].append(content)
        else:
            result[key] = content
    return {element.tag: result}


def find_records(payload: Any) -> list[dict]:
    """從常見 API 包裝結構中找出第一個字典列表。"""
    if isinstance(payload, list) and all(isinstance(x, dict) for x in payload):
        return payload
    if isinstance(payload, dict):
        for value in payload.values():
            records = find_records(value)
            if records:
                return records
    return []
