from django.urls import path
from . import views


urlpatterns = [
    path('', views.club_list, name='club_list'),
    path('create/', views.create_club, name='create_club'),
    path('join/<int:club_id>/', views.join_club, name='join_club'),
    path('leave/<int:club_id>/', views.leave_club, name='leave_club'),
    
    # Клубы и обсуждения
    path('club/<int:club_id>/', views.club_detail, name='club_detail'),
    path('club/<int:club_id>/discussion/<int:discussion_id>/', 
         views.discussion_detail, name='discussion_detail'),
    path('my-clubs/', views.my_clubs, name='my_clubs'), 
    # Сообщения
    path('message/<int:message_id>/edit/', views.edit_message, name='edit_message'),
    path('message/<int:message_id>/delete/', views.delete_message, name='delete_message'),
    
    # AJAX endpoints
    path('discussion/<int:discussion_id>/new-messages/', 
         views.get_new_messages, name='get_new_messages'),
    path('discussion/<int:discussion_id>/pin/', views.pin_discussion, name='pin_discussion'),
    path('discussion/<int:discussion_id>/unpin/', views.unpin_discussion, name='unpin_discussion'),
    # Уведомления
    path('notifications/', views.notifications, name='notifications'),
    path('notifications/mark-read/', views.mark_notification_as_read, name='mark_notifications_read'),
    path('notifications/mark-read/<int:notification_id>/', views.mark_notification_as_read, name='mark_notification_read'),
    path('notifications/delete/<int:notification_id>/', views.delete_notification, name='delete_notification'),
    path('notifications/clear-all/', views.clear_all_notifications, name='clear_all_notifications'),
]