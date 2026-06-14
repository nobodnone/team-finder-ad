from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import CustomUser
from .validators import validate_github_url, validate_phone_number


class CustomUserForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ('name', 'surname', 'github_url', 'phone', 'avatar', 'about')
        widgets = {
            'about': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Расскажите о себе'}),
        }

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if phone:
            return validate_phone_number(phone)
        return phone

    def clean_github_url(self):
        url = self.cleaned_data.get('github_url')
        if url:
            return validate_github_url(url)
        return url


class CustomRegistrationForm(UserCreationForm):
    password = forms.CharField(label='Пароль', widget=forms.PasswordInput)

    class Meta:
        model = CustomUser
        fields = ('email', 'name', 'surname')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields.pop('username', None)
        self.fields.pop('password1', None)
        self.fields.pop('password2', None)

    def clean_email(self):
        email = self.cleaned_data['email']
        if CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError('Пользователь с таким email уже существует.')
        return email

    def save(self, commit=True):
        data = self.cleaned_data
        user = CustomUser.objects.create_user(
            email=data['email'],
            name=data['name'],
            surname=data['surname'],
            password=data['password'],
        )
        return user


class CustomAuthenticationForm(AuthenticationForm):
    email = forms.EmailField(label='Email', widget=forms.EmailInput(attrs={'autofocus': True}))
    password = forms.CharField(label='Пароль', strip=False, widget=forms.PasswordInput)

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)
        self.fields.pop('username', None)

    def clean(self):
        email = self.cleaned_data.get('email')
        password = self.cleaned_data.get('password')
        if email and password:
            self.user_cache = authenticate(username=email, password=password)
            if self.user_cache is None:
                raise forms.ValidationError('Неверные email или пароль.', code='invalid_login')
            if not self.user_cache.is_active:
                raise forms.ValidationError('Аккаунт деактивирован.', code='inactive')
        return self.cleaned_data

    def get_user(self):
        return self.user_cache
