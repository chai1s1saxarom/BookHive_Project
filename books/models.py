from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
import datetime

class Author(models.Model):
    """Автор книги, связанный с пользователем"""
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name='author_profile',
        null=True,  # Разрешить NULL для существующих записей
        blank=True  # Разрешить пустое значение в формах
    )
    name = models.CharField(max_length=200, verbose_name='Имя автора')
    bio = models.TextField(blank=True, verbose_name='Биография')
    photo_url = models.URLField(blank=True, verbose_name='Ссылка на фото')
    
    class Meta:
        verbose_name = 'Автор'
        verbose_name_plural = 'Авторы'
    
    def __str__(self):
        return self.name or (self.user.username if self.user else 'Анонимный автор')

class Book(models.Model):
    """Книга"""
    GENRE_CHOICES = [
        ('FICTION', 'Художественная литература'),
        ('SCIFI', 'Научная фантастика'),
        ('FANTASY', 'Фэнтези'),
        ('MYSTERY', 'Детектив'),
        ('ROMANCE', 'Роман'),
        ('HORROR', 'Ужасы'),
        ('HISTORY', 'История'),
        ('SCIENCE', 'Наука'),
        ('CHILDREN', 'Детская литература'),
    ]
    
    title = models.CharField(max_length=300, verbose_name='Название')
    author = models.ForeignKey(Author, on_delete=models.CASCADE, verbose_name='Автор')
    description = models.TextField(verbose_name='Описание')
    cover_url = models.URLField(blank=True, verbose_name='Ссылка на обложку')
    genre = models.CharField(max_length=20, choices=GENRE_CHOICES, verbose_name='Жанр')
    published_date = models.DateField(
        null=True, 
        blank=True, 
        verbose_name='Дата публикации',
        default=None  # Явно указываем None как значение по умолчанию
    )
    isbn = models.CharField(max_length=20, blank=True, verbose_name='ISBN')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    is_published = models.BooleanField(default=True, verbose_name='Опубликовано')
    
    class Meta:
        verbose_name = 'Книга'
        verbose_name_plural = 'Книги'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        return reverse('book_detail', args=[str(self.id)])