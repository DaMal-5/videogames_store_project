from django.conf import settings
from django.db import models

from catalog.models import Game


class Review(models.Model):
    """Обзор игры. У одного пользователя может быть только один обзор на игру."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reviews"
    )
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="reviews")
    body = models.TextField("текст обзора", max_length=2000)
    recommended = models.BooleanField("рекомендую эту игру", default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "обзор"
        verbose_name_plural = "обзоры"
        ordering = ["-created_at", "-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "game"], name="unique_review_user_game"
            ),
        ]

    def __str__(self):
        return f"{self.user} - {self.game}"

    @property
    def was_edited(self):
        return (self.updated_at - self.created_at).total_seconds() > 1
