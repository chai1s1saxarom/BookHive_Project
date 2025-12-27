from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Count
from django.utils import timezone
from django.core.paginator import Paginator
from .models import Club, Discussion, Message, MessageReadStatus, Notification
from .forms import ClubForm, DiscussionForm, MessageForm, MessageEditForm, ClubInviteForm
from django.contrib.auth.models import User
def club_list(request):
    """Список всех клубов"""
    clubs = Club.objects.filter(is_public=True).order_by('-created_at')
    
    # Поиск
    search_query = request.GET.get('search', '')
    if search_query:
        clubs = clubs.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    # Фильтрация
    filter_by = request.GET.get('filter', 'all')
    if filter_by == 'my' and request.user.is_authenticated:
        clubs = clubs.filter(members=request.user)
    
    # Получаем клубы, в которых состоит пользователь
    user_clubs = []
    if request.user.is_authenticated:
        user_clubs = request.user.club_memberships.all()
    
    context = {
        'clubs': clubs,
        'user_clubs': user_clubs,
        'search_query': search_query,
        'filter_by': filter_by,
    }
    return render(request, 'clubs/club_list.html', context)

@login_required
def my_clubs(request):
    """Клубы, в которых состоит пользователь"""
    user_clubs = request.user.club_memberships.all()
    created_clubs = request.user.created_clubs.all()
    
    context = {
        'user_clubs': user_clubs,
        'created_clubs': created_clubs
    }
    return render(request, 'clubs/my_clubs.html', context)

@login_required
def club_detail(request, club_id):
    """Детальная страница клуба с обсуждениями"""
    club = get_object_or_404(Club, id=club_id)
    
    # Проверка доступа
    if not club.is_public and not club.is_member(request.user):
        messages.error(request, 'Этот клуб является приватным.')
        return redirect('club_list')
    
    is_member = club.is_member(request.user)
    
    # Получаем обсуждения с дополнительной информацией
    discussions = club.get_active_discussions()
    
    # Добавляем информацию о количестве сообщений и последнем сообщении
    for discussion in discussions:
        discussion.message_count = discussion.messages.count()
        discussion.last_message = discussion.messages.last()
        
        # Для авторизованных пользователей считаем непрочитанные сообщения
        if request.user.is_authenticated:
            try:
                read_status = MessageReadStatus.objects.get(
                    user=request.user,
                    discussion=discussion
                )
                last_read = read_status.last_read_at
                discussion.unread_count = discussion.messages.filter(
                    created_at__gt=last_read
                ).count()
            except MessageReadStatus.DoesNotExist:
                discussion.unread_count = discussion.message_count
        else:
            discussion.unread_count = 0
    
    # Создание нового обсуждения
    if request.method == 'POST' and 'create_discussion' in request.POST:
        if not is_member:
            messages.error(request, 'Вы должны быть участником клуба, чтобы создавать обсуждения.')
        else:
            form = DiscussionForm(request.POST)
            if form.is_valid():
                discussion = form.save(commit=False)
                discussion.club = club
                discussion.created_by = request.user
                discussion.save()
                messages.success(request, 'Обсуждение успешно создано!')
                return redirect('discussion_detail', club_id=club.id, discussion_id=discussion.id)
    
    # Отправка приглашения
    if request.method == 'POST' and 'invite_member' in request.POST:
        if club.created_by != request.user:
            messages.error(request, 'Только создатель клуба может приглашать участников.')
        else:
            invite_form = ClubInviteForm(request.POST)
            if invite_form.is_valid():
                username = invite_form.cleaned_data['username']
                invite_message = invite_form.cleaned_data['message']
                # Здесь должна быть логика отправки приглашения
                messages.info(request, f'Приглашение отправлено пользователю {username}')
    
    discussion_form = DiscussionForm() if is_member else None
    invite_form = ClubInviteForm() if club.created_by == request.user else None
    
    # Общая статистика
    total_messages = Message.objects.filter(discussion__club=club).count()
    last_activity = club.created_at
    if discussions.exists():
        last_activity = max(discussions.first().last_message_at, last_activity)
    
    context = {
        'club': club,
        'discussions': discussions,
        'is_member': is_member,
        'discussion_form': discussion_form,
        'invite_form': invite_form,
        'members': club.members.all().select_related('profile'),
        'total_members': club.members.count(),
        'total_messages': total_messages,
        'last_activity': last_activity,
    }
    return render(request, 'clubs/club_detail.html', context)

