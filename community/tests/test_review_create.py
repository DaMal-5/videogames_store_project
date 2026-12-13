from django.test import TestCase
from django.urls import reverse

from community.models import Review

from .helpers import give_game, make_game, make_review, make_user


class ReviewCreateTests(TestCase):
    def setUp(self):
        self.alice = make_user("alice")
        self.bob = make_user("bob")
        self.game = make_game("Portal")
        self.url = reverse("community:review_create", args=[self.game.id])
        self.card_url = reverse("catalog:detail", args=[self.game.id])

    def post(self, body="Хорошая игра", **extra):
        data = {"body": body, "recommended": "on"}
        data.update(extra)
        return self.client.post(self.url, data)

    def test_guest_is_redirected_to_login(self):
        for response in (self.client.get(self.url), self.post()):
            self.assertEqual(response.status_code, 302)
            self.assertIn("login", response["Location"])
        self.assertEqual(Review.objects.count(), 0)

    def test_owner_sees_form(self):
        give_game(self.alice, self.game)
        self.client.force_login(self.alice)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Новый обзор")

    def test_owner_publishes_review(self):
        give_game(self.alice, self.game)
        self.client.force_login(self.alice)
        response = self.post("Отличная головоломка")
        self.assertRedirects(response, self.card_url)
        review = Review.objects.get()
        self.assertEqual(review.user, self.alice)
        self.assertEqual(review.game, self.game)
        self.assertEqual(review.body, "Отличная головоломка")
        self.assertTrue(review.recommended)

    def test_unchecked_box_means_not_recommended(self):
        give_game(self.alice, self.game)
        self.client.force_login(self.alice)
        self.client.post(self.url, {"body": "Не понравилось"})
        self.assertFalse(Review.objects.get().recommended)

    def test_non_owner_is_rejected(self):
        self.client.force_login(self.alice)
        response = self.post()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Review.objects.count(), 0)

    def test_empty_text_is_rejected(self):
        give_game(self.alice, self.game)
        self.client.force_login(self.alice)
        response = self.post("   ")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)
        self.assertEqual(Review.objects.count(), 0)

    def test_second_review_is_not_created(self):
        give_game(self.alice, self.game)
        make_review(self.alice, self.game, body="Первый")
        self.client.force_login(self.alice)
        self.post("Второй")
        self.assertEqual(Review.objects.count(), 1)
        self.assertEqual(Review.objects.get().body, "Первый")

    def test_author_and_game_cannot_be_spoofed(self):
        give_game(self.alice, self.game)
        other_game = make_game("Doom")
        self.client.force_login(self.alice)
        self.post("Текст", user=self.bob.id, game=other_game.id)
        review = Review.objects.get()
        self.assertEqual(review.user, self.alice)
        self.assertEqual(review.game, self.game)

    def test_inactive_game_gives_404(self):
        hidden = make_game("Hidden", is_active=False)
        give_game(self.alice, hidden)
        self.client.force_login(self.alice)
        response = self.client.get(reverse("community:review_create", args=[hidden.id]))
        self.assertEqual(response.status_code, 404)

    def test_card_shows_button_only_to_owner_without_review(self):
        self.client.force_login(self.alice)
        self.assertNotContains(self.client.get(self.card_url), "Написать обзор")
        give_game(self.alice, self.game)
        self.assertContains(self.client.get(self.card_url), "Написать обзор")
        make_review(self.alice, self.game)
        response = self.client.get(self.card_url)
        self.assertNotContains(response, "Написать обзор")
        self.assertContains(response, "Вы уже написали обзор")

    def test_card_asks_guest_to_log_in(self):
        response = self.client.get(self.card_url)
        self.assertContains(response, "чтобы написать обзор")
