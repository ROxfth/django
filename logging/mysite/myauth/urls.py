from django.contrib.auth.views import LoginView
from django.urls import path

from .views import (
    get_cookie_view,
    set_cookie_view,
    set_session_view,
    get_session_view,
    MyLogoutView,
    AboutMeView,
    RegisterView,
    FooBarView,
    UsersListView,
    ProfileDetailView,
    ProfileUpdateView,
    HelloView,
)

app_name = 'accounts'

urlpatterns = [
    path(
        'login/',
        LoginView.as_view(
            template_name='myauth/login.html',
            redirect_authenticated_user=True,  # если юзер залогинен форма входа не будет появляться
        ),
        name='login',
    ),
    path('hello/', HelloView.as_view(), name='hello'),

    path('logout/', MyLogoutView.as_view(), name='logout'),
    path('about-me/', AboutMeView.as_view(), name='about-me'),
    path('register/', RegisterView.as_view(), name='register'),  # n=sam, john, nick p=a@NSLRyfdAy4NBj

    path('cookie/get/', get_cookie_view, name='cookie_get'),
    path('cookie/set/', set_cookie_view, name='cookie_set'),

    path('session/set/', set_session_view, name='session_set'),
    path('session/get/', get_session_view, name='session_get'),

    path('foo-bar', FooBarView.as_view(), name='foo-bar'),

    path('users/', UsersListView.as_view(), name='users_list'),
    path('users/<int:user_pk>/', ProfileDetailView.as_view(), name='profile_detail'),
    path('users/<int:user_pk>/update/', ProfileUpdateView.as_view(), name='profile_update'),
]
