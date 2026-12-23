from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView

from . import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('accounts/', include('allauth.urls')),
    path('trips/', include('trips.urls')),
    path('', views.home, name='home'),
    path('robots.txt', TemplateView.as_view(template_name='robots.txt', content_type='text/plain')),
    path('sitemap.xml', TemplateView.as_view(template_name='sitemap.xml', content_type='application/xml')),
    path('politica-de-cookies/', TemplateView.as_view(template_name='public/politica_cookies.html'), name='cookie_policy'),
    # Ficheros de verificación de Google Search Console (google<TOKEN>.html)
    re_path(r'^google(?P<filename>[a-f0-9]+\.html)$',
            views.google_site_verification_file,
            name='google_site_verification'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
