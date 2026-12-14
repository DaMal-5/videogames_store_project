from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from community.models import Friendship
from community.services import relation_state, send_friend_request

from .helpers import make_friendship, make_pair, make_user


class FriendshipModelTests(TestCase):
    def setUp(self):
        self.low, self.high = make_pair()

    def test_pair_is_saved_in_order(self):
        friendship = make_friendship(self.high, self.low)
        self.assertLess(friendship.user_low_id, friendship.user_high_id)

    def test_wrong_order_is_forbidden(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Friendship.objects.create(
                    user_low=self.high,
                    user_high=self.low,
                    requested_by=self.high,
                )

    def test_duplicate_pair_is_forbidden(self):
        make_friendship(self.low, self.high)
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Friendship.objects.create(
                    user_low=self.low,
                    user_high=self.high,
                    requested_by=self.high,
                )

    def test_requester_must_be_in_pair(self):
        stranger = make_user("carol")
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Friendship.objects.create(
                    user_low=self.low,
                    user_high=self.high,
                    requested_by=stranger,
                )

    def test_wrong_status_is_forbidden(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Friendship.objects.create(
                    user_low=self.low,
                    user_high=self.high,
                    requested_by=self.low,
                    status="blocked",
                )


class SendRequestTests(TestCase):
    def setUp(self):
        self.alice = make_user("alice")
        self.bob = make_user("bob")

    def send(self, target):
        return self.client.post(
            reverse("community:friend_request", args=[target.id])
        )

    def test_guest_is_redirected_to_login(self):
        response = self.send(self.bob)
        self.assertEqual(response.status_code, 302)
        self.assertIn("login", response["Location"])
        self.assertEqual(Friendship.objects.count(), 0)

    def test_get_is_not_allowed(self):
        self.client.force_login(self.alice)
        response = self.client.get(
            reverse("community:friend_request", args=[self.bob.id])
        )
        self.assertEqual(response.status_code, 405)

    def test_request_creates_one_pending_record(self):
        self.client.force_login(self.alice)
        self.send(self.bob)
        friendship = Friendship.objects.get()
        self.assertEqual(friendship.status, Friendship.PENDING)
        self.assertEqual(friendship.requested_by, self.alice)
        self.assertLess(friendship.user_low_id, friendship.user_high_id)

    def test_repeat_request_does_not_duplicate(self):
        self.client.force_login(self.alice)
        self.send(self.bob)
        self.send(self.bob)
        self.assertEqual(Friendship.objects.count(), 1)

    def test_counter_request_does_not_create_new_record(self):
        self.client.force_login(self.alice)
        self.send(self.bob)
        self.client.force_login(self.bob)
        self.send(self.alice)
        friendship = Friendship.objects.get()
        self.assertEqual(friendship.requested_by, self.alice)
        self.assertEqual(friendship.status, Friendship.PENDING)

    def test_request_to_self_is_rejected(self):
        self.client.force_login(self.alice)
        self.send(self.alice)
        self.assertEqual(Friendship.objects.count(), 0)

    def test_request_to_friend_changes_nothing(self):
        make_friendship(self.alice, self.bob, status=Friendship.ACCEPTED)
        self.client.force_login(self.alice)
        self.send(self.bob)
        self.assertEqual(
            Friendship.objects.get().status, Friendship.ACCEPTED
        )

    def test_unknown_user_gives_404(self):
        self.client.force_login(self.alice)
        response = self.client.post(
            reverse("community:friend_request", args=[99999])
        )
        self.assertEqual(response.status_code, 404)

    def test_service_result_codes(self):
        self.assertEqual(send_friend_request(self.alice, self.alice), "self")
        self.assertEqual(send_friend_request(self.alice, self.bob), "created")
        self.assertEqual(send_friend_request(self.alice, self.bob), "already_sent")
        self.assertEqual(send_friend_request(self.bob, self.alice), "incoming")

    def test_relation_state(self):
        self.assertEqual(relation_state(self.alice, self.bob), "none")
        send_friend_request(self.alice, self.bob)
        self.assertEqual(relation_state(self.alice, self.bob), "pending_out")
        self.assertEqual(relation_state(self.bob, self.alice), "pending_in")
        self.assertEqual(relation_state(self.alice, self.alice), "self")

    def test_friends_page_shows_incoming_and_outgoing(self):
        send_friend_request(self.alice, self.bob)
        self.client.force_login(self.bob)
        self.assertContains(
            self.client.get(reverse("community:friends")), "alice"
        )
        self.client.force_login(self.alice)
        response = self.client.get(reverse("community:friends"))
        self.assertContains(response, "ждёт ответа")
        self.assertContains(response, "bob")

    def test_profile_shows_add_button(self):
        self.client.force_login(self.alice)
        response = self.client.get(
            reverse("community:public_profile", args=[self.bob.id])
        )
        self.assertContains(response, "Добавить в друзья")
        self.send(self.bob)
        response = self.client.get(
            reverse("community:public_profile", args=[self.bob.id])
        )
        self.assertContains(response, "Заявка отправлена")
        self.assertNotContains(response, "Добавить в друзья")