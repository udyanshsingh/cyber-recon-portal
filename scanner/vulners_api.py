# scanner/vulners_api.py
import os
import requests
from typing import List, Dict

_VULNERS_CACHE: Dict[str, List[Dict]] = {}

def get_vulners_api_key() -> str:
    return os.getenv("VULNERS_API_KEY", "").strip()

def _query_vulners_raw(query: str, limit: int = 5) -> Dict:
    """
    Returns a dict:
      { "ok": True, "json": {...} }
    or { "ok": False, "error": "text", "http_status": 403/.. }
    """
    api_key = get_vulners_api_key()
    if not api_key:
        return {"ok": False, "error": "VULNERS_API_KEY not set", "http_status": None}

    url = "https://vulners.com/api/v3/search/lucene/"
    params = {"query": query, "size": limit, "apiKey": api_key}
    try:
        resp = requests.get(url, params=params, timeout=8)
        if resp.status_code == 403:
            return {"ok": False, "error": "Forbidden (invalid or unauthorized API key)", "http_status": 403}
        resp.raise_for_status()
        return {"ok": True, "json": resp.json()}
    except requests.exceptions.HTTPError as e:
        return {"ok": False, "error": f"HTTPError: {e}", "http_status": getattr(e.response, "status_code", None)}
    except Exception as e:
        return {"ok": False, "error": str(e), "http_status": None}

def parse_vulners_response(resp_json: Dict, limit: int = 5) -> List[Dict]:
    out = []
    if not isinstance(resp_json, dict):
        return out
    data = resp_json.get("data", {}) or {}
    hits = data.get("search") or []
    for h in hits[:limit]:
        vid = h.get("id") or h.get("_id") or h.get("href") or ""
        title = h.get("title") or h.get("summary") or vid
        href = h.get("href") or ""
        out.append({"id": vid, "title": title, "href": href})
    return out

def get_vulns_for_query(query: str, limit: int = 5) -> Dict:
    """
    Returns:
      {"ok": True, "items": [...], "cached": False}
      or {"ok": False, "error": "...", "http_status": 403/.., "cached": False}
    """
    q = (query or "").strip().lower()
    if not q:
        return {"ok": False, "error": "empty query", "http_status": None, "cached": False}

    cache_key = f"{q}::{limit}"
    if cache_key in _VULNERS_CACHE:
        return {"ok": True, "items": _VULNERS_CACHE[cache_key], "cached": True}

    raw = _query_vulners_raw(query, limit=limit)
    if not raw.get("ok"):
        return {"ok": False, "error": raw.get("error"), "http_status": raw.get("http_status"), "cached": False}

    items = parse_vulners_response(raw["json"], limit=limit)
    _VULNERS_CACHE[cache_key] = items
    return {"ok": True, "items": items, "cached": False}
