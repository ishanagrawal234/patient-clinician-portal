"""
Root URL configuration for the PCP project.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect


def home_redirect(request):
    """Redirect root URL to dashboard (if logged in) or login."""
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    return redirect('accounts:login')


urlpatterns = [
    # Django admin
    path('django-admin/', admin.site.urls),

    # Home redirect
    path('', home_redirect, name='home'),

    # App URLs
    path('accounts/', include('apps.accounts.urls')),
    path('dashboard/', include('apps.core.urls')),
    path('chat/', include('apps.chatbot.urls')),
    path('clinicians/', include('apps.clinicians.urls')),
    path('appointments/', include('apps.appointments.urls')),
    path('notifications/', include('apps.notifications.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Customize admin site
admin.site.site_header = 'PCP Administration'
admin.site.site_title = 'PCP Admin'
admin.site.index_title = 'Patient Clinical Portal — Administration'
