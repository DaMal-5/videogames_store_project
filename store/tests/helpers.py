from decimal import Decimal

from django.contrib.auth import get_user_model

from catalog.models import Game


def make_user(username="alice"):
    return get_user_model().objects.create_user(
        username=username, email=f"{username}@example.com", password="pass12345"
    )


def make_game(title="Portal", price="10.00", is_active=True):
    return Game.objects.create(
        title=title,
        developer="Valve",
        description="demo",
        genre="Puzzle",
        release_year=2020,
        price=Decimal(price),
        is_active=is_active,
    )
