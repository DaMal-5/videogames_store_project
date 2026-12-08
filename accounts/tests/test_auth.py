from django.test import TestCase
from django.urls import reverse
from accounts.models import User

PASSWORD = "Str0ng-Pass-2026"
NEW_PASSWORD = "N3w-Strong-Pass-2026"

class LoginLogoutTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("gamer", "gamer@example.com", PASSWORD)

    def test_login_redirects_to_profile(self):
        response = self.client.post(
            reverse("accounts:login"), {"username": "gamer", "password": PASSWORD}
        )
        self.assertRedirects(response, reverse("accounts:profile"))

    def test_login_with_wrong_password_fails(self):
        response = self.client.post(
            reverse("accounts:login"), {"username": "gamer", "password": "wrong"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_by_post(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(response, reverse("accounts:login"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_by_get_not_allowed(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("accounts:logout"))
        self.assertEqual(response.status_code, 405)

class ProfileTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("gamer", "gamer@example.com", PASSWORD)

    def test_guest_is_redirected_to_login(self):
        url = reverse("accounts:profile")
        response = self.client.get(url)
        self.assertRedirects(response, f"{reverse('accounts:login')}?next={url}")

    def test_logged_in_user_sees_profile(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("accounts:profile"))
        self.assertContains(response, "gamer@example.com")

class PasswordChangeTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("gamer", "gamer@example.com", PASSWORD)
        self.url = reverse("accounts:password_change")

    def test_guest_is_redirected_to_login(self):
        response = self.client.get(self.url)
        self.assertRedirects(response, f"{reverse('accounts:login')}?next={self.url}")

    def test_wrong_old_password_rejected(self):
        self.client.force_login(self.user)
        data = {
            "old_password": "wrong",
            "new_password1": NEW_PASSWORD,
            "new_password2": NEW_PASSWORD,
        }
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 200)
        self.assertIn("old_password", response.context["form"].errors)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(PASSWORD))

    def test_password_changed_and_old_stops_working(self):
        self.client.force_login(self.user)
        data = {
            "old_password": PASSWORD,
            "new_password1": NEW_PASSWORD,
            "new_password2": NEW_PASSWORD,
        }
        response = self.client.post(self.url, data)
        self.assertRedirects(response, reverse("accounts:password_change_done"))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(NEW_PASSWORD))
        self.assertFalse(self.user.check_password(PASSWORD))