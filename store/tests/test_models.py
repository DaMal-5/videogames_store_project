from decimal import Decimal

from django.contrib.auth.models import AnonymousUser
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase

from store.models import LibraryEntry, Order, OrderItem, WishlistEntry
from store.services import owns_game

from .helpers import make_game, make_user


class OwnsGameTests(TestCase):
    def setUp(self):
        self.user = make_user("alice")
        self.game = make_game("Portal")

    def test_guest_does_not_own_game(self):
        self.assertFalse(owns_game(AnonymousUser(), self.game))

    def test_user_without_entry_does_not_own_game(self):
        self.assertFalse(owns_game(self.user, self.game))

    def test_user_with_entry_owns_game(self):
        LibraryEntry.objects.create(user=self.user, game=self.game)
        self.assertTrue(owns_game(self.user, self.game))

    def test_other_user_does_not_own_game(self):
        LibraryEntry.objects.create(user=self.user, game=self.game)
        self.assertFalse(owns_game(make_user("bob"), self.game))


class ConstraintTests(TestCase):
    def setUp(self):
        self.user = make_user("alice")
        self.game = make_game("Portal")

    def test_library_duplicate_is_forbidden(self):
        LibraryEntry.objects.create(user=self.user, game=self.game)
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                LibraryEntry.objects.create(user=self.user, game=self.game)

    def test_wishlist_duplicate_is_forbidden(self):
        WishlistEntry.objects.create(user=self.user, game=self.game)
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                WishlistEntry.objects.create(user=self.user, game=self.game)

    def test_order_item_duplicate_is_forbidden(self):
        order = Order.objects.create(user=self.user)
        OrderItem.objects.create(order=order, game=self.game, unit_price=Decimal("10.00"))
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                OrderItem.objects.create(order=order, game=self.game, unit_price=Decimal("10.00"))

    def test_negative_unit_price_is_forbidden(self):
        order = Order.objects.create(user=self.user)
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                OrderItem.objects.create(order=order, game=self.game, unit_price=Decimal("-1.00"))

    def test_game_with_order_cannot_be_deleted(self):
        order = Order.objects.create(user=self.user)
        OrderItem.objects.create(order=order, game=self.game, unit_price=Decimal("10.00"))
        with self.assertRaises(ProtectedError):
            self.game.delete()

    def test_deleting_game_removes_wishlist_entry(self):
        WishlistEntry.objects.create(user=self.user, game=self.game)
        self.game.delete()
        self.assertEqual(WishlistEntry.objects.count(), 0)
