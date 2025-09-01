from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('elogbook.apps.accounts.urls')),
    path('supervision/', include('elogbook.apps.supervision.urls')),
    path('logbook/', include('elogbook.apps.logbook.urls')),
    path('', RedirectView.as_view(url='/accounts/dashboard/', permanent=False)),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)