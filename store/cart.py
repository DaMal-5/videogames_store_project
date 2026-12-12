from decimal import Decimal

from catalog.models import Game

from .models import LibraryEntry

CART_KEY = "cart_game_ids"


def get_cart_ids(session):
    """Список ID игр в корзине (в сессии хранятся только ID, без цен)."""
    return list(session.get(CART_KEY, []))


def add_to_cart(session, game_id):
    """Добавляет игру. Возвращает False, если она уже была в корзине."""
    ids = get_cart_ids(session)
    if game_id in ids:
        return False
    ids.append(game_id)
    session[CART_KEY] = ids  # запись обратно сохраняет изменение в сессии
    return True


def remove_from_cart(session, game_id):
    ids = [item for item in get_cart_ids(session) if item != game_id]
    session[CART_KEY] = ids


def clear_cart(session):
    session[CART_KEY] = []


def build_cart_lines(user, ids):
    """Собирает строки корзины заново из БД: цены берутся из Game, а не из сессии."""
    games = Game.objects.in_bulk(ids)
    owned_ids = set()
    if user.is_authenticated and ids:
        owned_ids = set(
            LibraryEntry.objects.filter(user=user, game_id__in=ids).values_list("game_id", flat=True)
        )
    lines = []
    for game_id in ids:
        game = games.get(game_id)
        problem = ""
        if game is None or not game.is_active:
            problem = "Игра недоступна для покупки."
        elif game_id in owned_ids:
            problem = "Игра уже есть в вашей библиотеке."
        lines.append({"game_id": game_id, "game": game, "problem": problem})
    return lines


def cart_total(lines):
    """Сумма только по тем строкам, которые можно купить."""
    return sum((line["game"].price for line in lines if not line["problem"]), Decimal("0"))