@login_required
def discussion_detail(request, club_id, discussion_id):
    """Детальная страница обсуждения с сообщениями"""
    club = get_object_or_404(Club, id=club_id)
    discussion = get_object_or_404(Discussion, id=discussion_id, club=club)
    
    # Проверка доступа
    if not club.is_member(request.user):
        messages.error(request, 'Вы должны быть участником клуба, чтобы просматривать обсуждения.')
        return redirect('club_detail', club_id=club.id)
    
    # Получаем сообщения с пагинацией
    messages_list = discussion.get_messages()
    paginator = Paginator(messages_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Форма для отправки сообщения
    message_form = MessageForm()
    
    if request.method == 'POST':
        if 'send_message' in request.POST:
            message_form = MessageForm(request.POST)
            if message_form.is_valid():
                message = message_form.save(commit=False)
                message.discussion = discussion
                message.author = request.user
                
                # Обработка ответа на сообщение
                reply_to_id = message_form.cleaned_data.get('reply_to_id')
                if reply_to_id:
                    try:
                        reply_to = Message.objects.get(id=reply_to_id, discussion=discussion)
                        message.reply_to = reply_to
                    except Message.DoesNotExist:
                        pass
                
                message.save()
                
                # Обновляем время последнего сообщения в обсуждении
                discussion.last_message_at = timezone.now()
                discussion.save()
                
                # Создаем уведомления для участников
                create_message_notifications(discussion, message, request.user)
                
                messages.success(request, 'Сообщение отправлено!')
                return redirect('discussion_detail', club_id=club.id, discussion_id=discussion.id)
    
    # Помечаем обсуждение как прочитанное
    discussion.mark_as_read(request.user)
    
    context = {
        'club': club,
        'discussion': discussion,
        'page_obj': page_obj,
        'message_form': message_form,
        'is_member': True,
    }
    return render(request, 'clubs/discussion_detail.html', context)


@login_required
def create_club(request):
    """Создать новый клуб"""
    if request.method == 'POST':
        form = ClubForm(request.POST)
        if form.is_valid():
            club = form.save(commit=False)
            club.created_by = request.user
            club.save()
            club.members.add(request.user)  # Создатель автоматически становится участником
            messages.success(request, f'Клуб "{club.name}" успешно создан!')
            return redirect('club_detail', club_id=club.id)
    else:
        form = ClubForm()
    
    return render(request, 'clubs/create_club.html', {'form': form})


@login_required
def join_club(request, club_id):
    """Присоединиться к клубу"""
    club = get_object_or_404(Club, id=club_id)
    
    if not club.is_member(request.user):
        if club.is_public:
            club.add_member(request.user)
            messages.success(request, f'Вы успешно присоединились к клубу "{club.name}"!')
        else:
            # Для приватных клубов создаем запрос на вступление
            messages.info(request, f'Запрос на вступление в клуб "{club.name}" отправлен создателю.')
    else:
        messages.info(request, f'Вы уже являетесь участником клуба "{club.name}"')
    
    return redirect('club_detail', club_id=club.id)


@login_required
def leave_club(request, club_id):
    """Покинуть клуб"""
    club = get_object_or_404(Club, id=club_id)
    
    if club.is_member(request.user):
        if club.created_by == request.user:
            messages.error(request, 'Вы не можете покинуть клуб, который создали.')
        else:
            club.remove_member(request.user)
            messages.success(request, f'Вы покинули клуб "{club.name}"')
    else:
        messages.info(request, f'Вы не являетесь участником клуба "{club.name}"')
    
    return redirect('club_list')


@login_required
def edit_message(request, message_id):
    """Редактирование сообщения"""
    message = get_object_or_404(Message, id=message_id, author=request.user)
    
    if request.method == 'POST':
        form = MessageEditForm(request.POST, instance=message)
        if form.is_valid():
            form.save()
            messages.success(request, 'Сообщение обновлено!')
            return redirect('discussion_detail', 
                          club_id=message.discussion.club.id,
                          discussion_id=message.discussion.id)
    else:
        form = MessageEditForm(instance=message)
    
    context = {
        'form': form,
        'message': message,
        'club': message.discussion.club,
        'discussion': message.discussion,
    }
    return render(request, 'clubs/edit_message.html', context)


@login_required
def delete_message(request, message_id):
    """Удаление сообщения"""
    message = get_object_or_404(Message, id=message_id)
    
    if not message.can_delete(request.user):
        messages.error(request, 'У вас нет прав для удаления этого сообщения.')
        return redirect('discussion_detail',
                       club_id=message.discussion.club.id,
                       discussion_id=message.discussion.id)
    
    if request.method == 'POST':
        message.is_active = False
        message.save()
        messages.success(request, 'Сообщение удалено!')
        return redirect('discussion_detail',
                       club_id=message.discussion.club.id,
                       discussion_id=message.discussion.id)
    
    context = {
        'message': message,
        'club': message.discussion.club,
        'discussion': message.discussion,
    }
    return render(request, 'clubs/delete_message.html', context)


@login_required
def get_new_messages(request, discussion_id):
    """AJAX endpoint для получения новых сообщений"""
    discussion = get_object_or_404(Discussion, id=discussion_id)
    
    if not discussion.club.is_member(request.user):
        return JsonResponse({'error': 'Доступ запрещен'}, status=403)
    
    # Получаем ID последнего полученного сообщения
    last_message_id = request.GET.get('last_message_id', 0)
    
    # Получаем новые сообщения
    new_messages = discussion.messages.filter(
        id__gt=last_message_id,
        is_active=True
    ).order_by('created_at')
    
    # Форматируем сообщения для JSON
    messages_data = []
    for msg in new_messages:
        messages_data.append({
            'id': msg.id,
            'author': {
                'id': msg.author.id,
                'username': msg.author.username,
                'full_name': msg.author.get_full_name(),
                'avatar_url': msg.author.profile.profile_picture.url if hasattr(msg.author, 'profile') and msg.author.profile.profile_picture else None,
            },
            'content': msg.content,
            'created_at': msg.created_at.strftime('%H:%M %d.%m.%Y'),
            'reply_to': {
                'id': msg.reply_to.id if msg.reply_to else None,
                'author': msg.reply_to.author.username if msg.reply_to else None,
                'content_preview': msg.reply_to.content[:50] + '...' if msg.reply_to and msg.reply_to.content else None,
            } if msg.reply_to else None,
            'can_edit': msg.can_edit(request.user),
            'can_delete': msg.can_delete(request.user),
        })
    
    # Обновляем статус прочтения
    discussion.mark_as_read(request.user)
    
    return JsonResponse({
        'messages': messages_data,
        'has_more': new_messages.count() > 0
    })

@login_required
def notifications(request):
    """Страница уведомлений"""
    user_notifications = request.user.notifications.all()
    
    context = {
        'notifications': user_notifications,
        'unread_count': Notification.get_unread_count(request.user)
    }
    return render(request, 'clubs/notifications.html', context)


@login_required
def mark_notification_as_read(request, notification_id=None):
    """Пометить уведомление как прочитанное"""
    if notification_id:
        # Пометить конкретное уведомление
        Notification.mark_as_read(request.user, notification_id)
    else:
        # Пометить все уведомления
        Notification.mark_all_as_read(request.user)
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'unread_count': Notification.get_unread_count(request.user)
        })
    
    messages.success(request, 'Уведомления помечены как прочитанные')
    return redirect('notifications')


