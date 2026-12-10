from .models import LibraryEntry


def owns_game(user, game):
    """True, если игра есть в библиотеке пользователя. Гостю всегда False."""
    if user is None or not user.is_authenticated:
        return False
    return LibraryEntry.objects.filter(user=user, game=game).exists()
