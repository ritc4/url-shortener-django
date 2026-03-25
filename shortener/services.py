# shortener/services.py

import random
import string

from .models import URL


class URLShortenerService:
    def __init__(self):
        self.chars = string.ascii_letters + string.digits

    def generate_short_id(self, length=8):
        return "".join(random.choice(self.chars) for _ in range(length))

    def create_short_url(self, original_url):
        short_id = self.generate_short_id()
        # простая защита от совпадения
        while URL.objects.filter(short_id=short_id).exists():
            short_id = self.generate_short_id()

        return URL.objects.create(
            original_url=original_url,
            short_id=short_id,
        )

    def get_by_short_id(self, short_id):
        try:
            return URL.objects.get(short_id=short_id)
        except URL.DoesNotExist:
            return None

    def increment_clicks(self, url_obj):
        url_obj.clicks += 1
        url_obj.save()
        return url_obj
