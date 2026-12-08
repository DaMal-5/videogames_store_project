from decimal import Decimal
from django.test import TestCase
from django.urls import reverse
from catalog.models import Game

def make_game(title="Portal", is_active=True, price="19.99"):
    return Game.objects.create(
        title=title,
        developer="Valve",
        description="Головоломка с порталами",
        genre="Puzzle",
        release_year=2007,
        price=Decimal(price),
        is_active=is_active,
    )

class GameListTests(TestCase):
    def test_guest_sees_only_active_games(self):
        make_game("Portal")
        make_game("Hidden Game", is_active=False)
        response = self.client.get(reverse("catalog:list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Portal")
        self.assertNotContains(response, "Hidden Game")

    def test_empty_catalog_shows_message(self):
        response = self.client.get(reverse("catalog:list"))
        self.assertContains(response, "В каталоге пока нет игр.")

class GameDetailTests(TestCase):
    def test_detail_shows_fields(self):
        game = make_game()
        response = self.client.get(reverse("catalog:detail", args=[game.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Portal")
        self.assertContains(response, "Valve")
        self.assertContains(response, "Puzzle")
        self.assertContains(response, "2007")
        self.assertContains(response, "Головоломка с порталами")

    def test_free_game_shows_label(self):
        game = make_game("Free Game", price="0")
        response = self.client.get(reverse("catalog:detail", args=[game.id]))
        self.assertContains(response, "Бесплатно")

    def test_unknown_id_returns_404(self):
        response = self.client.get(reverse("catalog:detail", args=[9999]))
        self.assertEqual(response.status_code, 404)

    def test_inactive_game_returns_404(self):
        game = make_game(is_active=False)
        response = self.client.get(reverse("catalog:detail", args=[game.id]))
        self.assertEqual(response.status_code, 404)