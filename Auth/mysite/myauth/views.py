from django.http import HttpRequest, HttpResponse
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.urls import reverse
from django.views import View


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


def logout_view(request: HttpRequest) -> HttpResponse:
    """Разлогинивание пользователя"""
    logout(request)
    return redirect(reverse('myauth:login'))


class MyLogoutView(View):
    """Разлогинивание пользователя через GET запрос"""
    def get(self, request):
        logout(request)
        return redirect('myauth:login')


def set_cookie_view(request: HttpRequest) -> HttpResponse:
    """Установка настроек куки"""
    response = HttpResponse('Cookie set')
    response.set_cookie('fizz', 'buzz', max_age=3600)  # max_age=3600 в сек
    return response


def get_cookie_view(request: HttpRequest) -> HttpResponse:
    """Чтение куки"""
    value = request.COOKIES.get('fizz', 'default value')
    return HttpResponse(f'Cookie value: {value!r}')


def set_session_view(request: HttpRequest) -> HttpResponse:
    """Создание сессии пользователя"""
    request.session['foobar'] = 'spameggs'
    return HttpResponse('Session set')


def get_session_view(request: HttpRequest) -> HttpResponse:
    """Получение сессии"""
    value = request.session.get('foobar', 'default')
    return HttpResponse(f'Session value: {value!r}')
