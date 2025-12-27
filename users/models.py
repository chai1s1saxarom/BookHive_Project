from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

class UserProfile(models.Model):
    """Расширенная модель профиля пользователя"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(max_length=500, blank=True)
    location = models.CharField(max_length=100, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    phone_number = models.CharField(max_length=20, blank=True)
    website = models.URLField(blank=True)
    
    def __str__(self):
        return f"{self.user.username} Profile"
    
    @property
    def full_name(self):
        """Полное имя пользователя"""
        return self.user.get_full_name() or self.user.username
    
    def get_friends(self):
        """Получить всех принятых друзей пользователя"""
        friendships = Friendship.objects.filter(
            (models.Q(sender=self.user) | models.Q(receiver=self.user)) & 
            models.Q(status='accepted')
        )
        friends = []
        for friendship in friendships:
            if friendship.sender == self.user:
                friends.append(friendship.receiver)
            else:
                friends.append(friendship.sender)
        return friends
    
    def get_friend_ids(self):
        """Получить ID всех принятых друзей пользователя"""
        friendships = Friendship.objects.filter(
            (models.Q(sender=self.user) | models.Q(receiver=self.user)) & 
            models.Q(status='accepted')
        )
        friend_ids = []
        for friendship in friendships:
            if friendship.sender == self.user:
                friend_ids.append(friendship.receiver.id)
            else:
                friend_ids.append(friendship.sender.id)
        return friend_ids
    
    def get_pending_sent_requests(self):
        """Получить отправленные и ожидающие запросы на дружбу"""
        return Friendship.objects.filter(sender=self.user, status='pending')
    
    def get_pending_received_requests(self):
        """Получить полученные и ожидающие запросы на дружбу"""
        return Friendship.objects.filter(receiver=self.user, status='pending')


class Friendship(models.Model):
    """Модель дружбы между пользователями"""
    STATUS_CHOICES = [
        ('pending', 'Ожидание'),
        ('accepted', 'Принята'),
        ('rejected', 'Отклонена'),
        ('blocked', 'Заблокирована'),
    ]
    
    sender = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='sent_friend_requests'
    )
    receiver = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='received_friend_requests'
    )
    status = models.CharField(
        max_length=10, 
        choices=STATUS_CHOICES, 
        default='pending'
    )
    message = models.TextField(blank=True, null=True, verbose_name="Сообщение к запросу")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['sender', 'receiver']  # Нельзя создать дублирующие запросы
        ordering = ['-created_at']
        verbose_name = 'Дружба'
        verbose_name_plural = 'Дружбы'
    
    def __str__(self):
        return f"{self.sender.username} → {self.receiver.username}: {self.get_status_display()}"
    
    def accept(self):
        """Принять запрос на дружбу"""
        self.status = 'accepted'
        self.save()
    
    def reject(self):
        """Отклонить запрос на дружбу"""
        self.status = 'rejected'
        self.save()
    
    def cancel(self):
        """Отменить запрос на дружбу (только для отправителя)"""
        self.status = 'rejected'
        self.save()
    
    def block(self):
        """Заблокировать пользователя"""
        self.status = 'blocked'
        self.save()
    
    def unblock(self):
        """Разблокировать пользователя"""
        # При разблокировке статус меняется на rejected или pending в зависимости от ситуации
        self.status = 'rejected'
        self.save()
    
    @classmethod
    def are_friends(cls, user1, user2):
        """Проверка, являются ли два пользователя друзьями"""
        return cls.objects.filter(
            models.Q(sender=user1, receiver=user2) | 
            models.Q(sender=user2, receiver=user1),
            status='accepted'
        ).exists()
    
    @classmethod
    def get_friend_ids(cls, user):
        """Получить список ID друзей пользователя"""
        friendships = cls.objects.filter(
            (models.Q(sender=user) | models.Q(receiver=user)) & 
            models.Q(status='accepted')
        )
        friend_ids = []
        for friendship in friendships:
            if friendship.sender == user:
                friend_ids.append(friendship.receiver.id)
            else:
                friend_ids.append(friendship.sender.id)
        return friend_ids
    
    @classmethod
    def get_friendship(cls, user1, user2):
        """Получить объект дружбы между двумя пользователями"""
        try:
            return cls.objects.get(
                models.Q(sender=user1, receiver=user2) | 
                models.Q(sender=user2, receiver=user1)
            )
        except cls.DoesNotExist:
            return None
    
    @classmethod
    def get_friendship_status(cls, user1, user2):
        """Получить статус дружбы между двумя пользователями"""
        friendship = cls.get_friendship(user1, user2)
        return friendship.status if friendship else None


class Feedback(models.Model):
    """Модель обратной связи от пользователей"""
    STATUS_CHOICES = [
        ('new', 'Новое'),
        ('in_progress', 'В обработке'),
        ('completed', 'Завершено'),
        ('rejected', 'Отклонено'),
    ]
    
    CATEGORY_CHOICES = [
        ('bug', 'Ошибка/Баг'),
        ('suggestion', 'Предложение'),
        ('question', 'Вопрос'),
        ('complaint', 'Жалоба'),
        ('other', 'Другое'),
    ]
    
    user = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='feedbacks'
    )
    email = models.EmailField()
    name = models.CharField(max_length=100, blank=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='suggestion')
    subject = models.CharField(max_length=200)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Поля для ответа администратора
    admin_response = models.TextField(blank=True)
    responded_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='responded_feedbacks'
    )
    responded_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Обратная связь'
        verbose_name_plural = 'Обратная связь'
    
    def __str__(self):
        return f"Обратная связь от {self.email}: {self.subject}"
    
    def mark_as_responded(self, admin_user, response_text):
        """Отметить обратную связь как отвеченную"""
        self.status = 'completed'
        self.admin_response = response_text
        self.responded_by = admin_user
        self.responded_at = timezone.now()
        self.save()


# Сигналы для автоматического создания профиля
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()