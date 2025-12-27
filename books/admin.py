# admin.py
from django.contrib import admin
from django.utils.html import format_html
from .models import Author, Book

@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'short_bio', 'photo_preview', 'book_count')
    list_filter = ('user__is_active',)
    search_fields = ('name', 'bio', 'user__username', 'user__email')
    list_select_related = ('user',)
    fieldsets = (
        ('Основная информация', {
            'fields': ('user', 'name', 'bio')
        }),
        ('Медиа', {
            'fields': ('photo_url', 'photo_preview'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('photo_preview', 'book_count')
    
    def short_bio(self, obj):
        """Сокращенная биография для отображения в списке"""
        return obj.bio[:100] + '...' if len(obj.bio) > 100 else obj.bio
    short_bio.short_description = 'Краткая биография'
    
    def photo_preview(self, obj):
        """Предпросмотр фото в админке"""
        if obj.photo_url:
            return format_html('<img src="{}" width="50" height="50" style="object-fit: cover; border-radius: 5px;" />', obj.photo_url)
        return 'Нет фото'
    photo_preview.short_description = 'Фото'
    
    def book_count(self, obj):
        """Количество книг автора"""
        return obj.book_set.count()
    book_count.short_description = 'Количество книг'

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'genre_display', 'published_date', 'is_published', 'cover_preview')
    list_filter = ('genre', 'is_published', 'published_date', 'author')
    search_fields = ('title', 'description', 'author__name', 'isbn')
    list_editable = ('is_published',)
    date_hierarchy = 'published_date'
    list_per_page = 25
    actions = ['publish_selected', 'unpublish_selected']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'author', 'description', 'genre')
        }),
        ('Детали публикации', {
            'fields': ('published_date', 'isbn', 'is_published')
        }),
        ('Медиа', {
            'fields': ('cover_url', 'cover_preview'),
            'classes': ('collapse',)
        }),
        ('Системная информация', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at', 'cover_preview')
    
    def genre_display(self, obj):
        """Человекочитаемое отображение жанра"""
        return dict(Book.GENRE_CHOICES).get(obj.genre, obj.genre)
    genre_display.short_description = 'Жанр'
    
    def cover_preview(self, obj):
        """Предпросмотр обложки в админке"""
        if obj.cover_url:
            return format_html(
                '<img src="{}" width="80" height="120" style="object-fit: cover; border: 1px solid #ddd;" />',
                obj.cover_url
            )
        return 'Нет обложки'
    cover_preview.short_description = 'Обложка'
    
    def publish_selected(self, request, queryset):
        """Действие: опубликовать выбранные книги"""
        updated = queryset.update(is_published=True)
        self.message_user(request, f'{updated} книг(и) опубликовано.')
    publish_selected.short_description = 'Опубликовать выбранные книги'
    
    def unpublish_selected(self, request, queryset):
        """Действие: снять с публикации выбранные книги"""
        updated = queryset.update(is_published=False)
        self.message_user(request, f'{updated} книг(и) снято с публикации.')
    unpublish_selected.short_description = 'Снять с публикации выбранные книги'
    
    def get_queryset(self, request):
        """Оптимизация запросов"""
        return super().get_queryset(request).select_related('author')