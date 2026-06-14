import logging

from django.db.models.signals import post_save
from django.dispatch import receiver

from .avatar_utils import generate_avatar_image, save_avatar_image
from .models import CustomUser

logger = logging.getLogger(__name__)


@receiver(post_save, sender=CustomUser)
def create_user_avatar(sender, instance, created, **kwargs):
    """Генерирует аватар при создании нового пользователя без аватара."""
    if created and not instance.avatar:
        try:
            image = generate_avatar_image(instance.name)
            avatar_path = save_avatar_image(image, instance.name, instance.surname)
            instance.avatar = avatar_path
            instance.save(update_fields=['avatar'])
            logger.info('Аватар создан для пользователя %s', instance.email)
        except Exception as exc:
            logger.error('Не удалось создать аватар для %s: %s', instance.email, exc)
