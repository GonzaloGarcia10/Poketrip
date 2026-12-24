"""Tests del mapa del viaje: geocodificación (Nominatim), puntos del mapa
y render de la tarjeta Leaflet en el itinerario.

Ningún test sale a la red: PoketripTestCase fuerza NOMINATIM_ENABLED=False
y los tests que activan el servicio parchean `geocode` o `urlopen`.
"""
import json
from datetime import date
from decimal import Decimal
from unittest.mock import patch

from django.core.management import call_command
from django.test import override_settings
from django.urls import reverse

from tests.base import PoketripTestCase

from trips.geocoding import geocode
from trips.models import ItineraryItem, TripDay


class GeocodingServiceTests(PoketripTestCase):
    @override_settings(NOMINATIM_ENABLED=True)
    @patch('trips.geocoding.urllib.request.urlopen')
    def test_geocode_devuelve_coordenadas(self, urlopen_mock):
        urlopen_mock.return_value.__enter__.return_value.read.return_value = json.dumps(
            [{'lat': '35.6762', 'lon': '139.6503'}]
        ).encode('utf-8')
        self.assertEqual(geocode('Tokio'), (35.6762, 139.6503))

    def test_desactivado_no_sale_a_la_red(self):
        # PoketripTestCase fuerza NOMINATIM_ENABLED=False: sin llamadas.
        with patch('trips.geocoding.urllib.request.urlopen') as urlopen_mock:
            self.assertIsNone(geocode('Tokio'))
        urlopen_mock.assert_not_called()

    @override_settings(NOMINATIM_ENABLED=True)
    @patch('trips.geocoding.urllib.request.urlopen', side_effect=OSError('red caída'))
    def test_fallo_de_red_devuelve_none(self, _mock):
        self.assertIsNone(geocode('Tokio'))


class ItineraryMapTests(PoketripTestCase):
    def setUp(self):
        self.owner = self.make_user('map_owner')
        self.trip = self.make_trip(self.owner, destination='Lisboa')
        self.day = TripDay.objects.create(trip=self.trip, date=date(2026, 5, 10), day_index=1)
        self.client.login(username='map_owner', password=self.PASSWORD)

    def test_pagina_contiene_mapa_leaflet(self):
        resp = self.client.get(reverse('itinerary', args=[self.trip.pk]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'trip-map')
        self.assertContains(resp, 'leaflet')
        self.assertContains(resp, 'trip-map-data')

    def test_solo_actividades_situadas_entran_en_el_mapa(self):
        ItineraryItem.objects.create(
            day=self.day, title='Torre de Belém', location_text='Belém',
            lat=Decimal('38.6914'), lng=Decimal('-9.2160'),
        )
        ItineraryItem.objects.create(day=self.day, title='Sin lugar')
        resp = self.client.get(reverse('itinerary', args=[self.trip.pk]))
        points = resp.context['map_points']
        self.assertEqual(len(points), 1)
        self.assertEqual(points[0]['title'], 'Torre de Belém')
        self.assertEqual(points[0]['lat'], 38.6914)

    @override_settings(NOMINATIM_ENABLED=True)
    @patch('trips.geocoding.geocode', return_value=(38.7223, -9.1393))
    def test_al_crear_actividad_se_geocodifica(self, geocode_mock):
        url = reverse('itinerary_item_create', args=[self.trip.pk, self.day.pk])
        resp = self.client.post(url, {'title': 'Miradouro', 'location_text': 'Graça'})
        self.assertRedirects(resp, reverse('itinerary', args=[self.trip.pk]))
        item = ItineraryItem.objects.get(title='Miradouro')
        self.assertEqual(item.lat, Decimal('38.7223'))
        self.assertEqual(item.lng, Decimal('-9.1393'))
        self.assertIn('Graça, Lisboa', item.geocoded_query)

    @override_settings(NOMINATIM_ENABLED=True)
    @patch('trips.geocoding.geocode')
    def test_editar_sin_cambiar_lugar_no_regeocodifica(self, geocode_mock):
        geocode_mock.return_value = (38.7, -9.1)
        create_url = reverse('itinerary_item_create', args=[self.trip.pk, self.day.pk])
        self.client.post(create_url, {'title': 'Pastéis', 'location_text': 'Belém'})
        item = ItineraryItem.objects.get(title='Pastéis')
        geocode_mock.reset_mock()

        edit_url = reverse('itinerary_item_edit', args=[self.trip.pk, item.pk])
        self.client.post(edit_url, {
            'title': 'Pastéis de Belém', 'location_text': 'Belém',
        })
        geocode_mock.assert_not_called()
        item.refresh_from_db()
        self.assertEqual(item.title, 'Pastéis de Belém')

    @patch('trips.geocoding.geocode', return_value=(38.7, -9.1))
    def test_comando_rellena_coordenadas(self, _mock):
        item = ItineraryItem.objects.create(
            day=self.day, title='Pastéis', location_text='Belém',
        )
        self.assertIsNone(item.lat)
        call_command('geocode_itinerary', trip=self.trip.pk)
        item.refresh_from_db()
        self.assertEqual(item.lat, Decimal('38.7'))