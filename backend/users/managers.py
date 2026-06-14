import logging

from django.contrib.auth.models import BaseUserManager

from .avatar_utils import generate_avatar_image, save_avatar_image

logger = logging.getLogger(__name__)


class CustomUserManager(BaseUserManager):
    """Менеджер пользователя с email вместо username."""

    def create_user(
        self, email, name, surname, avatar=None, password=None, **extra_fields
    ):
        if not email:
            raise ValueError('Пользователь должен иметь email')
        if not name:
            raise ValueError('Пользователь должен иметь имя')
        if not surname:
            raise ValueError('Пользователь должен иметь фамилию')

        email = self.normalize_email(email)

        if avatar is None:
            try:
                image = generate_avatar_image(name)
                avatar = save_avatar_image(image, name, surname)
            except Exception as exc:
                logger.error('Ошибка генерации аватара для %s: %s', name, exc)
                avatar = None

        user = self.model(
            email=email,
            name=name,
            surname=surname,
            avatar=avatar,
            **extra_fields,
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(
        self, email, name, surname, avatar=None, password=None, **extra_fields
    ):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, name, surname, avatar, password, **extra_fields)
