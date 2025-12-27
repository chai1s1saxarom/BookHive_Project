from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Post, Comment, Like
from .forms import PostForm, CommentForm
from users.models import Friendship

def feed(request):
    """Лента постов с учетом видимости."""
    user = request.user
    
    if user.is_authenticated:
        # Получаем ID друзей пользователя
        friend_ids = Friendship.get_friend_ids(user)
        
        # Показываем: все публичные ИЛИ посты друзей с видимостью "friends" ИЛИ собственные посты
        posts = Post.objects.filter(
            Q(visibility='public') |
            Q(author__id__in=friend_ids, visibility='friends') |
            Q(author=user)
        ).distinct()
    else:
        # Для неавторизованных - только публичные
        posts = Post.objects.filter(visibility='public')
    
    # Сортировка по дате создания (новые первыми)
    posts = posts.order_by('-created_at')
    
    # Пагинация
    paginator = Paginator(posts, 10)  # 10 постов на странице
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'forums/feed.html', {
        'page_obj': page_obj,
        'posts': page_obj.object_list,
    })

@login_required
def create_post(request):
    """Создание нового поста."""
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, 'Пост успешно создан!')
            return redirect('forums:feed')
    else:
        form = PostForm()
    
    return render(request, 'forums/create_post.html', {'form': form})

@login_required
def edit_post(request, pk):
    """Редактирование поста."""
    post = get_object_or_404(Post, pk=pk, author=request.user)
    
    if request.method == 'POST':
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, 'Пост успешно обновлен!')
            return redirect('forums:post_detail', pk=post.pk)
    else:
        form = PostForm(instance=post)
    
    return render(request, 'forums/edit_post.html', {
        'form': form,
        'post': post,
    })

@login_required
def delete_post(request, pk):
    """Удаление поста."""
    post = get_object_or_404(Post, pk=pk, author=request.user)
    
    if request.method == 'POST':
        post.delete()
        messages.success(request, 'Пост успешно удален!')
        return redirect('forums:feed')
    
    return render(request, 'forums/delete_post.html', {'post': post})

def post_detail(request, pk):
    """Детальная страница поста с комментариями."""
    post = get_object_or_404(Post, pk=pk)
    
    # Проверяем права на просмотр
    if not post.can_view(request.user):
        messages.error(request, 'У вас нет доступа к этому посту.')
        return redirect('forums:feed')
    
    # Получаем комментарии
    comments = post.comments.all().order_by('created_at')
    
    # Проверка, лайкнул ли текущий пользователь пост
    is_liked = False
    if request.user.is_authenticated:
        is_liked = post.likes.filter(user=request.user).exists()
    
    # Обработка добавления комментария
    if request.method == 'POST' and request.user.is_authenticated:
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
            messages.success(request, 'Комментарий добавлен!')
            return redirect('forums:post_detail', pk=post.pk)
    else:
        comment_form = CommentForm()
    
    return render(request, 'forums/post_detail.html', {
        'post': post,
        'comments': comments,
        'comment_form': comment_form,
        'is_liked': is_liked,
    })

@login_required
def toggle_like(request, pk):
    """Постановка/снятие лайка."""
    post = get_object_or_404(Post, pk=pk)
    
    # Проверяем, может ли пользователь видеть пост
    if not post.can_view(request.user):
        messages.error(request, 'Вы не можете взаимодействовать с этим постом.')
        return redirect('forums:feed')
    
    like, created = Like.objects.get_or_create(post=post, user=request.user)
    
    if not created:
        like.delete()  # Если лайк уже был - убираем его
        messages.info(request, 'Лайк удален')
    else:
        messages.success(request, 'Посту поставлен лайк!')
    
    # Возвращаем на предыдущую страницу или на детали поста
    next_url = request.GET.get('next', 'forums:post_detail')
    if next_url == 'forums:post_detail':
        return redirect('forums:post_detail', pk=post.pk)
    return redirect(next_url)

# forums/views.py

@login_required
def my_posts(request):
    """Посты текущего пользователя."""
    posts = Post.objects.filter(author=request.user).order_by('-created_at')
    
    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'forums/my_posts.html', {
        'page_obj': page_obj,
        'profile_user': request.user,
    })

@login_required
def user_posts(request, username):
    """Посты конкретного пользователя."""
    from django.contrib.auth.models import User
    user_to_show = get_object_or_404(User, username=username)
    
    posts = Post.objects.filter(author=user_to_show)
    
    # Фильтруем посты в зависимости от прав просмотра
    if request.user != user_to_show:
        if request.user.is_authenticated:
            friend_ids = Friendship.get_friend_ids(request.user)
            posts = posts.filter(
                Q(visibility='public') |
                Q(visibility='friends', author__id__in=friend_ids)
            )
        else:
            posts = posts.filter(visibility='public')
    
    posts = posts.order_by('-created_at')
    
    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'forums/user_posts.html', {
        'page_obj': page_obj,
        'profile_user': user_to_show,
    })