from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    bio = models.TextField(blank=True)

    profile_picture = models.ImageField(
        upload_to='images/',
        blank=True,
    )

    age = models.PositiveIntegerField(blank=True, null=True)

    gender = models.CharField(max_length=50)

    phone_number = models.CharField(max_length=15)

    address = models.TextField()

    def __str__(self):
        return self.user.username