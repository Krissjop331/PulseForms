# accounts/urls.py
from django.urls import path
from django.urls import path
from .views import register, login_view, profile, logout_view

urlpatterns = [
    path('login/', login_view, name='login'),
    path('register/', register, name='register'),
    path('profile/', profile, name='profile'),
    path('logout/', logout_view, name='logout'),
]