from decimal import Decimal
from unittest.mock import patch

from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse

from store.models import LibraryEntry, Order, OrderItem, WishlistEntry
from store.services import create_order

from .helpers import make_game, make_user


class CheckoutTests(TestCase):
    def setUp(self):
        self.user = make_user("alice")
        self.client.force_login(self.user)
        self.portal = make_game("Portal", "10.00")
        self.doom = make_game("Doom", "20.00")
        self.url = reverse("store:checkout")

    def fill_cart(self, *games):
        session = self.client.session
        session["cart_game_ids"] = [game.id for game in games]
        session.save()

    def test_guest_is_redirected_to_login(self):
        self.client.logout()
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertIn("login", response["Location"])

    def test_empty_cart_creates_no_order(self):
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Order.objects.count(), 0)

    def test_get_shows_confirmation(self):
        self.fill_cart(self.portal, self.doom)
        response = self.client.get(self.url)
        self.assertContains(response, "Подтвердить покупку")
        self.assertEqual(response.context["total"], Decimal("30.00"))

    def test_successful_purchase_of_two_games(self):
        WishlistEntry.objects.create(user=self.user, game=self.portal)
        self.fill_cart(self.portal, self.doom)
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Order.objects.filter(user=self.user).count(), 1)
        prices = {item.game_id: item.unit_price for item in OrderItem.objects.all()}
        self.assertEqual(prices, {self.portal.id: Decimal("10.00"), self.doom.id: Decimal("20.00")})
        self.assertEqual(LibraryEntry.objects.filter(user=self.user).count(), 2)
        self.assertEqual(WishlistEntry.objects.count(), 0)
        self.assertEqual(self.client.session["cart_game_ids"], [])

    def test_repeat_post_does_not_create_duplicates(self):
        self.fill_cart(self.portal, self.doom)
        self.client.post(self.url)
        self.client.post(self.url)
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(LibraryEntry.objects.count(), 2)

    def test_inactive_game_leaves_no_partial_order(self):
        self.fill_cart(self.portal, self.doom)
        self.doom.is_active = False
        self.doom.save()
        self.client.post(self.url)
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(LibraryEntry.objects.count(), 0)
        self.assertEqual(len(self.client.session["cart_game_ids"]), 2)

    def test_owned_game_leaves_no_partial_order(self):
        LibraryEntry.objects.create(user=self.user, game=self.portal)
        self.fill_cart(self.portal, self.doom)
        self.client.post(self.url)
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(LibraryEntry.objects.count(), 1)

    def test_service_rolls_back_on_conflict(self):
        LibraryEntry.objects.create(user=self.user, game=self.portal)
        with self.assertRaises(IntegrityError):
            create_order(self.user, [self.doom, self.portal])
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(OrderItem.objects.count(), 0)
        self.assertFalse(LibraryEntry.objects.filter(game=self.doom).exists())

    def test_view_handles_integrity_error(self):
        self.fill_cart(self.portal)
        with patch("store.views.create_order", side_effect=IntegrityError):
            response = self.client.post(self.url)
        self.assertRedirects(response, reverse("store:cart"))
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(self.client.session["cart_game_ids"], [self.portal.id])
