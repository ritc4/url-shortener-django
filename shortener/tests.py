from rest_framework.test import APITestCase
from rest_framework import status

from shortener.models import URL
from shortener.services import URLShortenerService


class ShortenerAPITests(APITestCase):
    def test_create_short_url(self):
        response = self.client.post(
            "/shorten/",
            {"original_url": "https://example.com"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("short_id", response.data)
        self.assertEqual(response.data["original_url"], "https://example.com")
        self.assertEqual(URL.objects.count(), 1)

    def test_redirect_increments_clicks(self):
        url_obj = URL.objects.create(
            original_url="https://example.com",
            short_id="AbCd1234",
        )

        response = self.client.get(f"/{url_obj.short_id}/")

        self.assertEqual(response.status_code, 307)
        self.assertEqual(response.url, url_obj.original_url)

        url_obj.refresh_from_db()
        self.assertEqual(url_obj.clicks, 1)


class URLShortenerServiceTests(APITestCase):
    def test_increment_clicks(self):
        service = URLShortenerService()
        url_obj = URL.objects.create(
            original_url="https://example.org",
            short_id="Stat1234",
            clicks=0,
        )

        service.increment_clicks(url_obj)

        self.assertEqual(url_obj.clicks, 1)
