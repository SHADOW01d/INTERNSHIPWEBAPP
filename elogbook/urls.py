from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from elogbook.apps.accounts.views import home

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('elogbook.apps.accounts.urls')),
    path('supervision/', include('elogbook.apps.supervision.urls')),
    path('', home, name='home'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)