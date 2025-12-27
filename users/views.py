from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.contrib.auth.models import User
from .forms import UserRegisterForm, UserLoginForm, UserUpdateForm, UserProfileForm
from .models import UserProfile
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator
from django.db.models import Q
from .models import UserProfile, Feedback
from .forms import UserProfileForm, FeedbackForm, AdminResponseForm
from django.utils import timezone 
from .models import UserProfile, Feedback, Friendship
from .forms import UserProfileForm, FeedbackForm, AdminResponseForm, FriendRequestForm, SearchUsersForm

from django.contrib.auth.forms import UserCreationForm

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Регистрация прошла успешно!')
            return redirect('users:login')
    else:
        form = UserCreationForm()
    return render(request, 'users/register.html', {'form': form})

@login_required
def profile(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль обновлен!')
            return redirect('users:profile')
    else:
        form = UserProfileForm(instance=profile)
    
    return render(request, 'users/profile.html', {'form': form})

def register_view(request):
    """Регистрация нового пользователя"""
    if request.user.is_authenticated:
        return redirect('club_list')
    
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.username}! Регистрация прошла успешно.')
            return redirect('club_list')
    else:
        form = UserRegisterForm()
    
    return render(request, 'users/register.html', {'form': form})


def login_view(request):
    """Вход в систему"""
    if request.user.is_authenticated:
        return redirect('club_list')
    
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f'Добро пожаловать, {user.username}!')
                next_url = request.GET.get('next', 'club_list')
                return redirect(next_url)
    else:
        form = UserLoginForm()
    
    return render(request, 'users/login.html', {'form': form})


@login_required
def logout_view(request):
    """Выход из системы"""
    logout(request)
    messages.info(request, 'Вы успешно вышли из системы.')
    return redirect('club_list')


