from rest_framework import serializers
from shortener.models import URL


class URLCreateSerializer(serializers.Serializer):
    original_url = serializers.URLField(max_length=2048)


class URLInfoSerializer(serializers.ModelSerializer):
    class Meta:
        model = URL
        fields = ["short_id", "original_url"]


class URLStatsSerializer(serializers.Serializer):
    short_id = serializers.CharField(max_length=16)
    clicks = serializers.IntegerField(min_value=0)
