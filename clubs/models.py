from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Club(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField()
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_clubs')
    members = models.ManyToManyField(User, related_name='club_memberships', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_public = models.BooleanField(default=True)
    
    def __str__(self):
        return self.name
    
    def add_member(self, user):
        self.members.add(user)
    
    def remove_member(self, user):
        self.members.remove(user)
    
    def is_member(self, user):
        return self.members.filter(id=user.id).exists()
    
    def get_active_discussions(self):
        """Получить активные обсуждения в клубе"""
        return self.discussions.filter(is_active=True).order_by('-last_message_at')
    
    class Meta:
        ordering = ['-created_at']


class Discussion(models.Model):
    """Обсуждение/тема в клубе"""
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name='discussions')
    title = models.CharField(max_length=200)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_discussions')
    created_at = models.DateTimeField(auto_now_add=True)
    last_message_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    is_pinned = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.title} ({self.club.name})"
    
    def get_messages(self):
        return self.messages.filter(is_active=True).order_by('created_at')
    
    def get_unread_count(self, user):
        """Количество непрочитанных сообщений для пользователя"""
        return self.messages.filter(
            created_at__gt=user.message_reads.filter(discussion=self).last_read_at
            if user.message_reads.filter(discussion=self).exists() 
            else timezone.make_aware(timezone.datetime.min)
        ).count()
    
    def mark_as_read(self, user):
        """Отметить все сообщения как прочитанные"""
        read_status, created = MessageReadStatus.objects.get_or_create(
            user=user,
            discussion=self
        )
        read_status.last_read_at = timezone.now()
        read_status.save()
    
    class Meta:
        ordering = ['-is_pinned', '-last_message_at']


class Message(models.Model):
    """Сообщение в обсуждении"""
    discussion = models.ForeignKey(Discussion, on_delete=models.CASCADE, related_name='messages')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='messages')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    reply_to = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='replies')
    
    def __str__(self):
        return f"{self.author.username}: {self.content[:50]}"
    
    def get_replies(self):
        return self.replies.filter(is_active=True).order_by('created_at')
    
    def can_edit(self, user):
        """Проверка, может ли пользователь редактировать сообщение"""
        return self.author == user
    
    def can_delete(self, user):
        """Проверка, может ли пользователь удалить сообщение"""
        return self.author == user or self.discussion.club.created_by == user
    
    class Meta:
        ordering = ['created_at']


class MessageReadStatus(models.Model):
    """Статус прочтения сообщений пользователем"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='message_reads')
    discussion = models.ForeignKey(Discussion, on_delete=models.CASCADE, related_name='read_statuses')
    last_read_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['user', 'discussion']


class Notification(models.Model):
    """Уведомления для пользователей"""
    NOTIFICATION_TYPES = [
        ('new_message', 'Новое сообщение'),
        ('new_reply', 'Ответ на сообщение'),
        ('club_invite', 'Приглашение в клуб'),
        ('mention', 'Упоминание'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    related_club = models.ForeignKey(Club, on_delete=models.CASCADE, null=True, blank=True)
    related_discussion = models.ForeignKey(Discussion, on_delete=models.CASCADE, null=True, blank=True)
    related_message = models.ForeignKey(Message, on_delete=models.CASCADE, null=True, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username}: {self.title}"
    
    class Meta:
        ordering = ['-created_at']
    
    @classmethod
    def mark_all_as_read(cls, user):
        """Пометить все уведомления пользователя как прочитанные"""
        return cls.objects.filter(user=user, is_read=False).update(is_read=True)
    
    @classmethod
    def mark_as_read(cls, user, notification_id=None):
        """Пометить конкретное уведомление или все как прочитанные"""
        if notification_id:
            try:
                notification = cls.objects.get(id=notification_id, user=user)
                notification.is_read = True
                notification.save()
                return 1
            except cls.DoesNotExist:
                return 0
        else:
            return cls.objects.filter(user=user, is_read=False).update(is_read=True)
    
    @classmethod
    def get_unread_count(cls, user):
        """Получить количество непрочитанных уведомлений"""
        return cls.objects.filter(user=user, is_read=False).count()
    
    @classmethod
    def create_notification(cls, user, notification_type, title, message, **kwargs):
        """Создать новое уведомление"""
        return cls.objects.create(
            user=user,
            notification_type=notification_type,
            title=title,
            message=message,
            related_club=kwargs.get('related_club'),
            related_discussion=kwargs.get('related_discussion'),
            related_message=kwargs.get('related_message')
        )