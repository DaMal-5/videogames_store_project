from django.test import TestCase
from django.urls import reverse

from accounts.models import Profile

from .helpers import give_game, make_game, make_review, make_user


class UserSearchTests(TestCase):
    def setUp(self):
        self.alice = make_user("alice")
        self.bob = make_user("bobby")
        self.url = reverse("community:user_search")

    def test_guest_is_redirected_to_login(self):
        response = self.client.get(self.url, {"q": "bob"})
        self.assertEqual(response.status_code, 302)
        self.assertIn("login", response["Location"])

    def test_empty_query_shows_hint(self):
        self.client.force_login(self.alice)
        response = self.client.get(self.url)
        self.assertContains(response, "Введите часть ника")

    def test_part_of_nick_finds_user_ignoring_case(self):
        self.client.force_login(self.alice)
        response = self.client.get(self.url, {"q": "OBB"})
        self.assertContains(response, "bobby")

    def test_search_does_not_use_email(self):
        self.client.force_login(self.alice)
        response = self.client.get(self.url, {"q": "example"})
        self.assertNotContains(response, "bobby")
        self.assertContains(response, "Никого не найдено.")

    def test_own_account_is_not_listed(self):
        self.client.force_login(self.alice)
        response = self.client.get(self.url, {"q": "alice"})
        self.assertContains(response, "Никого не найдено.")

    def test_inactive_account_is_not_listed(self):
        self.bob.is_active = False
        self.bob.save()
        self.client.force_login(self.alice)
        response = self.client.get(self.url, {"q": "bobby"})
        self.assertNotIn(self.bob, response.context["users"])
        self.assertContains(response, "Никого не найдено.")


class PublicProfileTests(TestCase):
    def setUp(self):
        self.alice = make_user("alice")
        self.bob = make_user("bobby")
        self.url = reverse("community:public_profile", args=[self.bob.id])

    def test_guest_can_open_profile(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "bobby")

    def test_profile_shows_bio(self):
        Profile.objects.update_or_create(
            user=self.bob, defaults={"bio": "Люблю головоломки"}
        )
        response = self.client.get(self.url)
        self.assertContains(response, "Люблю головоломки")

    def test_profile_without_bio_has_placeholder(self):
        Profile.objects.update_or_create(
            user=self.bob, defaults={"bio": ""}
        )
        response = self.client.get(self.url)
        self.assertContains(response, "ничего не рассказал о себе")

    def test_private_data_is_not_shown(self):
        game = make_game("Secret Library Game")
        give_game(self.bob, game)
        response = self.client.get(self.url)
        self.assertNotContains(response, "bobby@example.com")
        self.assertNotContains(response, "Secret Library Game")

    def test_unknown_user_gives_404(self):
        response = self.client.get(
            reverse("community:public_profile", args=[99999])
        )
        self.assertEqual(response.status_code, 404)

    def test_inactive_user_gives_404(self):
        self.bob.is_active = False
        self.bob.save()
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_review_author_links_to_profile(self):
        game = make_game("Portal")
        make_review(self.bob, game)
        response = self.client.get(reverse("catalog:detail", args=[game.id]))
        self.assertContains(response, self.url)