@login_required
def delete_notification(request, notification_id):
    """Удалить уведомление"""
    notification = get_object_or_404(Notification, id=notification_id, user=request.user)
    
    if request.method == 'POST':
        notification.delete()
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'unread_count': Notification.get_unread_count(request.user)
            })
        
        messages.success(request, 'Уведомление удалено')
        return redirect('notifications')
    
    return redirect('notifications')


@login_required
def clear_all_notifications(request):
    """Удалить все уведомления"""
    if request.method == 'POST':
        request.user.notifications.all().delete()
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': True, 'unread_count': 0})
        
        messages.success(request, 'Все уведомления удалены')
    
    return redirect('notifications')


def create_message_notifications(discussion, message, sender):
    """Создание уведомлений о новом сообщении"""
    # Получаем всех участников клуба кроме отправителя
    members = discussion.club.members.exclude(id=sender.id)
    
    for member in members:
        # Создаем уведомление о новом сообщении
        Notification.objects.create(
            user=member,
            notification_type='new_message',
            title=f'Новое сообщение в "{discussion.title}"',
            message=f'{sender.username}: {message.content[:100]}...',
            related_club=discussion.club,
            related_discussion=discussion,
            related_message=message
        )
    
    # Если это ответ на сообщение, уведомляем автора оригинального сообщения
    if message.reply_to and message.reply_to.author != sender:
        Notification.objects.create(
            user=message.reply_to.author,
            notification_type='new_reply',
            title=f'Ответ на ваше сообщение',
            message=f'{sender.username} ответил(а) на ваше сообщение в "{discussion.title}"',
            related_club=discussion.club,
            related_discussion=discussion,
            related_message=message
        )
    
    # Если в сообщении есть упоминания (@username), создаем уведомления
    import re
    mentions = re.findall(r'@(\w+)', message.content)
    for username in mentions:
        try:
            mentioned_user = User.objects.get(username=username)
            if mentioned_user != sender and mentioned_user in members:
                Notification.objects.create(
                    user=mentioned_user,
                    notification_type='mention',
                    title=f'Вас упомянули в "{discussion.title}"',
                    message=f'{sender.username} упомянул(а) вас в сообщении',
                    related_club=discussion.club,
                    related_discussion=discussion,
                    related_message=message
                )
        except User.DoesNotExist:
            pass


