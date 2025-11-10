from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    registration_date = models.DateTimeField(auto_now_add=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    is_blocked = models.BooleanField(default=False)

    def __str__(self):
        return self.username
