from django.test import TestCase
from django.urls import reverse

from community.models import Review

from .helpers import give_game, make_game, make_review, make_user


class ReviewEditDeleteTests(TestCase):
    def setUp(self):
        self.alice = make_user("alice")
        self.bob = make_user("bob")
        self.game = make_game("Portal")
        give_game(self.alice, self.game)
        give_game(self.bob, self.game)
        self.review = make_review(self.alice, self.game, body="Первый текст")
        self.edit_url = reverse("community:review_edit", args=[self.review.id])
        self.delete_url = reverse("community:review_delete", args=[self.review.id])
        self.card_url = reverse("catalog:detail", args=[self.game.id])

    def test_guest_is_redirected_to_login(self):
        for response in (
            self.client.get(self.edit_url),
            self.client.post(self.delete_url),
        ):
            self.assertEqual(response.status_code, 302)
            self.assertIn("login", response["Location"])
        self.assertTrue(Review.objects.filter(pk=self.review.pk).exists())

    def test_author_sees_filled_form(self):
        self.client.force_login(self.alice)
        response = self.client.get(self.edit_url)
        self.assertContains(response, "Первый текст")
        self.assertContains(response, "Изменить обзор")

    def test_author_edits_review(self):
        self.client.force_login(self.alice)
        response = self.client.post(self.edit_url, {"body": "Новый текст"})
        self.assertRedirects(response, self.card_url)
        self.review.refresh_from_db()
        self.assertEqual(self.review.body, "Новый текст")
        self.assertFalse(self.review.recommended)

    def test_empty_text_is_rejected_on_edit(self):
        self.client.force_login(self.alice)
        response = self.client.post(self.edit_url, {"body": ""})
        self.assertEqual(response.status_code, 200)
        self.review.refresh_from_db()
        self.assertEqual(self.review.body, "Первый текст")

    def test_other_user_cannot_edit(self):
        self.client.force_login(self.bob)
        self.assertEqual(self.client.get(self.edit_url).status_code, 404)
        self.assertEqual(
            self.client.post(self.edit_url, {"body": "Взлом"}).status_code, 404
        )
        self.review.refresh_from_db()
        self.assertEqual(self.review.body, "Первый текст")

    def test_delete_get_shows_confirmation_and_keeps_review(self):
        self.client.force_login(self.alice)
        response = self.client.get(self.delete_url)
        self.assertContains(response, "Удалить обзор?")
        self.assertTrue(Review.objects.filter(pk=self.review.pk).exists())

    def test_author_deletes_review_with_post(self):
        self.client.force_login(self.alice)
        response = self.client.post(self.delete_url)
        self.assertRedirects(response, self.card_url)
        self.assertFalse(Review.objects.filter(pk=self.review.pk).exists())

    def test_other_user_cannot_delete(self):
        self.client.force_login(self.bob)
        self.assertEqual(self.client.get(self.delete_url).status_code, 404)
        self.assertEqual(self.client.post(self.delete_url).status_code, 404)
        self.assertTrue(Review.objects.filter(pk=self.review.pk).exists())

    def test_card_shows_actions_only_to_author(self):
        self.client.force_login(self.alice)
        self.assertContains(self.client.get(self.card_url), self.edit_url)
        self.client.force_login(self.bob)
        self.assertNotContains(self.client.get(self.card_url), self.edit_url)
        self.client.logout()
        self.assertNotContains(self.client.get(self.card_url), self.edit_url)

    def test_full_crud_under_one_account(self):
        self.client.force_login(self.bob)
        create_url = reverse("community:review_create", args=[self.game.id])
        self.client.post(create_url, {"body": "Мой обзор", "recommended": "on"})
        review = Review.objects.get(user=self.bob)
        self.assertContains(self.client.get(self.card_url), "Мой обзор")
        self.client.post(
            reverse("community:review_edit", args=[review.id]),
            {"body": "Изменённый обзор"},
        )
        self.assertContains(self.client.get(self.card_url), "Изменённый обзор")
        self.client.post(reverse("community:review_delete", args=[review.id]))
        self.assertFalse(Review.objects.filter(user=self.bob).exists())
        self.assertNotContains(self.client.get(self.card_url), "Изменённый обзор")
