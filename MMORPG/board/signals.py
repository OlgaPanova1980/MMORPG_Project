from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from .models import Response

@receiver(post_save, sender=Response)
def notify_ad_author(sender, instance, created, **kwargs):
    if created:
        ad_author = instance.ad.author
        if ad_author.email:
            send_mail(
                subject='Новый отклик на ваше объявление!',
                message=f'Пользователь {instance.author.username} оставил отклик на ваше объявление "{instance.ad.title}".\nТекст отклика: {instance.text}',
                from_email='mmorpg_board@site.com',
                recipient_list=[ad_author.email],
            )
