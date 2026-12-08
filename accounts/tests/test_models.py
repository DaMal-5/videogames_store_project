from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from accounts.models import Profile, User

class UserTests(TestCase):
    def test_same_email_not_allowed(self):
        User.objects.create_user("anna", "a@test.com", "pass12345")
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create_user("boris", "A@Test.com", "pass12345")

    def test_same_email_fails_clean(self):
        User.objects.create_user("anna", "a@test.com", "pass12345")
        u2 = User(username="boris", email="A@test.com")
        with self.assertRaises(ValidationError):
            u2.full_clean(exclude=["password"])

    def test_get_profile(self):
        u = User.objects.create_user("anna", "a@test.com", "pass12345")
        self.assertFalse(Profile.objects.filter(user=u).exists())
        p1 = u.get_profile()
        p2 = u.get_profile()
        self.assertEqual(p1.pk, p2.pk)
        self.assertEqual(Profile.objects.filter(user=u).count(), 1)