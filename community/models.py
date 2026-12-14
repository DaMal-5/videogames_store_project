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
class Friendship(models.Model):
    """Связь двух пользователей. Пара хранится один раз: user_low.id < user_high.id."""

    PENDING = "pending"
    ACCEPTED = "accepted"
    STATUS_CHOICES = [
        (PENDING, "Ожидает ответа"),
        (ACCEPTED, "Друзья"),
    ]

    user_low = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="friendships_as_low"
    )
    user_high = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="friendships_as_high"
    )
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sent_friend_requests"
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "дружба"
        verbose_name_plural = "дружба"
        ordering = ["-created_at", "-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["user_low", "user_high"],
                name="unique_friendship_pair"
            ),
            models.CheckConstraint(
                condition=models.Q(user_low__lt=models.F("user_high")),
                name="friendship_low_id_less_than_high_id",
            ),
            models.CheckConstraint(
                condition=models.Q(requested_by=models.F("user_low"))
                | models.Q(requested_by=models.F("user_high")),
                name="friendship_requested_by_in_pair",
            ),
            models.CheckConstraint(
                condition=models.Q(status__in=["pending", "accepted"]),
                name="friendship_status_is_valid",
            ),
        ]

    def __str__(self):
        return f"{self.user_low} - {self.user_high} ({self.status})"

    def other_user(self, user):
        """Второй участник пары (не тот, кого передали)."""
        if self.user_low_id == user.pk:
            return self.user_high
        return self.user_low