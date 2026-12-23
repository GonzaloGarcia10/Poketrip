from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.template.loader import render_to_string


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'public/home.html')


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
    """sitemap.xml de las páginas públicas indexables."""
    from django.utils.timezone import now
    body = render_to_string('sitemap.xml', {
        'site_url': _public_url(request),
        'lastmod_home': now().strftime('%Y-%m-%d'),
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