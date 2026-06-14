import io
import os
import random

from django.core.files import File
from django.core.files.storage import default_storage
from PIL import Image, ImageDraw, ImageFont

from core.constants import (
    AVATAR_BACKGROUND_COLORS,
    AVATAR_FONT_SIZE,
    AVATAR_RANDOM_RANGE,
    AVATAR_SIZE,
    AVATAR_SIZE_TUPLE,
    AVATAR_TEXT_COLOR,
    AVATAR_TEXT_VERTICAL_OFFSET,
    FONT_PATHS,
)


def get_font(size=AVATAR_FONT_SIZE):
    """Возвращает шрифт для генерации аватара."""
    for path in FONT_PATHS:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def generate_avatar_image(name: str) -> Image.Image:
    """Генерирует изображение аватара с первой буквой имени."""
    bg_color = random.choice(AVATAR_BACKGROUND_COLORS)
    image = Image.new('RGB', AVATAR_SIZE_TUPLE, bg_color)
    draw = ImageDraw.Draw(image)

    first_letter = name[0].upper() if name else '?'
    font = get_font()
    bbox = draw.textbbox((0, 0), first_letter, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (AVATAR_SIZE - text_width) // 2
    y = (AVATAR_SIZE - text_height) // 2 + AVATAR_TEXT_VERTICAL_OFFSET

    draw.text((x, y), first_letter, fill=AVATAR_TEXT_COLOR, font=font)
    return image


def save_avatar_image(image: Image.Image, name: str, surname: str) -> str:
    """Сохраняет изображение в хранилище и возвращает относительный путь."""
    image_buffer = io.BytesIO()
    image.save(image_buffer, format='PNG')
    image_buffer.seek(0)

    suffix = random.randint(*AVATAR_RANDOM_RANGE)
    avatar_filename = f'avatar_{name}_{surname}_{suffix}.png'
    avatar_path = default_storage.save(
        f'avatars/{avatar_filename}',
        File(image_buffer),
    )
    return avatar_path
