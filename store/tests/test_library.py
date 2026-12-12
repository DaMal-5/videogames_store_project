from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from store.models import LibraryEntry, Order, OrderItem
from store.services import create_order

from .helpers import make_game, make_user


class LibraryAndOrdersTests(TestCase):
    def setUp(self):
        self.alice = make_user("alice")
        self.bob = make_user("bob")
        self.portal = make_game("Portal", "10.00")
        self.doom = make_game("Doom", "20.00")

    def test_guest_is_redirected_to_login(self):
        for name in ("store:library", "store:orders"):
            response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 302)
            self.assertIn("login", response["Location"])

    def test_library_shows_only_own_games(self):
        LibraryEntry.objects.create(user=self.alice, game=self.portal)
        LibraryEntry.objects.create(user=self.bob, game=self.doom)
        self.client.force_login(self.alice)
        response = self.client.get(reverse("store:library"))
        self.assertContains(response, "Portal")
        self.assertNotContains(response, "Doom")

    def test_orders_show_only_own_orders(self):
        own = create_order(self.alice, [self.portal])
        foreign = create_order(self.bob, [self.doom])
        self.client.force_login(self.alice)
        response = self.client.get(reverse("store:orders"))
        self.assertContains(response, reverse("store:order_detail", args=[own.id]))
        self.assertNotContains(response, reverse("store:order_detail", args=[foreign.id]))

    def test_own_order_detail_opens(self):
        order = create_order(self.alice, [self.portal, self.doom])
        self.client.force_login(self.alice)
        response = self.client.get(reverse("store:order_detail", args=[order.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Portal")
        self.assertContains(response, "Doom")

    def test_foreign_order_gives_404(self):
        order = create_order(self.bob, [self.doom])
        self.client.force_login(self.alice)
        response = self.client.get(reverse("store:order_detail", args=[order.id]))
        self.assertEqual(response.status_code, 404)

    def test_unknown_order_gives_404(self):
        self.client.force_login(self.alice)
        response = self.client.get(reverse("store:order_detail", args=[9999]))
        self.assertEqual(response.status_code, 404)

    def test_old_order_price_does_not_change(self):
        order = create_order(self.alice, [self.portal])
        self.portal.price = Decimal("99.00")
        self.portal.save()
        item = OrderItem.objects.get(order=order)
        self.assertEqual(item.unit_price, Decimal("10.00"))
        self.assertEqual(Order.objects.get(pk=order.pk).total_price, Decimal("10.00"))

    def test_checkout_redirects_to_order_page(self):
        self.client.force_login(self.alice)
        session = self.client.session
        session["cart_game_ids"] = [self.portal.id]
        session.save()
        response = self.client.post(reverse("store:checkout"))
        order = Order.objects.get(user=self.alice)
        self.assertRedirects(response, reverse("store:order_detail", args=[order.id]))

    def test_card_hides_buy_buttons_from_owner(self):
        LibraryEntry.objects.create(user=self.alice, game=self.portal)
        self.client.force_login(self.alice)
        response = self.client.get(reverse("catalog:detail", args=[self.portal.id]))
        self.assertTrue(response.context["is_owned"])
        self.assertContains(response, "Эта игра уже в вашей библиотеке.")
        self.assertNotContains(response, "Добавить в корзину")

    def test_card_shows_buy_button_to_non_owner(self):
        self.client.force_login(self.alice)
        response = self.client.get(reverse("catalog:detail", args=[self.portal.id]))
        self.assertFalse(response.context["is_owned"])
        self.assertContains(response, "Добавить в корзину")
