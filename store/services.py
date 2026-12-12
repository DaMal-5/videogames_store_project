from django.db import transaction

from .models import LibraryEntry, Order, OrderItem, WishlistEntry


def owns_game(user, game):
    """True, если игра есть в библиотеке пользователя. Гостю всегда False."""
    if user is None or not user.is_authenticated:
        return False
    return LibraryEntry.objects.filter(user=user, game=game).exists()


def in_wishlist(user, game):
    """True, если игра в списке желаемого пользователя. Гостю всегда False."""
    if user is None or not user.is_authenticated:
        return False
    return WishlistEntry.objects.filter(user=user, game=game).exists()


def create_order(user, games):
    """Создаёт заказ, позиции и записи библиотеки в одной транзакции.

    Если что-то не получилось (например, игра уже куплена), будет выброшен
    IntegrityError и ничего не сохранится. Ловить ошибку нужно снаружи
    (во view), уже после выхода из transaction.atomic().
    """
    with transaction.atomic():
        order = Order.objects.create(user=user)
        for game in games:
            OrderItem.objects.create(order=order, game=game, unit_price=game.price)
            LibraryEntry.objects.create(user=user, game=game)
        WishlistEntry.objects.filter(user=user, game__in=games).delete()
    return order
