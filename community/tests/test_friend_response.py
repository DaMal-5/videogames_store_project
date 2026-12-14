from django.test import TestCase
from django.urls import reverse

from community.models import Friendship
from community.services import friends_of

from .helpers import make_friendship, make_user


class FriendResponseTests(TestCase):
    def setUp(self):
        self.alice = make_user("alice")
        self.bob = make_user("bob")
        self.carol = make_user("carol")
        self.friendship = make_friendship(self.alice, self.bob)

    def act(self, name, friendship=None):
        friendship = friendship or self.friendship
        return self.client.post(
            reverse(f"community:{name}", args=[friendship.id])
        )

    def status(self):
        return Friendship.objects.get(pk=self.friendship.pk).status

    def test_guest_is_redirected_to_login(self):
        response = self.act("friend_accept")
        self.assertEqual(response.status_code, 302)
        self.assertIn("login", response["Location"])
        self.assertEqual(self.status(), Friendship.PENDING)

    def test_get_is_not_allowed(self):
        self.client.force_login(self.bob)
        response = self.client.get(
            reverse("community:friend_accept", args=[self.friendship.id])
        )
        self.assertEqual(response.status_code, 405)

    def test_sender_cannot_accept_own_request(self):
        self.client.force_login(self.alice)
        self.act("friend_accept")
        self.assertEqual(self.status(), Friendship.PENDING)

    def test_sender_cannot_decline_own_request(self):
        self.client.force_login(self.alice)
        self.act("friend_decline")
        self.assertTrue(
            Friendship.objects.filter(pk=self.friendship.pk).exists()
        )

    def test_recipient_accepts_and_both_see_friend(self):
        self.client.force_login(self.bob)
        self.act("friend_accept")
        self.assertEqual(self.status(), Friendship.ACCEPTED)
        self.assertEqual(
            [item["user"] for item in friends_of(self.alice)], [self.bob]
        )
        self.assertEqual(
            [item["user"] for item in friends_of(self.bob)], [self.alice]
        )
        self.assertContains(
            self.client.get(reverse("community:friends")), "alice"
        )
        self.client.force_login(self.alice)
        self.assertContains(
            self.client.get(reverse("community:friends")), "bob"
        )

    def test_recipient_declines_and_record_disappears(self):
        self.client.force_login(self.bob)
        self.act("friend_decline")
        self.assertEqual(Friendship.objects.count(), 0)

    def test_new_request_after_decline_is_allowed(self):
        self.client.force_login(self.bob)
        self.act("friend_decline")
        self.client.force_login(self.alice)
        self.client.post(
            reverse("community:friend_request", args=[self.bob.id])
        )
        self.assertEqual(Friendship.objects.count(), 1)

    def test_stranger_cannot_change_foreign_relation(self):
        self.client.force_login(self.carol)
        self.act("friend_accept")
        self.act("friend_decline")
        self.act("friend_remove")
        self.assertEqual(self.status(), Friendship.PENDING)

    def test_pending_request_cannot_be_removed_as_friend(self):
        self.client.force_login(self.bob)
        self.act("friend_remove")
        self.assertTrue(
            Friendship.objects.filter(pk=self.friendship.pk).exists()
        )

    def test_accepting_twice_changes_nothing(self):
        self.client.force_login(self.bob)
        self.act("friend_accept")
        self.act("friend_accept")
        self.assertEqual(self.status(), Friendship.ACCEPTED)

    def test_either_side_can_remove_friend(self):
        for remover in (self.alice, self.bob):
            Friendship.objects.all().delete()
            friendship = make_friendship(
                self.alice, self.bob, status=Friendship.ACCEPTED
            )
            self.client.force_login(remover)
            self.act("friend_remove", friendship)
            self.assertEqual(Friendship.objects.count(), 0)
            self.assertEqual(friends_of(self.alice), [])
            self.assertEqual(friends_of(self.bob), [])

    def test_stranger_cannot_remove_friendship(self):
        friendship = make_friendship(
            self.alice, self.carol, status=Friendship.ACCEPTED
        )
        self.client.force_login(self.bob)
        self.act("friend_remove", friendship)
        self.assertTrue(
            Friendship.objects.filter(pk=friendship.pk).exists()
        )

    def test_friends_page_has_buttons(self):
        self.client.force_login(self.bob)
        response = self.client.get(reverse("community:friends"))
        self.assertContains(response, "Принять")
        self.assertContains(response, "Отклонить")