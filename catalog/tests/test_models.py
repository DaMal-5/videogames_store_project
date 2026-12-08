from decimal import Decimal
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from catalog.models import Game

def new_game(price):
    return Game(title="Game", developer="Dev", genre="RPG",
                release_year=2020, price=Decimal(price))

class GameTests(TestCase):
    def test_minus_price_fails_clean(self):
        with self.assertRaises(ValidationError):
            new_game("-1").full_clean()

    def test_minus_price_fails_in_db(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            new_game("-1").save()

    def test_zero_price_ok(self):
        g = new_game("0")
        g.full_clean()
        g.save()
        self.assertTrue(g.is_active)