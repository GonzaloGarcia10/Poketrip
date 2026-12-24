"""Caché en memoria de las páginas públicas indexables.

La home, las guías y las páginas de viaje público son contenido estático o
que cambia muy poco; renderizarlas (y consultar la base de datos) en cada
visita es tiempo desperdiciado. Este decorador sirve el HTML desde la caché
en memoria durante un TTL corto.

Reglas de seguridad:
- Solo se cachea peticiones GET de usuarios anónimos (los autenticados,
  con sesión o datos personalizados, ven siempre la versión fresca).
- Solo se cachea respuestas 200 de tipo text/html no streaming.
- Con ``?cache=1`` se fuerza la versión fresca (debug y verificación).
- El flag ``CACHE_PUBLIC_PAGES`` permite apagarla por completo (tests).
"""
from django.conf import settings
from django.core.cache import cache
from django.http import HttpResponse

HIT, MISS, SKIP = 'hit', 'miss', 'skip'


def cache_public_html(ttl):
    """Decora una vista pública y sirve su HTML desde la caché (`ttl` seg)."""

    def decorator(view):
        def inner(request, *args, **kwargs):
            enabled = getattr(settings, 'CACHE_PUBLIC_PAGES', True)
            if (not enabled
                    or request.method != 'GET'
                    or 'cache' in request.GET
                    or request.user.is_authenticated):
                response = view(request, *args, **kwargs)
                return response

            key = f'public-html:{request.get_full_path()}'
            cached = cache.get(key)
            if cached is not None:
                body, content_type = cached
                response = HttpResponse(body, content_type=content_type)
                response['X-Pk-Cache'] = HIT
                return response

            response = view(request, *args, **kwargs)
            content_type = response.headers.get('Content-Type', '')
            if (response.status_code == 200
                    and not response.streaming
                    and content_type.startswith('text/html')):
                cache.set(key, (response.content, content_type), ttl)
                response['X-Pk-Cache'] = MISS
            else:
                response['X-Pk-Cache'] = SKIP
            return response

        return inner

    return decorator