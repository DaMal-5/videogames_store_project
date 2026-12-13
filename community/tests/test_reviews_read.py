from django.test import TestCase
from django.urls import reverse

from .helpers import make_game, make_review, make_user


class ReviewsOnCardTests(TestCase):
    def setUp(self):
        self.alice = make_user("alice")
        self.game = make_game("Portal")
        self.url = reverse("catalog:detail", args=[self.game.id])

    def test_guest_sees_empty_message(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Обзоров пока нет.")

    def test_guest_reads_review_with_author_and_text(self):
        make_review(
            self.alice, self.game, body="Очень хорошая головоломка", recommended=True
        )
        response = self.client.get(self.url)
        self.assertContains(response, "alice")
        self.assertContains(response, "Очень хорошая головоломка")
        self.assertContains(response, "Рекомендует")
        self.assertNotContains(response, "Обзоров пока нет.")

    def test_not_recommended_label(self):
        make_review(self.alice, self.game, recommended=False)
        response = self.client.get(self.url)
        self.assertContains(response, "Не рекомендует")

    def test_reviews_of_other_game_are_not_shown(self):
        other = make_game("Doom")
        make_review(self.alice, other, body="Текст про другую игру")
        response = self.client.get(self.url)
        self.assertNotContains(response, "Текст про другую игру")

    def test_context_has_reviews(self):
        make_review(self.alice, self.game)
        response = self.client.get(self.url)
        self.assertEqual(len(response.context["reviews"]), 1)
