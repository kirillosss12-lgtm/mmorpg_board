from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.contrib.auth.models import User
from .models import Response, Newsletter

@receiver(post_save, sender=Response)
def notify_on_response(sender, instance, created, **kwargs):
    """Отправка писем при создании отклика и при его принятии."""
    if created:
        # Уведомление автору объявления о новом отклике
        post_author = instance.post.author
        if post_author.email:
            send_mail(
                subject=f'Новый отклик на объявление «{instance.post.title}»',
                message=(
                    f'Здравствуйте, {post_author.username}!\n\n'
                    f'Пользователь {instance.author.username} оставил отклик на ваше объявление '
                    f'«{instance.post.title}»:\n"{instance.text}"'
                ),
                from_email=None,
                recipient_list=[post_author.email],
            )
    elif instance.is_accepted:
        # Уведомление автору отклика о том, что его отклик принят
        resp_author = instance.author
        if resp_author.email:
            send_mail(
                subject=f'Ваш отклик на «{instance.post.title}» принят!',
                message=(
                    f'Здравствуйте, {resp_author.username}!\n\n'
                    f'Автор объявления «{instance.post.title}» принял ваш отклик.'
                ),
                from_email=None,
                recipient_list=[resp_author.email],
            )

@receiver(post_save, sender=Newsletter)
def send_newsletter_to_all(sender, instance, created, **kwargs):
    """Массовая новостная рассылка всем активным пользователям."""
    if created:
        emails = list(
            User.objects.filter(is_active=True)
            .exclude(email='')
            .values_list('email', flat=True)
        )
        if emails:
            send_mail(
                subject=instance.subject,
                message=instance.body,
                from_email=None,
                recipient_list=emails,
            )
