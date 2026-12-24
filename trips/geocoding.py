"""Geocodificación del itinerario con Nominatim (OpenStreetMap).

Gratis y sin API key, pero con política de uso estricta: máximo 1 petición
por segundo y un User-Agent identificable. Por eso:

- Las coordenadas se guardan en el propio ItineraryItem (caché en BD).
- `refresh_item_geo` solo llama a la red si el texto a geocodificar cambió.
- El comando `geocode_itinerary` respeta 1 req/s entre llamadas.
- Los tests apagan la red con NOMINATIM_ENABLED=False.
"""
import json
import urllib.parse
import urllib.request

from django.conf import settings


def geocode(query):
    """Devuelve (lat, lng) como float para `query`, o None si no hay resultado.

    Best-effort: cualquier fallo de red o formato se traduce en None para no
    romper nunca el guardado de una actividad.
    """
    if not settings.NOMINATIM_ENABLED or not query:
        return None
    url = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({
        'q': query,
        'format': 'jsonv2',
        'limit': 1,
    })
    request = urllib.request.Request(
        url, headers={'User-Agent': settings.NOMINATIM_USER_AGENT}
    )
    try:
        with urllib.request.urlopen(request, timeout=6) as response:
            data = json.loads(response.read().decode('utf-8'))
    except Exception:  # noqa: BLE001 — red/formato: nunca romper el flujo
        return None
    if not data:
        return None
    try:
        return float(data[0]['lat']), float(data[0]['lon'])
    except (KeyError, IndexError, TypeError, ValueError):
        return None


def build_query(item, destination):
    """Texto a geocodificar: lugar si existe, si no el título; con la
    ciudad del destino como contexto cuando falta."""
    query = (item.location_text or item.title or '').strip()
    if not query:
        return ''
    destination = (destination or '').strip()
    if destination and destination.lower() not in query.lower():
        query = f'{query}, {destination}'
    return query


def refresh_item_geo(item, destination):
    """Geocodifica `item` si procede y guarda lat/lng en el propio objeto.

    No llama a la red si: el texto no cambió desde la última geocodificación
    y ya hay coordenadas, o Nominatim está desactivado.
    """
    query = build_query(item, destination)
    if not query:
        return
    if item.geocoded_query == query and item.lat is not None:
        return
    coords = geocode(query)
    if coords:
        item.lat, item.lng = coords
    item.geocoded_query = query
    item.save(update_fields=['lat', 'lng', 'geocoded_query'])