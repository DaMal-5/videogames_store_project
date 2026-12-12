from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from store.models import LibraryEntry

from .helpers import make_game, make_user


class CartTests(TestCase):
    def setUp(self):
        self.portal = make_game("Portal", "10.00")
        self.doom = make_game("Doom", "15.50")
        self.cart_url = reverse("store:cart")

    def add(self, game):
        return self.client.post(reverse("store:cart_add", args=[game.id]))

    def cart_ids(self):
        return self.client.session.get("cart_game_ids", [])

    def test_empty_cart(self):
        response = self.client.get(self.cart_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Корзина пуста.")

    def test_two_games_and_total(self):
        self.add(self.portal)
        self.add(self.doom)
        response = self.client.get(self.cart_url)
        self.assertContains(response, "Portal")
        self.assertContains(response, "Doom")
        self.assertEqual(response.context["total"], Decimal("25.50"))

    def test_session_stores_only_ids(self):
        self.add(self.portal)
        self.assertEqual(self.cart_ids(), [self.portal.id])

    def test_repeat_add_does_not_duplicate(self):
        self.add(self.portal)
        self.add(self.portal)
        self.assertEqual(self.cart_ids(), [self.portal.id])

    def test_remove_game(self):
        self.add(self.portal)
        self.add(self.doom)
        self.client.post(reverse("store:cart_remove", args=[self.portal.id]))
        self.assertEqual(self.cart_ids(), [self.doom.id])

    def test_remove_unknown_id_does_not_crash(self):
        response = self.client.post(reverse("store:cart_remove", args=[9999]))
        self.assertEqual(response.status_code, 302)

    def test_inactive_game_cannot_be_added(self):
        hidden = make_game("Hidden", is_active=False)
        self.assertEqual(self.add(hidden).status_code, 404)
        self.assertEqual(self.cart_ids(), [])

    def test_game_removed_from_sale_shows_warning(self):
        self.add(self.portal)
        self.add(self.doom)
        self.doom.is_active = False
        self.doom.save()
        response = self.client.get(self.cart_url)
        self.assertContains(response, "Игра недоступна для покупки.")
        self.assertTrue(response.context["has_problems"])
        self.assertEqual(response.context["total"], Decimal("10.00"))

    def test_owned_game_cannot_be_added(self):
        user = make_user("alice")
        LibraryEntry.objects.create(user=user, game=self.portal)
        self.client.force_login(user)
        self.add(self.portal)
        self.assertEqual(self.cart_ids(), [])

    def test_game_bought_later_shows_warning(self):
        user = make_user("alice")
        self.client.force_login(user)
        self.add(self.portal)
        LibraryEntry.objects.create(user=user, game=self.portal)
        response = self.client.get(self.cart_url)
        self.assertContains(response, "Игра уже есть в вашей библиотеке.")
        self.assertTrue(response.context["has_problems"])

    def test_get_is_not_allowed_for_add(self):
        response = self.client.get(reverse("store:cart_add", args=[self.portal.id]))
        self.assertEqual(response.status_code, 405)
