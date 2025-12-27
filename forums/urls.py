from django.urls import path
from . import views
app_name = 'forums'

urlpatterns = [
    path('', views.feed, name='feed'),
    path('create/', views.create_post, name='create_post'),
    path('post/<int:pk>/', views.post_detail, name='post_detail'),
    path('post/<int:pk>/edit/', views.edit_post, name='edit_post'),
    path('post/<int:pk>/delete/', views.delete_post, name='delete_post'),
    path('post/<int:pk>/like/', views.toggle_like, name='toggle_like'),
    # Для постов текущего пользователя
    path('my-posts/', views.user_posts, name='my_posts'),
    # Для постов конкретного пользователя
    path('user/<str:username>/posts/', views.user_posts, name='user_posts'),
    
]