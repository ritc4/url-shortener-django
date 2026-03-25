from django.http import Http404, HttpResponseRedirect
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from shortener.services import URLShortenerService
from .serializers import (
    URLCreateSerializer,
    URLInfoSerializer,
    URLStatsSerializer,
)


class BaseURLAPIView(APIView):
    service_class = URLShortenerService

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.url_service = self.service_class()


class ShortenView(BaseURLAPIView):
    def post(self, request, *args, **kwargs):
        serializer = URLCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        original_url = serializer.validated_data["original_url"]
        url_obj = self.url_service.create_short_url(original_url)

        output_serializer = URLInfoSerializer(url_obj)
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)


class RedirectView(BaseURLAPIView):
    def get(self, request, short_id: str, *args, **kwargs):
        url_obj = self.url_service.get_by_short_id(short_id)
        if url_obj is None:
            raise Http404("URL not found")

        updated_url = self.url_service.increment_clicks(url_obj)
        return HttpResponseRedirect(updated_url.original_url, status=307)


class StatsView(BaseURLAPIView):
    def get(self, request, short_id: str, *args, **kwargs):
        url_obj = self.url_service.get_by_short_id(short_id)
        if url_obj is None:
            raise Http404("URL not found")

        serializer = URLStatsSerializer(
            {"short_id": url_obj.short_id, "clicks": url_obj.clicks}
        )
        return Response(serializer.data, status=status.HTTP_200_OK)
