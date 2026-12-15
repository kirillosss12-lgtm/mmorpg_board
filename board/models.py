import random
from django.db import models
from django.contrib.auth.models import User

class OneTimeCode(models.Model):
    """Одноразовый код подтверждения регистрации на email."""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    @staticmethod
    def generate_code():
        return str(random.randint(100000, 999999))

class Post(models.Model):
    """Объявление на доске MMORPG."""
    CATEGORIES = [
        ('TANK', 'Танки'),
        ('HEAL', 'Хилы'),
        ('DD', 'ДД'),
        ('MERCHANT', 'Торговцы'),
        ('GUILDMASTER', 'Гилдмастеры'),
        ('QUESTGIVER', 'Квестгиверы'),
        ('BLACKSMITH', 'Кузнецы'),
        ('LEATHERWORKER', 'Кожевники'),
        ('ALCHEMIST', 'Зельевары'),
        ('SPELLMASTER', 'Мастера заклинаний'),
    ]

    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts', verbose_name='Автор')
    title = models.CharField(max_length=255, verbose_name='Заголовок')
    category = models.CharField(max_length=20, choices=CATEGORIES, verbose_name='Категория')
    content = models.TextField(verbose_name='Текст объявления (с картинками и видео)')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Объявление'
        verbose_name_plural = 'Объявления'

    def __str__(self):
        return f'[{self.get_category_display()}] {self.title}'

class Response(models.Model):
    """Отклик на объявление."""
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='responses', verbose_name='Объявление')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='responses', verbose_name='Автор отклика')
    text = models.TextField(verbose_name='Текст отклика')
    is_accepted = models.BooleanField(default=False, verbose_name='Принят')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата отклика')

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Отклик'
        verbose_name_plural = 'Отклики'

    def __str__(self):
        return f'Отклик от {self.author} на "{self.post.title}"'

class Newsletter(models.Model):
    """Новостная рассылка пользователям (создаётся администратором/менеджером)."""
    subject = models.CharField(max_length=255, verbose_name='Тема рассылки')
    body = models.TextField(verbose_name='Текст рассылки')
    sent_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата отправки')

    class Meta:
        verbose_name = 'Новостная рассылка'
        verbose_name_plural = 'Новостные рассылки'

    def __str__(self):
        return self.subject
