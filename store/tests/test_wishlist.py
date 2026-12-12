from django.test import TestCase
from django.urls import reverse

from store.models import LibraryEntry, WishlistEntry

from .helpers import make_game, make_user


class WishlistTests(TestCase):
    def setUp(self):
        self.alice = make_user("alice")
        self.bob = make_user("bob")
        self.portal = make_game("Portal")
        self.doom = make_game("Doom")

    def add(self, game):
        return self.client.post(reverse("store:wishlist_add", args=[game.id]))

    def test_guest_is_redirected_to_login(self):
        response = self.client.get(reverse("store:wishlist"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("login", response["Location"])

    def test_guest_cannot_change_wishlist(self):
        response = self.add(self.portal)
        self.assertEqual(response.status_code, 302)
        self.assertIn("login", response["Location"])
        self.assertEqual(WishlistEntry.objects.count(), 0)

    def test_add_creates_entry(self):
        self.client.force_login(self.alice)
        self.add(self.portal)
        self.assertTrue(WishlistEntry.objects.filter(user=self.alice, game=self.portal).exists())

    def test_repeat_add_does_not_duplicate(self):
        self.client.force_login(self.alice)
        self.add(self.portal)
        self.add(self.portal)
        self.assertEqual(WishlistEntry.objects.count(), 1)

    def test_users_see_only_their_own_entries(self):
        WishlistEntry.objects.create(user=self.alice, game=self.portal)
        WishlistEntry.objects.create(user=self.bob, game=self.doom)
        self.client.force_login(self.alice)
        response = self.client.get(reverse("store:wishlist"))
        self.assertContains(response, "Portal")
        self.assertNotContains(response, "Doom")

    def test_remove_deletes_only_own_entry(self):
        WishlistEntry.objects.create(user=self.alice, game=self.portal)
        WishlistEntry.objects.create(user=self.bob, game=self.portal)
        self.client.force_login(self.alice)
        self.client.post(reverse("store:wishlist_remove", args=[self.portal.id]))
        self.assertFalse(WishlistEntry.objects.filter(user=self.alice).exists())
        self.assertTrue(WishlistEntry.objects.filter(user=self.bob).exists())

    def test_inactive_game_gives_404(self):
        hidden = make_game("Hidden", is_active=False)
        self.client.force_login(self.alice)
        self.assertEqual(self.add(hidden).status_code, 404)

    def test_unknown_game_gives_404(self):
        self.client.force_login(self.alice)
        response = self.client.post(reverse("store:wishlist_add", args=[9999]))
        self.assertEqual(response.status_code, 404)

    def test_owned_game_is_not_added(self):
        LibraryEntry.objects.create(user=self.alice, game=self.portal)
        self.client.force_login(self.alice)
        self.add(self.portal)
        self.assertEqual(WishlistEntry.objects.count(), 0)

    def test_get_is_not_allowed_for_add(self):
        self.client.force_login(self.alice)
        response = self.client.get(reverse("store:wishlist_add", args=[self.portal.id]))
        self.assertEqual(response.status_code, 405)

    def test_card_shows_add_button_for_user(self):
        self.client.force_login(self.alice)
        response = self.client.get(reverse("catalog:detail", args=[self.portal.id]))
        self.assertContains(response, "В желаемое")

    def test_card_shows_remove_button_after_add(self):
        WishlistEntry.objects.create(user=self.alice, game=self.portal)
        self.client.force_login(self.alice)
        response = self.client.get(reverse("catalog:detail", args=[self.portal.id]))
        self.assertContains(response, "Убрать из желаемого")

    def test_card_asks_guest_to_log_in(self):
        response = self.client.get(reverse("catalog:detail", args=[self.portal.id]))
        self.assertContains(response, "Войдите, чтобы добавить в желаемое")