@login_required
def pin_discussion(request, discussion_id):
    """Закрепить обсуждение"""
    discussion = get_object_or_404(Discussion, id=discussion_id)
    
    # Проверяем права (только автор обсуждения или создатель клуба)
    if not (discussion.created_by == request.user or discussion.club.created_by == request.user):
        messages.error(request, 'У вас нет прав для закрепления этого обсуждения.')
        return redirect('discussion_detail', club_id=discussion.club.id, discussion_id=discussion.id)
    
    discussion.is_pinned = True
    discussion.save()
    messages.success(request, 'Обсуждение закреплено!')
    
    return redirect('discussion_detail', club_id=discussion.club.id, discussion_id=discussion.id)


@login_required
def unpin_discussion(request, discussion_id):
    """Открепить обсуждение"""
    discussion = get_object_or_404(Discussion, id=discussion_id)
    
    # Проверяем права (только автор обсуждения или создатель клуба)
    if not (discussion.created_by == request.user or discussion.club.created_by == request.user):
        messages.error(request, 'У вас нет прав для открепления этого обсуждения.')
        return redirect('discussion_detail', club_id=discussion.club.id, discussion_id=discussion.id)
    
    discussion.is_pinned = False
    discussion.save()
    messages.success(request, 'Обсуждение откреплено!')
    
    return redirect('discussion_detail', club_id=discussion.club.id, discussion_id=discussion.id)

# Вспомогательные функции
def create_message_notifications(discussion, message, sender):
    """Создание уведомлений о новом сообщении"""
    # Получаем всех участников клуба кроме отправителя
    members = discussion.club.members.exclude(id=sender.id)
    
    for member in members:
        Notification.objects.create(
            user=member,
            notification_type='new_message',
            title=f'Новое сообщение в "{discussion.title}"',
            message=f'{sender.username}: {message.content[:100]}...',
            related_club=discussion.club,
            related_discussion=discussion,
            related_message=message
        )
    
    # Если это ответ на сообщение, уведомляем автора оригинального сообщения
    if message.reply_to and message.reply_to.author != sender:
        Notification.objects.create(
            user=message.reply_to.author,
            notification_type='new_reply',
            title=f'Ответ на ваше сообщение в "{discussion.title}"',
            message=f'{sender.username} ответил(а) на ваше сообщение',
            related_club=discussion.club,
            related_discussion=discussion,
            related_message=message
        )