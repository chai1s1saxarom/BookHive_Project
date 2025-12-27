from django.urls import path
from . import views


urlpatterns = [
    # Публичные страницы
    path('', views.home, name='home'),
    path('books/', views.book_list, name='book_list'),
    path('books/<int:book_id>/', views.book_detail, name='book_detail'),
    
    # Авторские страницы (требуют авторизации)
    path('my-books/', views.my_books, name='my_books'),
    path('books/add/', views.add_book, name='add_book'),
    path('books/<int:book_id>/edit/', views.edit_book, name='edit_book'),
    path('books/<int:book_id>/delete/', views.delete_book, name='delete_book'),
    path('register-author/', views.register_author, name='register_author'),
    
    # AJAX действия
    path('books/<int:book_id>/toggle-publish/', views.toggle_book_publish, name='toggle_book_publish'),
]