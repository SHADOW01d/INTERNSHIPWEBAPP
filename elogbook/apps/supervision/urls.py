# elogbook/apps/supervision/urls.py
from django.urls import path
from . import views

app_name = 'supervision'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),  # supervision:dashboard
]
