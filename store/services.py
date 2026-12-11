from .models import LibraryEntry, WishlistEntry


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
