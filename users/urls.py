from django.urls import path
from django.contrib.auth import views as auth_views
from . import views


urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('user/<str:username>/', views.user_detail, name='user_detail'),
    
    # Сброс пароля (опционально)
    path('password-reset/', 
         auth_views.PasswordResetView.as_view(
             template_name='users/password_reset.html'
         ), 
         name='password_reset'),
    path('password-reset/done/', 
         auth_views.PasswordResetDoneView.as_view(
             template_name='users/password_reset_done.html'
         ), 
         name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/', 
         auth_views.PasswordResetConfirmView.as_view(
             template_name='users/password_reset_confirm.html'
         ), 
         name='password_reset_confirm'),
    path('password-reset-complete/', 
         auth_views.PasswordResetCompleteView.as_view(
             template_name='users/password_reset_complete.html'
         ), 
         name='password_reset_complete'),

    # Обратная связь
    path('feedback/', views.feedback_view, name='feedback'),
    path('feedback/my/', views.my_feedback, name='my_feedback'),
    path('feedback/admin/', views.feedback_admin, name='feedback_admin'),
    path('feedback/<int:pk>/', views.feedback_detail, name='feedback_detail'),

    # Дружба
    path('friends/', views.friends_list, name='friends_list'),
    path('friends/requests/', views.friend_requests, name='friend_requests'),
    path('friends/send/', views.send_friend_request, name='send_friend_request'),
    path('friends/respond/<int:pk>/<str:action>/', views.respond_friend_request, name='respond_friend_request'),
    path('friends/cancel/<int:pk>/', views.cancel_friend_request, name='cancel_friend_request'),
    path('friends/remove/<int:user_id>/', views.remove_friend, name='remove_friend'),
    path('friends/search/', views.search_users, name='search_users'),
    

]