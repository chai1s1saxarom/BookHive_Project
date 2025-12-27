from django.contrib import admin
from django.contrib.auth.models import User
from .models import Club
from django.utils.html import format_html
from django.urls import reverse


class ClubMemberInline(admin.TabularInline):
    """Inline для отображения участников клуба"""
    model = User.club_memberships.through
    extra = 1
    verbose_name = "Участник"
    verbose_name_plural = "Участники клуба"
    
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        """Фильтрация пользователей для выбора"""
        if db_field.name == "user":
            kwargs["queryset"] = User.objects.filter(is_active=True).order_by('username')
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


@admin.register(Club)
class SimpleClubAdmin(admin.ModelAdmin):
    """Простая админка для управления клубами"""
    list_display = ('name', 'created_by', 'is_public', 'member_count', 'created_at', 'view_link')
    list_filter = ('is_public', 'created_at')
    search_fields = ('name', 'description', 'created_by__username')
    readonly_fields = ('created_at',)
    fields = ('name', 'description', 'created_by', 'is_public', 'created_at')
    
    inlines = [ClubMemberInline]
    
    def member_count(self, obj):
        """Показывает количество участников"""
        return obj.members.count()
    member_count.short_description = 'Участников'
    
    def view_link(self, obj):
        """Ссылка для просмотра клуба на сайте"""
        url = reverse('club_detail', args=[obj.id])
        return format_html('<a href="{}" target="_blank">👁️ Просмотреть клуб</a>', url)
    view_link.short_description = 'Просмотр на сайте'
    
    # Простые действия
    actions = ['make_clubs_public', 'make_clubs_private']
    
    def make_clubs_public(self, request, queryset):
        queryset.update(is_public=True)
        self.message_user(request, "Выбранные клубы стали публичными")
    make_clubs_public.short_description = "Сделать публичными"
    
    def make_clubs_private(self, request, queryset):
        queryset.update(is_public=False)
        self.message_user(request, "Выбранные клубы стали приватными")
    make_clubs_private.short_description = "Сделать приватными"


# Чтобы не показывать ненужные модели в админке:
admin.site.unregister(User)  # если User зарегистрирован в другом приложении
# или закомментируйте регистрацию других моделей