from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.template.loader import render_to_string

from poketrip.cache import cache_public_html


@cache_public_html(ttl=300)
def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    from trips.guides import GUIDES
    from trips.views import example_public_trip
    return render(request, 'public/home.html', {
        'featured_guides': GUIDES[:3],
        'guide_count': len(GUIDES),
        'example_trip': example_public_trip(),
    })


def _public_url(request):
    """URL absoluta pública para ficheros indexables (robots, sitemap)."""
    from django.conf import settings
    domain = settings.SITE_DOMAIN
    if domain.startswith('localhost') or domain.startswith('127.0.0.1'):
        # Entornos locales: no hay dominio público real que declarar.
        return ''
    return f"{settings.SITE_PROTOCOL}://{domain}"


def robots_txt(request):
    """robots.txt con la línea Sitemap solo si hay dominio público."""
    url = _public_url(request)
    body = render_to_string('robots.txt', {'site_url_line': (
        f'Sitemap: {url}/sitemap.xml' if url else '')})
    return HttpResponse(body, content_type='text/plain')


def sitemap_xml(request):
    """sitemap.xml de las páginas públicas indexables.

    Incluye la home, la política de cookies y cada viaje marcado como
    público por su propietario (/viaje/<slug>/).
    """
    url = _public_url(request)
    from django.utils import timezone
    lastmod = timezone.localdate().isoformat()
    public_trips = []
    guides = []
    if url:
        from trips.models import Trip
        from trips.guides import GUIDES
        public_trips = list(
            Trip.objects.filter(is_public=True)
            .exclude(public_slug__isnull=True)
            .order_by('-start_date')
            .values_list('public_slug', flat=True)[:1000]
        )
        guides = [
            {'slug': g['slug'], 'cover': g['cover'], 'title': g['h1']}
            for g in GUIDES
        ]
    body = render_to_string('sitemap.xml', {
        'site_url': url,
        'public_trips': public_trips,
        'guides': guides,
        'lastmod': lastmod,
    })
    return HttpResponse(body, content_type='application/xml')


def google_site_verification_file(request, filename):
    """Sirve los ficheros de verificación de Google Search Console.

    Google emite ficheros tipo ``google<TOKEN>.html`` cuyo contenido debe
    ser ``google-site-verification: <nombre-del-fichero>``. En Railway no
    se pueden subir ficheros sueltos al servidor, así que se generan aquí.
    """
    return HttpResponse(f'google-site-verification: google{filename}',
                        content_type='text/html')
