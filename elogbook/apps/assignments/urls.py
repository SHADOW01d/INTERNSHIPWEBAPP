# assignments/urls.py
from django.urls import path
from . import views


urlpatterns = [
    path('index-assigment/', views.index, name='index'), # <-- THIS LINE IS CRUCIAL
    # path('login/', views.custom_login, name='login'), # <-- THIS LINE IS CRUCIAL
    path('my-assignments/', views.intern_assignments, name='intern_assignments'),

    # path('assignment/<int:assignment_id>/submit/', views.submit_assignment, name='submit_assignment'),
    # path('supervisor/', views.supervisor_dashboard, name='supervisor_dashboard'),
    # path('supervisor/assignment/create/', views.create_assignment, name='create_assignment'),
    # path('supervisor/assignment/<int:assignment_id>/update/', views.update_assignment, name='update_assignment'),
    # path('supervisor/assignment/<int:assignment_id>/delete/', views.delete_assignment, name='delete_assignment'),
    # path('supervisor/assignment/<int:assignment_id>/review/', views.review_submission, name='review_submission'),
]