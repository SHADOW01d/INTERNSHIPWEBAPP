from django.urls import path
from .views import dashboard
from . import views


app_name = 'supervision'

urlpatterns = [
    path('dashboard/', dashboard, name='dashboard'),
    path('interns/', views.intern_list, name='intern_list'),
]