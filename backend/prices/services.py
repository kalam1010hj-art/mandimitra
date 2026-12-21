import requests
from django.conf import settings

RESOURCE_ID = "9ef84268-d588-465a-a308-a864a43d0070"
API_URL = f"https://api.data.gov.in/resource/{RESOURCE_ID}"
FIELDS = "state,district,market,commodity,variety,grade,arrival_date,min_price,max_price,modal_price"

class MarketDataError(Exception):
    """Raised when the upstream government market-data service cannot be used."""

def fetch_market_records(filters=None, limit=20, offset=0):
    """Fetch genuine mandi records from the Government of India's OGD API."""
    if not settings.DATA_GOV_API_KEY:
        raise MarketDataError("Government data API key is not configured. Add DATA_GOV_API_KEY to backend/.env.")

    params = {
        "api-key": settings.DATA_GOV_API_KEY,
        "format": "json",
        "limit": limit,
        "offset": offset,
        "fields": FIELDS,
    }
    # The OGD resource exposes state as a keyword field; the API expects state.keyword.
    filter_map = {
        "state": "state.keyword",
        "district": "district",
        "market": "market",
        "commodity": "commodity",
        "variety": "variety",
        "grade": "grade",
    }
    for key, value in (filters or {}).items():
        if value:
            params[f"filters[{filter_map[key]}]"] = value

    try:
        response = requests.get(API_URL, params=params, timeout=(5, 20))
        response.raise_for_status()
        payload = response.json()
    except requests.Timeout as exc:
        raise MarketDataError("The government market-data service timed out. Please try again.") from exc
    except requests.RequestException as exc:
        raise MarketDataError("Unable to reach the government market-data service right now.") from exc
    except ValueError as exc:
        raise MarketDataError("The government service returned an unreadable response.") from exc

    if not isinstance(payload, dict) or "records" not in payload:
        message = payload.get("message") if isinstance(payload, dict) else None
        raise MarketDataError(message or "The government service did not return market records.")

    return {
        "records": payload.get("records") or [],
        "total": int(payload.get("total") or 0),
        "count": int(payload.get("count") or 0),
        "source": "data.gov.in · AGMARKNET",
        "resource_id": RESOURCE_ID,
    }
