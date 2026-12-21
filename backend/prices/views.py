from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status
from .serializers import MarketPriceQuerySerializer
from .services import fetch_market_records, MarketDataError

class HealthView(APIView):
    """Expose a lightweight health endpoint for deployment checks."""
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        return Response({"status": "ok", "service": "MandiMitra API"})

class MarketPricesView(APIView):
    """Return validated, filtered mandi prices from the official OGD resource."""
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        serializer = MarketPriceQuerySerializer(data=request.query_params)
        if not serializer.is_valid():
            return Response({"error": "Invalid query parameters.", "details": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        values = serializer.validated_data
        filters = {key: values.get(key, "") for key in ("state", "district", "market", "commodity", "variety", "grade")}
        try:
            data = fetch_market_records(filters, values["limit"], values["offset"])
        except MarketDataError as exc:
            return Response({"error": str(exc), "source": "data.gov.in"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        return Response({
            **data,
            "filters": {key: value for key, value in filters.items() if value},
            "limit": values["limit"],
            "offset": values["offset"],
        })