@login_required
def profile_view(request):
    """Просмотр и редактирование профиля"""
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)
    
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = UserProfileForm(request.POST, request.FILES, instance=profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Ваш профиль успешно обновлен!')
            return redirect('profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = UserProfileForm(instance=profile)
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form
    }
    return render(request, 'users/profile.html', context)


@login_required
def user_detail(request, username):
    """Публичный профиль пользователя"""
    user = get_object_or_404(User, username=username)
    try:
        profile = user.profile
    except UserProfile.DoesNotExist:
        profile = None
    
    context = {
        'profile_user': user,
        'profile': profile
    }
    return render(request, 'users/user_detail.html', context)

def feedback_view(request):
    """Представление для отправки обратной связи"""
    if request.method == 'POST':
        form = FeedbackForm(request.POST, user=request.user)
        if form.is_valid():
            feedback = form.save(commit=False)
            if request.user.is_authenticated:
                feedback.user = request.user
            feedback.save()
            messages.success(request, 'Спасибо за ваше сообщение! Мы рассмотрим его в ближайшее время.')
            return redirect('users:feedback')
    else:
        form = FeedbackForm(user=request.user)
    
    return render(request, 'users/feedback.html', {'form': form})

@login_required
def my_feedback(request):
    """Просмотр своих отправленных обратных связей"""
    feedbacks = Feedback.objects.filter(
        Q(user=request.user) | Q(email=request.user.email)
    ).order_by('-created_at')
    
    paginator = Paginator(feedbacks, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'users/my_feedback.html', {'page_obj': page_obj})

def is_staff_user(user):
    """Проверка, является ли пользователь администратором"""
    return user.is_staff or user.is_superuser

@login_required
@user_passes_test(is_staff_user)
def feedback_admin(request):
    """Админка для управления обратной связью"""
    status_filter = request.GET.get('status', 'new')
    search_query = request.GET.get('q', '')
    
    feedbacks = Feedback.objects.all()
    
    if status_filter and status_filter != 'all':
        feedbacks = feedbacks.filter(status=status_filter)
    
    if search_query:
        feedbacks = feedbacks.filter(
            Q(email__icontains=search_query) |
            Q(name__icontains=search_query) |
            Q(subject__icontains=search_query) |
            Q(message__icontains=search_query)
        )
    
    feedbacks = feedbacks.order_by('-created_at')
    
    paginator = Paginator(feedbacks, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'users/feedback_admin.html', {
        'page_obj': page_obj,
        'status_filter': status_filter,
        'search_query': search_query,
    })

@login_required
@user_passes_test(is_staff_user)
def feedback_detail(request, pk):
    """Детальный просмотр и ответ на обратную связь"""
    feedback = get_object_or_404(Feedback, pk=pk)
    
    if request.method == 'POST':
        form = AdminResponseForm(request.POST, instance=feedback)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.responded_by = request.user
            feedback.responded_at = timezone.now()
            feedback.save()
            
            # TODO: Здесь можно добавить отправку email пользователю
            
            messages.success(request, 'Ответ успешно отправлен.')
            return redirect('users:feedback_admin')
    else:
        form = AdminResponseForm(instance=feedback)
    
    return render(request, 'users/feedback_detail.html', {
        'feedback': feedback,
        'form': form,
    })

@login_required
def friends_list(request):
    """Список друзей пользователя"""
    profile = request.user.profile
    friends = profile.get_friends()
    
    return render(request, 'users/friends_list.html', {
        'friends': friends,
    })

@login_required
def friend_requests(request):
    """Запросы на дружбу"""
    profile = request.user.profile
    received_requests = profile.get_pending_received_requests()
    sent_requests = profile.get_pending_sent_requests()
    
    return render(request, 'users/friend_requests.html', {
        'received_requests': received_requests,
        'sent_requests': sent_requests,
    })

@login_required
def send_friend_request(request):
    """Отправка запроса на дружбу"""
    if request.method == 'POST':
        form = FriendRequestForm(request.POST, sender=request.user)
        if form.is_valid():
            friend_request = form.save(commit=False)
            friend_request.sender = request.user
            friend_request.save()
            messages.success(request, 'Запрос на дружбу отправлен!')
            return redirect('users:friends_list')
    else:
        form = FriendRequestForm(sender=request.user)
    
    return render(request, 'users/send_friend_request.html', {'form': form})

@login_required
def respond_friend_request(request, pk, action):
    """Ответ на запрос на дружбу (принять/отклонить)"""
    friend_request = get_object_or_404(Friendship, pk=pk, receiver=request.user)
    
    if action == 'accept':
        friend_request.accept()
        messages.success(request, f'Вы теперь друзья с {friend_request.sender.username}!')
    elif action == 'reject':
        friend_request.reject()
        messages.info(request, 'Запрос на дружбу отклонен.')
    else:
        messages.error(request, 'Неверное действие.')
    
    return redirect('users:friend_requests')

@login_required
def cancel_friend_request(request, pk):
    """Отмена отправленного запроса на дружбу"""
    friend_request = get_object_or_404(Friendship, pk=pk, sender=request.user)
    friend_request.cancel()
    messages.info(request, 'Запрос на дружбу отменен.')
    return redirect('users:friend_requests')

@login_required
def remove_friend(request, user_id):
    """Удаление из друзей"""
    user_to_remove = get_object_or_404(User, id=user_id)
    friendship = Friendship.get_friendship(request.user, user_to_remove)
    
    if friendship and friendship.status == 'accepted':
        friendship.delete()  # Удаляем запись о дружбе
        messages.info(request, f'{user_to_remove.username} удален из друзей.')
    else:
        messages.error(request, 'Пользователь не найден в списке друзей.')
    
    return redirect('users:friends_list')

@login_required
def search_users(request):
    """Поиск пользователей"""
    form = SearchUsersForm(request.GET or None)
    users = User.objects.exclude(id=request.user.id)
    
    if form.is_valid():
        username = form.cleaned_data.get('username')
        first_name = form.cleaned_data.get('first_name')
        last_name = form.cleaned_data.get('last_name')
        
        if username:
            users = users.filter(username__icontains=username)
        if first_name:
            users = users.filter(first_name__icontains=first_name)
        if last_name:
            users = users.filter(last_name__icontains=last_name)
    
    # Добавляем информацию о статусе дружбы для каждого пользователя
    users_with_status = []
    for user in users:
        friendship = Friendship.get_friendship(request.user, user)
        status = friendship.status if friendship else 'no_request'
        users_with_status.append({
            'user': user,
            'friendship_status': status,
            'friendship': friendship,
        })
    
    paginator = Paginator(users_with_status, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'users/search_users.html', {
        'form': form,
        'page_obj': page_obj,
    })