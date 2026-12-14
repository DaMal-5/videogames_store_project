from django.db import IntegrityError, transaction
from django.test import TestCase

from community.models import Review

from .helpers import make_game, make_review, make_user


class ReviewModelTests(TestCase):
    def setUp(self):
        self.user = make_user("alice")
        self.game = make_game("Portal")

    def test_duplicate_review_is_forbidden(self):
        make_review(self.user, self.game)
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Review.objects.create(
                    user=self.user,
                    game=self.game,
                    body="Ещё один",
                    recommended=False
                )

    def test_other_user_can_review_same_game(self):
        make_review(self.user, self.game)
        make_review(make_user("bob"), self.game)
        self.assertEqual(Review.objects.filter(game=self.game).count(), 2)

    def test_same_user_can_review_other_game(self):
        make_review(self.user, self.game)
        make_review(self.user, make_game("Doom"))
        self.assertEqual(Review.objects.filter(user=self.user).count(), 2)

    def test_new_review_is_not_marked_as_edited(self):
        review = make_review(self.user, self.game)
        self.assertFalse(review.was_edited)

    def test_deleting_game_removes_reviews(self):
        make_review(self.user, self.game)
        self.game.delete()
        self.assertEqual(Review.objects.count(), 0)