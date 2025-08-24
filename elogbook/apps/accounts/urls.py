# elogbook/apps/accounts/urls.py
from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('', views.home, name='home'),                   # GET /accounts/
    path('login/', views.custom_login, name='login'), 
    path('profile/', views.profile, name='profile'),
 # GET/POST /accounts/login/
    path('dashboard/', views.dashboard, name='dashboard'),  # GET /accounts/dashboard/
]
