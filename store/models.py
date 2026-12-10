from decimal import Decimal

from django.conf import settings
from django.db import models

from catalog.models import Game


class LibraryEntry(models.Model):
    """Игра, которую пользователь уже купил."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="library_entries"
    )
    # PROTECT: игру с покупками нельзя удалить, её можно только снять с продажи (is_active)
    game = models.ForeignKey(Game, on_delete=models.PROTECT, related_name="library_entries")
    acquired_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "запись библиотеки"
        verbose_name_plural = "библиотека"
        ordering = ["-acquired_at", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["user", "game"], name="unique_library_user_game"),
        ]

    def __str__(self):
        return f"{self.user} - {self.game}"


class WishlistEntry(models.Model):
    """Игра в списке желаемого."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="wishlist_entries"
    )
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="wishlist_entries")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "запись желаемого"
        verbose_name_plural = "желаемое"
        ordering = ["-created_at", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["user", "game"], name="unique_wishlist_user_game"),
        ]

    def __str__(self):
        return f"{self.user} - {self.game}"


class Order(models.Model):
    """Учебный заказ (без оплаты)."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "заказ"
        verbose_name_plural = "заказы"
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Заказ №{self.pk}"

    @property
    def total_price(self):
        return sum((item.unit_price for item in self.items.all()), Decimal("0"))


class OrderItem(models.Model):
    """Позиция заказа. unit_price - цена на момент покупки, она не меняется."""

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    game = models.ForeignKey(Game, on_delete=models.PROTECT, related_name="order_items")
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = "позиция заказа"
        verbose_name_plural = "позиции заказов"
        constraints = [
            models.UniqueConstraint(fields=["order", "game"], name="unique_order_item_order_game"),
            models.CheckConstraint(
                condition=models.Q(unit_price__gte=0), name="order_item_unit_price_not_negative"
            ),
        ]

    def __str__(self):
        return f"{self.order} - {self.game}"
