import re
from urllib.parse import urlparse
from django.core import mail
from django.test import TestCase
from django.urls import reverse
from accounts.models import User

PASSWORD = "Str0ng-Pass-2026"
NEW_PASSWORD = "N3w-Strong-Pass-2026"

class PasswordResetTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("gamer", "gamer@example.com", PASSWORD)
        self.url = reverse("accounts:password_reset")
        self.done_url = reverse("accounts:password_reset_done")

    def get_link_path(self):
        body = mail.outbox[0].body
        link = re.search(r"https?://\S+", body).group()
        return urlparse(link).path

    def do_reset(self):
        self.client.post(self.url, {"email": "gamer@example.com"})
        link_path = self.get_link_path()
        response = self.client.get(link_path, follow=True)
        set_url = response.redirect_chain[-1][0]
        data = {"new_password1": NEW_PASSWORD, "new_password2": NEW_PASSWORD}
        return link_path, self.client.post(set_url, data)

    def test_known_and_unknown_email_get_same_answer(self):
        known = self.client.post(self.url, {"email": "gamer@example.com"})
        unknown = self.client.post(self.url, {"email": "nobody@example.com"})
        self.assertRedirects(known, self.done_url)
        self.assertRedirects(unknown, self.done_url)

    def test_email_sent_only_for_known_address(self):
        self.client.post(self.url, {"email": "nobody@example.com"})
        self.assertEqual(len(mail.outbox), 0)
        self.client.post(self.url, {"email": "gamer@example.com"})
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["gamer@example.com"])

    def test_email_is_case_insensitive(self):
        self.client.post(self.url, {"email": "GAMER@example.com"})
        self.assertEqual(len(mail.outbox), 1)

    def test_reset_by_link_changes_password(self):
        _, response = self.do_reset()
        self.assertRedirects(response, reverse("accounts:password_reset_complete"))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(NEW_PASSWORD))
        self.assertFalse(self.user.check_password(PASSWORD))

    def test_link_cannot_be_used_twice(self):
        link_path, _ = self.do_reset()
        response = self.client.get(link_path)
        self.assertFalse(response.context["validlink"])

    def test_bad_link_is_invalid(self):
        url = reverse("accounts:password_reset_confirm", args=["bad", "token"])
        response = self.client.get(url)
        self.assertFalse(response.context["validlink"])