from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden, JsonResponse
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Book, Author
from .forms import BookForm, AuthorForm

def home(request):
    """Главная страница с последними книгами"""
    books = Book.objects.filter(is_published=True).order_by('-created_at')[:8]
    featured_books = Book.objects.filter(is_published=True).order_by('?')[:4]  # случайные книги
    
    context = {
        'books': books,
        'featured_books': featured_books,
        'genres': dict(Book.GENRE_CHOICES),
    }
    return render(request, 'books/home.html', context)

def book_list(request):
    """Список всех опубликованных книг"""
    books_list = Book.objects.filter(is_published=True).order_by('-created_at')
    
    # Поиск
    query = request.GET.get('q')
    if query:
        books_list = books_list.filter(
            Q(title__icontains=query) | 
            Q(author__name__icontains=query) |
            Q(description__icontains=query)
        )
    
    # Фильтрация по жанру
    genre = request.GET.get('genre')
    if genre:
        books_list = books_list.filter(genre=genre)
    
    # Пагинация
    paginator = Paginator(books_list, 12)
    page_number = request.GET.get('page')
    books = paginator.get_page(page_number)
    
    context = {
        'books': books,
        'genres': dict(Book.GENRE_CHOICES),
        'query': query or '',
        'selected_genre': genre or '',
    }
    return render(request, 'books/book_list.html', context)

def book_detail(request, book_id):
    """Детальная страница книги"""
    book = get_object_or_404(Book, id=book_id, is_published=True)
    context = {
        'book': book,
        'genres': dict(Book.GENRE_CHOICES),
    }
    return render(request, 'books/book_detail.html', context)

@login_required
def my_books(request):
    """Страница с книгами текущего пользователя (если он автор)"""
    # Проверяем, является ли пользователь автором
    try:
        author = Author.objects.get(user=request.user)
        books = Book.objects.filter(author=author).order_by('-created_at')
        
        # Статистика
        total_books = books.count()
        published_books = books.filter(is_published=True).count()
        unpublished_books = total_books - published_books
        
        context = {
            'author': author,
            'books': books,
            'total_books': total_books,
            'published_books': published_books,
            'unpublished_books': unpublished_books,
        }
        return render(request, 'books/my_books.html', context)
    except Author.DoesNotExist:
        messages.info(request, 'Вы не являетесь автором. Зарегистрируйтесь как автор, чтобы добавлять книги.')
        return redirect('register_author')

@login_required
def add_book(request):
    """Добавление новой книги"""
    # Проверяем, является ли пользователь автором
    try:
        author = Author.objects.get(user=request.user)
    except Author.DoesNotExist:
        messages.error(request, 'Вы должны быть зарегистрированным автором для добавления книг')
        return redirect('register_author')
    
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save(commit=False)
            book.author = author  # Привязываем книгу к автору
            book.save()
            messages.success(request, 'Книга успешно добавлена!')
            return redirect('book_detail', book_id=book.id)
    else:
        form = BookForm(initial={'author': author})
    
    context = {
        'form': form,
        'title': 'Добавить новую книгу',
        'action': 'add',
    }
    return render(request, 'books/book_form.html', context)

@login_required
def edit_book(request, book_id):
    """Редактирование книги"""
    book = get_object_or_404(Book, id=book_id)
    
    # Проверяем, является ли пользователь автором этой книги
    try:
        author = Author.objects.get(user=request.user)
        if book.author != author:
            messages.error(request, 'Вы можете редактировать только свои книги')
            return redirect('my_books')
    except Author.DoesNotExist:
        messages.error(request, 'Вы не являетесь автором')
        return redirect('book_list')
    
    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, 'Книга успешно обновлена!')
            return redirect('book_detail', book_id=book.id)
    else:
        form = BookForm(instance=book)
    
    context = {
        'form': form,
        'title': 'Редактировать книгу',
        'book': book,
        'action': 'edit',
    }
    return render(request, 'books/book_form.html', context)

@login_required
def delete_book(request, book_id):
    """Удаление книги"""
    book = get_object_or_404(Book, id=book_id)
    
    # Проверяем, является ли пользователь автором этой книги
    try:
        author = Author.objects.get(user=request.user)
        if book.author != author:
            messages.error(request, 'Вы можете удалять только свои книги')
            return redirect('my_books')
    except Author.DoesNotExist:
        messages.error(request, 'Вы не являетесь автором')
        return redirect('book_list')
    
    if request.method == 'POST':
        book_title = book.title
        book.delete()
        messages.success(request, f'Книга "{book_title}" успешно удалена!')
        return redirect('my_books')
    
    context = {
        'book': book,
    }
    return render(request, 'books/book_confirm_delete.html', context)

@login_required
def register_author(request):
    """Регистрация пользователя как автора"""
    # Проверяем, не является ли уже автором
    if hasattr(request.user, 'author_profile'):
        messages.info(request, 'Вы уже зарегистрированы как автор')
        return redirect('my_books')
    
    if request.method == 'POST':
        form = AuthorForm(request.POST)
        if form.is_valid():
            author = form.save(commit=False)
            author.user = request.user
            author.save()
            messages.success(request, 'Вы успешно зарегистрировались как автор! Теперь вы можете добавлять книги.')
            return redirect('my_books')
    else:
        # Предзаполняем имя из профиля пользователя
        initial_data = {
            'name': request.user.get_full_name() or request.user.username,
        }
        form = AuthorForm(initial=initial_data)
    
    context = {
        'form': form,
    }
    return render(request, 'books/register_author.html', context)

@login_required
def toggle_book_publish(request, book_id):
    """Включение/выключение публикации книги (AJAX)"""
    book = get_object_or_404(Book, id=book_id)
    
    # Проверяем права
    try:
        author = Author.objects.get(user=request.user)
        if book.author != author:
            return JsonResponse({'success': False, 'error': 'Нет прав'})
    except Author.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Вы не автор'})
    
    # Меняем статус
    book.is_published = not book.is_published
    book.save()
    
    return JsonResponse({
        'success': True,
        'is_published': book.is_published,
        'message': 'Статус обновлен'
    })