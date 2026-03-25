from django.urls import path
from .views import ShortenView, RedirectView, StatsView

app_name = "api"

urlpatterns = [
    path("shorten/", ShortenView.as_view(), name="shorten"),  # ✅ Первым
    path("stats/<str:short_id>/", StatsView.as_view(), name="stats"),  # ✅ Вторым
    path("<str:short_id>/", RedirectView.as_view(), name="redirect"),  # ✅ Последним
]