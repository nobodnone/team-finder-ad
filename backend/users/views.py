from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, PasswordChangeView
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView

from core.constants import USERS_PER_PAGE, GITHUB_URL_PREFIX
from projects.models import Project
from .forms import CustomAuthenticationForm, CustomRegistrationForm, CustomUserForm
from .models import CustomUser


def profile(request, user_id):
    profile_user = get_object_or_404(CustomUser, id=user_id)
    projects = Project.objects.filter(owner=profile_user)
    is_owner = request.user.is_authenticated and request.user.id == user_id
    if not is_owner:
        projects = projects.filter(status='open')

    paginator = Paginator(projects, USERS_PER_PAGE)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'user': profile_user,
        'page_obj': page_obj,
    }
    return render(request, 'users/user-details.html', context)


def user_list(request):
    users = CustomUser.objects.filter(is_active=True)
    paginator = Paginator(users, USERS_PER_PAGE)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'users/participants.html', {'participants': page_obj, 'page_obj': page_obj})


@login_required
def edit_profile(request):
    user = request.user
    if request.method == 'POST':
        form = CustomUserForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль успешно обновлён!')
            return redirect(reverse('users:profile', kwargs={'user_id': user.id}))
        messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        form = CustomUserForm(instance=user)

    return render(request, 'users/edit_profile.html', {'form': form})


class RegistrationView(CreateView):
    form_class = CustomRegistrationForm
    template_name = 'users/register.html'
    success_url = reverse_lazy('projects:list')

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        return redirect(self.success_url)


class CustomLoginView(LoginView):
    authentication_form = CustomAuthenticationForm
    template_name = 'users/login.html'
    success_url = reverse_lazy('projects:list')

    def form_valid(self, form):
        user = form.get_user()
        if user is not None and user.is_active:
            login(self.request, user)
            return super().form_valid(form)
        form.add_error(None, 'Не удалось авторизоваться. Проверьте данные.')
        return self.form_invalid(form)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['request'] = self.request
        return kwargs


@login_required
def custom_logout(request):
    logout(request)
    return redirect('projects:list')
