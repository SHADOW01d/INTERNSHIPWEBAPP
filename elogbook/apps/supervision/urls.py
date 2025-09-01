from django.urls import path
from .views import dashboard
from . import views


from.import views
app_name = 'supervision'

urlpatterns = [
    path('dashboard/', dashboard, name='dashboard'),
    path('view_submittedTask/<int:pk>/', views.view_submittedTasks, name='view_submittedTask'),

    path('interns/', views.intern_list, name='intern_list'),
]