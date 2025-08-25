from django.contrib import admin
from django.urls import path, include
from elogbook.apps.accounts.views import home

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('elogbook.apps.accounts.urls')),
    path('supervision/', include('elogbook.apps.supervision.urls')),  # ← ADD THIS
    path('', home, name='home'),
]