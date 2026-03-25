from django.db import models

class URL(models.Model):
    original_url = models.URLField(max_length=2048)
    short_id = models.CharField(max_length=16, unique=True, db_index=True)
    clicks = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["short_id"]),  # ускоряем поиск по short_id
        ]
        verbose_name = "Сокращённая ссылка"
        verbose_name_plural = "Сокращённые ссылки"

    def __str__(self):
        return f"{self.short_id} -> {self.original_url}"
