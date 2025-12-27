from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.core.exceptions import ValidationError
from .models import UserProfile, Feedback, Friendship
from django.db.models import Q

class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'example@mail.com'
        })
    )
    first_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Иван'
        })
    )
    last_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Иванов'
        })
    )
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'ivan123'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Пароль'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Подтвердите пароль'})
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Этот email уже зарегистрирован.')
        return email
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if len(username) < 3:
            raise forms.ValidationError('Имя пользователя должно содержать минимум 3 символа.')
        return username


class UserLoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Имя пользователя'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Пароль'
        })
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'Имя пользователя'


class UserUpdateForm(forms.ModelForm):
    email = forms.EmailField(required=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
        }


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['bio', 'location', 'birth_date', 'phone_number', 'website', 'profile_picture']
        widgets = {
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'birth_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
            'website': forms.URLInput(attrs={'class': 'form-control'}),
        }

from django import forms
from django.contrib.auth.models import User
from .models import UserProfile, Feedback

class UserProfileForm(forms.ModelForm):
    """Форма для редактирования профиля"""
    class Meta:
        model = UserProfile
        fields = ['bio', 'location', 'birth_date', 'phone_number', 'website', 'profile_picture']
        widgets = {
            'birth_date': forms.DateInput(attrs={'type': 'date'}),
            'bio': forms.Textarea(attrs={'rows': 4}),
        }

class FeedbackForm(forms.ModelForm):
    """Форма обратной связи"""
    class Meta:
        model = Feedback
        fields = ['name', 'email', 'category', 'subject', 'message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 6, 'placeholder': 'Опишите вашу проблему или предложение...'}),
            'subject': forms.TextInput(attrs={'placeholder': 'Краткое описание'}),
            'name': forms.TextInput(attrs={'placeholder': 'Ваше имя'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Ваш email'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Для авторизованных пользователей заполняем некоторые поля автоматически
        if self.user and self.user.is_authenticated:
            self.fields['email'].initial = self.user.email
            self.fields['name'].initial = self.user.get_full_name() or self.user.username
            # Скрываем поля, которые заполняются автоматически
            self.fields['email'].widget.attrs['readonly'] = True
            self.fields['name'].widget.attrs['readonly'] = True

class AdminResponseForm(forms.ModelForm):
    """Форма ответа администратора на обратную связь"""
    class Meta:
        model = Feedback
        fields = ['status', 'admin_response']
        widgets = {
            'admin_response': forms.Textarea(attrs={'rows': 6, 'placeholder': 'Ваш ответ пользователю...'}),
        }

class FriendRequestForm(forms.ModelForm):
    """Форма для отправки запроса на дружбу"""
    class Meta:
        model = Friendship
        fields = ['receiver', 'message']
        widgets = {
            'message': forms.Textarea(attrs={
                'rows': 3, 
                'placeholder': 'Напишите сообщение (необязательно)'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        self.sender = kwargs.pop('sender', None)
        super().__init__(*args, **kwargs)
        
        # Фильтруем список пользователей, исключая себя и уже существующие запросы
        if self.sender:
            # Используем Q для сложных запросов
            existing_requests = Friendship.objects.filter(
                Q(sender=self.sender) | Q(receiver=self.sender)  # ← Здесь исправление
            ).values_list('sender', 'receiver')
            
            # Получаем всех пользователей, кроме себя
            users = User.objects.exclude(id=self.sender.id)
            
            # Исключаем пользователей, с которыми уже есть запросы
            excluded_ids = set()
            for sender_id, receiver_id in existing_requests:
                if sender_id == self.sender.id:
                    excluded_ids.add(receiver_id)
                elif receiver_id == self.sender.id:
                    excluded_ids.add(sender_id)
            
            users = users.exclude(id__in=excluded_ids)
            self.fields['receiver'].queryset = users

class SearchUsersForm(forms.Form):
    """Форма поиска пользователей"""
    username = forms.CharField(
        max_length=100, 
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Имя пользователя'})
    )
    first_name = forms.CharField(
        max_length=100, 
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Имя'})
    )
    last_name = forms.CharField(
        max_length=100, 
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Фамилия'})
    )