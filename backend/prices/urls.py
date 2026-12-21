from django.urls import path
from .views import HealthView, MarketPricesView

urlpatterns = [
    path("health/", HealthView.as_view(), name="api-health"),
    path("prices/", MarketPricesView.as_view(), name="market-prices"),
]
