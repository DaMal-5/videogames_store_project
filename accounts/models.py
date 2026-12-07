from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models.functions import Lower

class User(AbstractUser):
    email = models.EmailField(
        unique=True,
        error_messages={"unique": "Такой email уже занят."},
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(Lower("email"), name="unique_email_lower"),
        ]

    def save(self, *args, **kwargs):
        self.email = (self.email or "").strip().lower()
        super().save(*args, **kwargs)

    def get_profile(self):
        profile, created = Profile.objects.get_or_create(user=self)
        return profile


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    bio = models.TextField(blank=True)

    def __str__(self):
        return self.user.username