from django import template
from django.contrib.auth.models import User
from clubs.models import Notification

register = template.Library()

@register.simple_tag
def get_unread_notifications_count(user):
    """Получить количество непрочитанных уведомлений"""
    if not user or not user.is_authenticated:
        return 0
    
    # Вариант 1: Если у вас есть модель Notification
    try:
        return Notification.objects.filter(user=user, is_read=False).count()
    except:
        pass
    
    # Вариант 2: Если нет модели Notification, возвращаем 0
    return 0


@register.filter
def get_notifications(user):
    """Получить все уведомления пользователя"""
    if not user or not user.is_authenticated:
        return []
    
    try:
        return user.notifications.all()
    except:
        return []


@register.simple_tag
def get_user_clubs_count(user):
    """Получить количество клубов пользователя"""
    if not user or not user.is_authenticated:
        return 0
    
    try:
        return user.club_memberships.count()
    except:
        return 0