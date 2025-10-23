from django.contrib.auth.models import User
from django.db import models


class Profile(models.Model):
    """Модель профиля пользователя"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(max_length=500, blank=True)
    agrement_accepted = models.BooleanField(default=False)
