from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView

from . import views
from trips import views as trip_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('accounts/', include('allauth.urls')),
    path('trips/', include('trips.urls')),
    path('', views.home, name='home'),
    # Página pública de viaje compartible (indexable, SEO + compartir)
    path('viaje/<slug:slug>/', trip_views.public_trip, name='public_trip'),
    # Guías de destino indexables (SEO)
    path('guias/', trip_views.guides_index, name='guides_index'),
    path('guias/<slug:slug>/', trip_views.guide_detail, name='guide_detail'),
    path('robots.txt', views.robots_txt, name='robots_txt'),
    path('sitemap.xml', views.sitemap_xml, name='sitemap_xml'),
    path('politica-de-cookies/', TemplateView.as_view(template_name='public/politica_cookies.html'), name='cookie_policy'),
    # Ficheros de verificación de Google Search Console (google<TOKEN>.html)
    re_path(r'^google(?P<filename>[a-f0-9]+\.html)$',
            views.google_site_verification_file,
            name='google_site_verification'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
