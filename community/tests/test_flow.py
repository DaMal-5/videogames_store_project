from django.test import TestCase
from django.urls import reverse

from community.models import Friendship, Review
from store.models import LibraryEntry

from .helpers import make_game, make_user


class EndToEndTests(TestCase):
    def test_buy_review_friend_scenario(self):
        alice = make_user("alice")
        bob = make_user("bob")
        game = make_game("Portal", "10.00")
        card_url = reverse("catalog:detail", args=[game.id])

        # Покупка игры
        self.client.force_login(alice)
        self.client.post(reverse("store:cart_add", args=[game.id]))
        self.client.post(reverse("store:checkout"))
        self.assertTrue(
            LibraryEntry.objects.filter(user=alice, game=game).exists()
        )

        # Создание обзора
        self.client.post(
            reverse("community:review_create", args=[game.id]),
            {"body": "Сквозной обзор", "recommended": "on"},
        )
        review = Review.objects.get(user=alice)
        self.assertContains(self.client.get(card_url), "Сквозной обзор")

        # Отправка заявки в друзья
        self.client.post(
            reverse("community:friend_request", args=[bob.id])
        )
        friendship = Friendship.objects.get()
        self.assertEqual(friendship.status, Friendship.PENDING)

        # Принятие заявки
        self.client.force_login(bob)
        self.client.post(
            reverse("community:friend_accept", args=[friendship.id])
        )
        friendship.refresh_from_db()
        self.assertEqual(friendship.status, Friendship.ACCEPTED)

        # Проверка доступа к чужому обзору
        card = self.client.get(card_url)
        self.assertContains(card, "Сквозной обзор")
        self.assertNotContains(
            card, reverse("community:review_edit", args=[review.id])
        )
        self.assertEqual(
            self.client.get(
                reverse("community:review_edit", args=[review.id])
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.post(
                reverse("community:review_delete", args=[review.id])
            ).status_code,
            404,
        )

        review.refresh_from_db()
        self.assertEqual(review.body, "Сквозной обзор")