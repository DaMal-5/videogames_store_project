from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from store.models import LibraryEntry, Order, OrderItem
from store.services import owns_game

from .helpers import make_game, make_user


class PurchaseFlowTests(TestCase):
    def test_path_from_cart_to_library_and_history(self):
        user = make_user("alice")
        self.client.force_login(user)
        paid = make_game("Paid Game", "10.00")
        free = make_game("Free Game", "0.00")

        for game in (paid, free):
            self.client.post(reverse("store:cart_add", args=[game.id]))
        cart = self.client.get(reverse("store:cart"))
        self.assertEqual(cart.context["total"], Decimal("10.00"))

        confirm = self.client.get(reverse("store:checkout"))
        self.assertContains(confirm, "Подтвердить покупку")

        response = self.client.post(reverse("store:checkout"), follow=True)
        self.assertEqual(response.status_code, 200)

        order = Order.objects.get(user=user)
        self.assertEqual(OrderItem.objects.filter(order=order).count(), 2)
        self.assertEqual(LibraryEntry.objects.filter(user=user).count(), 2)
        self.assertTrue(owns_game(user, paid))
        self.assertTrue(owns_game(user, free))

        library = self.client.get(reverse("store:library"))
        self.assertContains(library, "Paid Game")
        self.assertContains(library, "Free Game")

        orders = self.client.get(reverse("store:orders"))
        self.assertContains(orders, reverse("store:order_detail", args=[order.id]))
        detail = self.client.get(reverse("store:order_detail", args=[order.id]))
        self.assertEqual(detail.status_code, 200)

        card = self.client.get(reverse("catalog:detail", args=[paid.id]))
        self.assertTrue(card.context["is_owned"])

        paid.price = Decimal("99.00")
        paid.save()
        item = OrderItem.objects.get(order=order, game=paid)
        self.assertEqual(item.unit_price, Decimal("10.00"))

        self.client.post(reverse("store:cart_add", args=[paid.id]))
        self.assertEqual(self.client.session.get("cart_game_ids", []), [])
