import hashlib
import json
import time

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from django.conf import settings
from django.core.cache import cache

RESOURCE_ID = "9ef84268-d588-465a-a308-a864a43d0070"
API_URL = f"https://api.data.gov.in/resource/{RESOURCE_ID}"
FIELDS = "state,district,market,commodity,variety,grade,arrival_date,min_price,max_price,modal_price"
CACHE_TTL = 300
STALE_CACHE_TTL = 21600


class MarketDataError(Exception):
    """Raised when the upstream government market-data service cannot be used."""


def _build_session():
    """Create an HTTP session with limited retries for temporary upstream failures."""
    retry = Retry(
        total=2,
        connect=2,
        read=2,
        status=2,
        backoff_factor=1,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset(["GET"]),
        respect_retry_after_header=True,
    )
    session = requests.Session()
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


def fetch_market_records(filters=None, limit=20, offset=0):
    """Fetch official mandi records, cache successful results, and fall back to recent cached data."""
    if not settings.DATA_GOV_API_KEY:
        raise MarketDataError("Government data API key is not configured on the backend.")

    filters = filters or {}
    normalized_filters = {key: value for key, value in filters.items() if value}
    cache_payload = {
        "filters": normalized_filters,
        "limit": limit,
        "offset": offset,
    }
    cache_digest = hashlib.sha256(
        json.dumps(cache_payload, sort_keys=True).encode("utf-8")
    ).hexdigest()
    cache_key = f"mandimitra:prices:{cache_digest}"
    stale_cache_key = f"{cache_key}:stale"

    cached_data = cache.get(cache_key)
    if cached_data is not None:
        return {**cached_data, "cached": True, "stale": False}

    params = {
        "api-key": settings.DATA_GOV_API_KEY,
        "format": "json",
        "limit": limit,
        "offset": offset,
        "fields": FIELDS,
    }
    filter_map = {
        "state": "state.keyword",
        "district": "district",
        "market": "market",
        "commodity": "commodity",
        "variety": "variety",
        "grade": "grade",
    }
    for key, value in normalized_filters.items():
        if key in filter_map:
            params[f"filters[{filter_map[key]}]"] = value

    try:
        with _build_session() as session:
            response = session.get(API_URL, params=params, timeout=(8, 45))
            response.raise_for_status()
            payload = response.json()
    except requests.Timeout as exc:
        stale_data = cache.get(stale_cache_key)
        if stale_data is not None:
            return {**stale_data, "cached": True, "stale": True}
        raise MarketDataError("The government market-data service timed out. Please try again shortly.") from exc
    except requests.RequestException as exc:
        stale_data = cache.get(stale_cache_key)
        if stale_data is not None:
            return {**stale_data, "cached": True, "stale": True}
        raise MarketDataError("The government market-data service is temporarily unreachable. Please try again shortly.") from exc
    except ValueError as exc:
        stale_data = cache.get(stale_cache_key)
        if stale_data is not None:
            return {**stale_data, "cached": True, "stale": True}
        raise MarketDataError("The government service returned an unreadable response.") from exc

    if not isinstance(payload, dict) or "records" not in payload:
        message = payload.get("message") if isinstance(payload, dict) else None
        stale_data = cache.get(stale_cache_key)
        if stale_data is not None:
            return {**stale_data, "cached": True, "stale": True}
        raise MarketDataError(message or "The government service did not return market records.")

    data = {
        "records": payload.get("records") or [],
        "total": int(payload.get("total") or 0),
        "count": int(payload.get("count") or 0),
        "source": "data.gov.in · AGMARKNET",
        "resource_id": RESOURCE_ID,
        "cached": False,
        "stale": False,
    }
    cache.set(cache_key, data, CACHE_TTL)
    cache.set(stale_cache_key, data, STALE_CACHE_TTL)
    return data
