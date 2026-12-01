"""
Resolutor de URLs mínimo, solo para renderizar las plantillas públicas en la
build estática de GitHub Pages (scripts/build_gh_pages.py).

Los nombres de las URLs coinciden con los de la app real; las vistas nunca
se ejecutan, porque el sitio publicado no tiene backend.
"""
from django.http import HttpResponse
from django.urls import path


def _not_implemented(request):  # pragma: no cover - solo para resolver nombres
    return HttpResponse('Sitio estático: sin backend.', status=404)


urlpatterns = [
    path('', _not_implemented, name='home'),
    path('accounts/login/', _not_implemented, name='login'),
    path('accounts/register/', _not_implemented, name='register'),
    path('politica-de-cookies/', _not_implemented, name='cookie_policy'),
]
