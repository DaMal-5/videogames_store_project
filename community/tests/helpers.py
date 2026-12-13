from decimal import Decimal

from django.contrib.auth import get_user_model

from catalog.models import Game
from community.models import Friendship, Review
from store.models import LibraryEntry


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


def give_game(user, game):
    """Выдаёт игру в библиотеку (как будто пользователь её купил)."""
    return LibraryEntry.objects.create(user=user, game=game)


def make_review(user, game, body="Отличная игра", recommended=True):
    return Review.objects.create(user=user, game=game, body=body, recommended=recommended)

def make_pair():
    """Два пользователя: сначала с меньшим ID, потом с большим."""
    first = make_user("alice")
    second = make_user("bob")
    return (first, second) if first.pk < second.pk else (second, first)


def make_friendship(requester, other, status=Friendship.PENDING):
    low, high = (requester, other) if requester.pk < other.pk else (other, requester)
    return Friendship.objects.create(
        user_low=low,
        user_high=high,
        requested_by=requester,
        status=status
    )