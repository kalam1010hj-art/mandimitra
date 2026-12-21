from unittest.mock import patch
from django.test import SimpleTestCase, override_settings
from rest_framework.test import APIRequestFactory
from .views import MarketPricesView
from .services import fetch_market_records, MarketDataError

class MarketPricesApiTests(SimpleTestCase):
    def setUp(self):
        self.factory = APIRequestFactory()

    @override_settings(DATA_GOV_API_KEY="")
    def test_missing_key_returns_clear_service_error(self):
        request = self.factory.get("/api/prices/")
        response = MarketPricesView.as_view()(request)
        self.assertEqual(response.status_code, 503)
        self.assertIn("API key is not configured", response.data["error"])

    def test_invalid_limit_is_rejected(self):
        request = self.factory.get("/api/prices/?limit=500")
        response = MarketPricesView.as_view()(request)
        self.assertEqual(response.status_code, 400)

    @override_settings(DATA_GOV_API_KEY="test-key")
    @patch("prices.services.requests.get")
    def test_success_returns_upstream_records_and_provenance(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {
            "records": [{"state": "Telangana", "commodity": "Paddy", "modal_price": "2200"}],
            "total": "1", "count": "1"
        }
        mock_get.return_value.raise_for_status.return_value = None
        request = self.factory.get("/api/prices/?state=Telangana")
        response = MarketPricesView.as_view()(request)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["records"][0]["commodity"], "Paddy")
        self.assertEqual(response.data["source"], "data.gov.in · AGMARKNET")
        self.assertIn("filters[state.keyword]", mock_get.call_args.kwargs["params"])

    @override_settings(DATA_GOV_API_KEY="test-key")
    @patch("prices.services.requests.get")
    def test_upstream_failure_is_not_hidden_as_empty_data(self, mock_get):
        mock_get.side_effect = __import__("requests").RequestException()
        with self.assertRaises(MarketDataError):
            fetch_market_records()
