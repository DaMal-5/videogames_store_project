from django.test import TestCase
from django.urls import reverse
from accounts.models import Profile, User

VALID_DATA = {
    "username": "gamer",
    "email": "gamer@example.com",
    "password1": "Str0ng-Pass-2026",
    "password2": "Str0ng-Pass-2026",
}

class RegisterViewTests(TestCase):
    def setUp(self):
        self.url = reverse("accounts:register")

    def test_get_shows_form(self):
        self.assertEqual(self.client.get(self.url).status_code, 200)

    def test_valid_registration_creates_user_and_profile(self):
        response = self.client.post(self.url, VALID_DATA)
        self.assertRedirects(response, reverse("accounts:login"))
        user = User.objects.get(username="gamer")
        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_duplicate_email_other_case_rejected(self):
        User.objects.create_user("first", "Gamer@Example.com", "Str0ng-Pass-2026")
        response = self.client.post(self.url, VALID_DATA)
        self.assertEqual(response.status_code, 200)
        self.assertIn("email", response.context["form"].errors)
        self.assertEqual(User.objects.count(), 1)

    def test_password_mismatch_shows_error(self):
        data = {**VALID_DATA, "password2": "other-Pass-2026"}
        response = self.client.post(self.url, data)
        self.assertIn("password2", response.context["form"].errors)
        self.assertEqual(User.objects.count(), 0)