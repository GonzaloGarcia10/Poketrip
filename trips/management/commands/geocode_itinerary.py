"""Rellena las coordenadas de las actividades del itinerario que no las tienen.

Idempotente: solo actúa sobre actividades sin lat/lng. Respeta la política de
Nominatim (1 petición por segundo) y siempre termina con éxito (código 0)
aunque la red falle, para poder encadenarlo en el startCommand de Railway
sin bloquear el arranque de gunicorn.
"""
import time

from django.core.management.base import BaseCommand

from trips.geocoding import refresh_item_geo
from trips.models import ItineraryItem


class Command(BaseCommand):
    help = 'Geocodifica actividades del itinerario sin coordenadas (Nominatim).'

    def add_arguments(self, parser):
        parser.add_argument('--trip', type=int, help='Solo un viaje (pk).')
        parser.add_argument(
            '--limit', type=int, default=25,
            help='Máximo de actividades a geocodificar en esta pasada.',
        )

    def handle(self, *args, **options):
        items = ItineraryItem.objects.filter(lat__isnull=True).select_related('day__trip')
        if options['trip']:
            items = items.filter(day__trip_id=options['trip'])
        items = items[: options['limit']]
        done = 0
        for item in items:
            refresh_item_geo(item, item.day.trip.destination)
            if item.lat is not None:
                done += 1
            time.sleep(1.1)  # política de uso de Nominatim
        self.stdout.write(self.style.SUCCESS(
            f'geocode_itinerary: {done} actividades situadas en el mapa.'
        ))