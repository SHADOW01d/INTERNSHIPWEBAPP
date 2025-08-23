# elogbook/urls.py (project-level)
from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect

urlpatterns = [
    path('admin/', admin.site.urls),

    # accounts app
    path('accounts/', include(('elogbook.apps.accounts.urls', 'accounts'), namespace='accounts')),

    # supervision app
    path('supervision/', include(('elogbook.apps.supervision.urls', 'supervision'), namespace='supervision')),

    # ... other app includes ...
    path('', lambda request: redirect('accounts:home')),
]
