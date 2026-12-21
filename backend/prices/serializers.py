from rest_framework import serializers

class MarketPriceQuerySerializer(serializers.Serializer):
    """Validate filters and pagination before calling the upstream data source."""
    state = serializers.CharField(required=False, allow_blank=True, max_length=80)
    district = serializers.CharField(required=False, allow_blank=True, max_length=80)
    market = serializers.CharField(required=False, allow_blank=True, max_length=100)
    commodity = serializers.CharField(required=False, allow_blank=True, max_length=100)
    variety = serializers.CharField(required=False, allow_blank=True, max_length=100)
    grade = serializers.CharField(required=False, allow_blank=True, max_length=60)
    limit = serializers.IntegerField(required=False, min_value=1, max_value=100, default=30)
    offset = serializers.IntegerField(required=False, min_value=0, default=0)
