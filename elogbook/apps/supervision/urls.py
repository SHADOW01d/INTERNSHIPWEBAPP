from django.urls import path
from .views import dashboard

app_name = 'supervision'

urlpatterns = [
    path('dashboard/', dashboard, name='dashboard'),
]