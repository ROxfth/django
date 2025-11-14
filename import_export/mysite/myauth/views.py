from django.contrib.auth.decorators import login_required, permission_required, user_passes_test
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.models import User
from django.contrib.auth.views import LogoutView
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import TemplateView, CreateView, ListView, DetailView, UpdateView
from django.utils.translation import gettext_lazy as _, ngettext

from .forms import ProfileForm
from .models import Profile


class HelloView(View):
    welcome_message = _('welcome hello world')

    def get(self, request: HttpRequest) -> HttpResponse:
        items_str = request.GET.get('items') or 0
        items = int(items_str)
        products_line = ngettext(
            'one product',
            '{count} products',
            items
        )
        products_line = products_line.format(count=items)
        return HttpResponse(
            f"<h1>{self.welcome_message}</h1>"
            f"\n<h2>{products_line}</h2>",
        )


class AboutMeView(LoginRequiredMixin, View):
    def get(self, request: HttpRequest) -> HttpResponse:
        profile = request.user.profile
        form = ProfileForm(instance=profile)
        context = {'form': form, 'profile': profile}
        return render(request, 'myauth/about-me.html', context=context)

    def post(self, request: HttpRequest) -> HttpResponse:
        profile = request.user.profile
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('accounts:about-me')
        context = {'form': form, 'profile': profile}
        return render(request, 'myauth/about-me.html', context=context)


class UsersListView(ListView):
    model = User
    template_name = 'myauth/users_list.html'
    context_object_name = 'users'


class ProfileDetailView(DetailView):
    template_name = 'myauth/profile_detail.html'

    def get_object(self):
        return get_object_or_404(User, pk=self.kwargs['user_pk'])


class ProfileUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Profile
    form_class = ProfileForm
    template_name = 'myauth/profile_update.html'

    def get_object(self):
        return get_object_or_404(Profile, user__pk=self.kwargs['user_pk'])

    def test_func(self):
        return self.request.user.is_staff or self.request.user.pk == self.kwargs['user_pk']

    def get_success_url(self):
        return reverse('accounts:profile_detail', kwargs={'user_pk': self.kwargs['user_pk']})


class RegisterView(CreateView):
    """Создание и регистрация нового пользователя"""
    form_class = UserCreationForm  # валидация данных внутри формы UserCreationForm
    template_name = 'myauth/register.html'
    success_url = reverse_lazy('accounts:about-me')

    def form_valid(self, form):
        """Автоматическая аутентификация пользователя"""
        response = super().form_valid(form)
        Profile.objects.create(user=self.object)  # модель пользователя
        username = form.cleaned_data.get('username')
        password = form.cleaned_data.get('password1')
        user = authenticate(
            self.request,
            username=username,
            password=password,
        )
        login(request=self.request, user=user)
        return response


def login_view(request: HttpRequest) -> HttpResponse:
    """Аутентификация пользователя"""
    if request.method == 'GET':
        if request.user.is_authenticated:
            return redirect('/admin/')

        return render(request, 'myauth/login.html')

    username = request.POST['username']
    password = request.POST['password']

    user = authenticate(request, username=username, password=password)
    if user is not None:
        login(request, user)
        return redirect('/admin/')

    return render(request, 'myauth/login.html', {'error': 'Invalid username or password.'})


class MyLogoutView(LogoutView):
    """Разлогинивание пользователя через GET запрос"""
    next_page = reverse_lazy('accounts:login')


@user_passes_test(lambda u: u.is_superuser)
def set_cookie_view(request: HttpRequest) -> HttpResponse:
    """Установка настроек куки"""
    response = HttpResponse('Cookie set')
    response.set_cookie('fizz', 'buzz', max_age=3600)  # max_age=3600 в сек
    return response


def get_cookie_view(request: HttpRequest) -> HttpResponse:
    """Чтение куки"""
    value = request.COOKIES.get('fizz', 'default value')
    return HttpResponse(f'Cookie value: {value!r}')


@permission_required('accounts.view_profile', raise_exception=True)
def set_session_view(request: HttpRequest) -> HttpResponse:
    """Создание сессии пользователя"""
    request.session['foobar'] = 'spameggs'
    return HttpResponse('Session set')


@login_required
def get_session_view(request: HttpRequest) -> HttpResponse:
    """Получение сессии"""
    value = request.session.get('foobar', 'default')
    return HttpResponse(f'Session value: {value!r}')


class FooBarView(View):
    def get(self, request: HttpRequest) -> JsonResponse:
        return JsonResponse({'foo': 'bar', 'spam': 'eggs'})
