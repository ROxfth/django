import os

from django.contrib.auth.models import User
from django.db import models


def user_avatar_upload_path(instance, filename):
    """Формирует путь uploads/avatars/user_<pk>/<filename>"""
    return os.path.join('avatars', f'user_{instance.user.pk}', filename)


class Profile(models.Model):
    """Модель профиля пользователя"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(max_length=500, blank=True)
    agrement_accepted = models.BooleanField(default=False)
    avatar = models.ImageField(
        upload_to=user_avatar_upload_path,
        blank=True,
        null=True,
        verbose_name="User avatar"
    )

    def __str__(self):
        return f'Profile {self.user.username}'
