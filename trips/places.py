"""
Recomendaciones reales para comer en el asistente IA.

Fuente: Foursquare Places API (clave en FSQ_API_KEY). Sin clave, sin
coordenadas o ante cualquier error se devuelve [] y el chat sigue
funcionando sin enriquecer: el asistente nunca se rompe por esto y los
tests (que fuerzan FSQ_API_KEY='') nunca salen a la red.

El geocoding del destino usa Open-Meteo (gratuito, sin clave), igual que
el frontend de la ficha de viaje.
"""
import json
import logging
import time
import urllib.error
import urllib.parse
import urllib.request

from django.conf import settings

logger = logging.getLogger(__name__)

GEOCODE_URL = 'https://geocoding-api.open-meteo.com/v1/search'
FSQ_SEARCH_URL = 'https://api.foursquare.com/v3/places/search'
FSQ_REVIEWS_URL = 'https://api.foursquare.com/v3/places/{fsq_id}/reviews'

TIMEOUT = 6
CACHE_TTL = 3600  # segundos; evita martillar la API entre preguntas seguidas
_cache = {}       # clave -> (expira_en, valor)

# Palabras que delatan una pregunta sobre dónde comer.
EAT_INTENT = (
    'comer', 'cena', 'cenar', 'almuerzo', 'almorzar', 'desayunar', 'brunch',
    'restaurante', 'restaurant', 'tapear', 'tapas', 'picoteo', 'cocina',
    'food', 'eat', 'donde comer', 'dónde comer', 'que comer', 'qué comer',
    'sitio para comer', 'lugar para comer',
)


def _cached(key, builder):
    """Memoiza por proceso con TTL; ante error guarda None (no reintenta enseguida)."""
    now = time.time()
    hit = _cache.get(key)
    if hit and hit[0] > now:
        return hit[1]
    try:
        value = builder()
    except Exception as exc:  # noqa: BLE001 — nunca romper el chat por la API externa
        logger.warning('places: %s', exc)
        value = None
    _cache[key] = (now + CACHE_TTL, value)
    return value


def _get_json(url, headers=None):
    req = urllib.request.Request(
        url, headers=headers or {'Accept': 'application/json'})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        return json.loads(resp.read().decode('utf-8'))


def _fsq_get(url, api_key):
    """GET a Foursquare probando los esquemas de auth conocidos (v3 cambió de formato)."""
    schemes = (
        {'Authorization': api_key, 'Accept': 'application/json'},
        {'Authorization': f'Bearer {api_key}', 'Accept': 'application/json'},
        None,  # fallback: api_key como query param
    )
    last_exc = None
    for headers in schemes:
        target = url
        if headers is None:
            sep = '&' if '?' in url else '?'
            target = f'{url}{sep}api_key={urllib.parse.quote(api_key)}'
            headers = {'Accept': 'application/json'}
        try:
            return _get_json(target, headers)
        except urllib.error.HTTPError as exc:
            last_exc = exc
            if exc.code in (401, 403):
                continue
            raise
    raise last_exc


def is_eat_intent(message):
    """True si el mensaje pide recomendaciones de dónde comer."""
    low = (message or '').lower()
    return any(word in low for word in EAT_INTENT)


def geocode(destination):
    """{'lat', 'lng', 'name'} del destino vía Open-Meteo, o None."""
    if not destination:
        return None

    def build():
        url = GEOCODE_URL + '?' + urllib.parse.urlencode({
            'name': destination, 'count': 1, 'language': 'es', 'format': 'json',
        })
        data = _get_json(url)
        results = data.get('results') or []
        if not results:
            return None
        first = results[0]
        return {
            'lat': first['latitude'],
            'lng': first['longitude'],
            'name': first.get('name') or destination,
        }

    return _cached('geo:' + destination.lower(), build)


def _review_snippet(fsq_id, api_key):
    """Texto de la reseña más útil de un sitio (o '' si no hay / la API falla)."""

    def build():
        url = FSQ_REVIEWS_URL.format(fsq_id=urllib.parse.quote(fsq_id)) + '?limit=3'
        data = _fsq_get(url, api_key)
        for review in data.get('reviews') or []:
            text = (review.get('text') or '').strip()
            if len(text) > 40:
                return text[:220]
        return ''

    return _cached('rev:' + fsq_id, build) or ''


def eat_recommendations(trip, limit=6):
    """Restaurantes reales cerca del destino con nota y nº de reseñas.

    Devuelve lista de dicts ordenados por valoración; [] si no hay clave,
    no hay coordenadas o la API falla.
    """
    api_key = getattr(settings, 'FSQ_API_KEY', '')
    if not api_key:
        return []
    coords = geocode(trip.destination)
    if not coords:
        return []

    def build():
        url = FSQ_SEARCH_URL + '?' + urllib.parse.urlencode({
            'query': 'restaurant',
            'll': f"{coords['lat']},{coords['lng']}",
            'radius': 5000,
            'limit': 12,
        })
        data = _fsq_get(url, api_key)
        places = []
        for result in data.get('results') or []:
            if not result.get('name'):
                continue
            location = result.get('location') or {}
            categories = result.get('categories') or [{}]
            price = result.get('price')
            places.append({
                'name': result['name'],
                'rating': result.get('rating'),
                'rating_count': result.get('rating_count') or result.get('review_count') or 0,
                # En v3 el precio puede venir como tier numérico (1-4) o string;
                # solo mostramos el string (un "2" suelto no significa nada).
                'price': price if isinstance(price, str) else '',
                'category': (categories[0] or {}).get('name', ''),
                'address': location.get('address') or location.get('formatted_address') or '',
                'area': location.get('locality') or location.get('region') or '',
                'fsq_id': result.get('fsq_id', ''),
            })
        places.sort(
            key=lambda p: (p['rating'] or 0, p['rating_count'] or 0), reverse=True)
        places = places[:limit]
        # Snippet de reseña solo para el top-3: evita llamadas de más.
        for place in places[:3]:
            if place['fsq_id']:
                place['snippet'] = _review_snippet(place['fsq_id'], api_key)
        return places

    cache_key = f"eat:{(trip.destination or '').lower()}:{limit}"
    return _cached(cache_key, build) or []


def recommendations_block(trip):
    """Bloque de texto para el prompt del asistente ('' si no hay datos)."""
    places = eat_recommendations(trip)
    if not places:
        return ''
    lines = []
    for index, place in enumerate(places, 1):
        rating = f"★{place['rating']:.1f}" if place['rating'] else 'sin nota'
        count = f" · {place['rating_count']} reseñas" if place['rating_count'] else ''
        extras = ' · '.join(
            part for part in (
                place['price'], place['category'],
                place['address'] or place['area'],
            ) if part
        )
        snippet = f" · reseña de usuario: «{place['snippet']}»" if place.get('snippet') else ''
        lines.append(f"  {index}. {place['name']} — {rating}{count} · {extras}{snippet}")
    header = (
        f"OPCIONES REALES PARA COMER en {trip.destination} "
        f"(Foursquare: valoraciones y reseñas de usuarios)"
    )
    return header + ':\n' + '\n'.join(lines)