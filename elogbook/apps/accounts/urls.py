from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('', views.home, name='home'),                  
    path('login/', views.custom_login, name='login'), 
    path('profile/', views.profile, name='profile'),
    path('dashboard/', views.dashboard, name='dashboard'),  
    path('submitassignment/<int:pk>/', views.submitassignment, name='submitassignment'),  

]
