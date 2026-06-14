import random
from io import BytesIO

from PIL import Image, ImageDraw
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.core.files.base import ContentFile
from django.db import models

from core.constants import (
    AVATAR_BACKGROUND_COLORS,
    AVATAR_FONT_SIZE,
    AVATAR_SIZE,
    AVATAR_TEXT_COLOR,
    FONT_PATHS,
)
from .managers import CustomUserManager
from .validators import validate_no_digits


class CustomUser(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True, verbose_name='Адрес электронной почты')
    name = models.CharField(max_length=124, validators=[validate_no_digits], verbose_name='Имя пользователя')
    surname = models.CharField(max_length=124, validators=[validate_no_digits], verbose_name='Фамилия пользователя')
    avatar = models.ImageField(upload_to='avatars/', verbose_name='Аватарка пользователя')
    phone = models.CharField(
        max_length=12, unique=True, null=True, blank=True,
        help_text='Форматы: 8XXXXXXXXXX, либо +7XXXXXXXXXX',
        verbose_name='Номер телефона',
    )
    github_url = models.URLField(
        unique=True, blank=True, null=True,
        help_text='Формат: https://github.com/username',
        verbose_name='Ссылка на GitHub',
    )
    about = models.TextField(max_length=256, blank=True, null=True, verbose_name='Описание профиля')
    is_active = models.BooleanField(default=True, verbose_name='Активный пользователь')
    is_staff = models.BooleanField(default=False, verbose_name='Администратор')

    objects = CustomUserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name', 'surname']

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        ordering = ['id']

    def __str__(self):
        return f'{self.name} {self.surname}'

    def save(self, *args, **kwargs):
        if not self.avatar and not self.pk:
            self.avatar = self._generate_avatar()
        super().save(*args, **kwargs)

    def _generate_avatar(self):
        first_letter = self.name[0].upper() if self.name else '?'
        size = AVATAR_SIZE
        bg_color = random.choice(AVATAR_BACKGROUND_COLORS)

        img = Image.new('RGB', (size, size), bg_color)
        draw = ImageDraw.Draw(img)

        try:
            from PIL import ImageFont
            font_path = next((p for p in FONT_PATHS if p.exists()), None)
            if font_path:
                font = ImageFont.truetype(str(font_path), AVATAR_FONT_SIZE)
            else:
                font = ImageFont.load_default()
        except Exception:
            font = ImageFont.load_default()

        bbox = draw.textbbox((0, 0), first_letter, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        x = (size - text_width) // 2
        y = (size - text_height) // 2

        draw.text((x, y), first_letter, fill=AVATAR_TEXT_COLOR, font=font)

        buffer = BytesIO()
        img.save(buffer, format='PNG')
        return ContentFile(buffer.getvalue(), f'avatar_{self.name}_{self.surname}_{random.randint(1000,9999)}.png')
