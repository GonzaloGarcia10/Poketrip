"""Tests de las páginas públicas de viaje (/viaje/<slug>/) y su publicación.

Cubren: flujo publicar/despublicar (solo owner), 404 en viajes privados,
no filtración de datos sensibles (localizadores, documentos, emails,
usuario), slug único, sitemap con viajes públicos y helper del seed.
"""
from datetime import date
from decimal import Decimal

from django.test import override_settings
from django.urls import reverse

from tests.base import PoketripTestCase
from trips.models import ItineraryItem, Reservation, TripDay
from trips.management.commands.seed_demo import _ensure_public_trip


class PublicTripPageTests(PoketripTestCase):
    def setUp(self):
        self.owner = self.make_user('owner_pub')
        self.stranger = self.make_user('stranger_pub')
        self.trip = self.make_trip(
            self.owner, title='Tokio 2027', destination='Tokio, Japón',
            start=date(2027, 4, 5), end=date(2027, 4, 8),
        )
        day = TripDay.objects.create(
            trip=self.trip, date=date(2027, 4, 5), day_index=1)
        ItineraryItem.objects.create(
            day=day, item_type='activity', title='Templo Senso-ji',
            description='Visita guiada al templo.',
            start_time=None, end_time=None,
            location_text='Asakusa', estimated_cost=None, status='pending',
        )
        Reservation.objects.create(
            trip=self.trip, reservation_type='flight', provider='Vueling',
            locator='LOC-SECRETO-123', start_date=date(2027, 4, 5),
            end_date=None, notes='Notas privadas del vuelo.',
        )

    def _publish(self):
        self.trip.public_slug = self.trip.build_public_slug()
        self.trip.is_public = True
        self.trip.save()
        return self.trip.public_slug

    def test_pagina_404_si_el_viaje_no_es_publico(self):
        slug = self.trip.build_public_slug()
        response = self.client.get(reverse('public_trip', args=[slug]))
        self.assertEqual(response.status_code, 404)

    def test_pagina_404_si_slug_inexistente(self):
        response = self.client.get(reverse('public_trip', args=['no-existe']))
        self.assertEqual(response.status_code, 404)

    def test_pagina_publica_completa_y_sin_datos_privados(self):
        slug = self._publish()
        response = self.client.get(reverse('public_trip', args=[slug]))
        self.assertEqual(response.status_code, 200)
        body = response.content.decode()
        # Contenido esperado
        self.assertIn('Templo Senso-ji', body)
        self.assertIn('Tokio, Japón', body)
        self.assertIn('index, follow', body)
        self.assertIn('TouristTrip', body)
        self.assertIn('BreadcrumbList', body)
        self.assertIn(f'/viaje/{slug}/', body)  # canonical
        # Nada de datos sensibles
        self.assertNotIn('LOC-SECRETO-123', body)       # localizador
        self.assertNotIn('Notas privadas del vuelo', body)  # notas reserva
        self.assertNotIn(self.owner.username, body)     # usuario dueño
        self.assertNotIn(self.owner.email, body)        # email dueño

    def test_publicar_desde_el_detalle_solo_owner(self):
        self.client.login(username='owner_pub', password=self.PASSWORD)
        response = self.client.post(
            reverse('trip_share', args=[self.trip.pk]), {'action': 'publish'})
        self.assertEqual(response.status_code, 302)
        self.trip.refresh_from_db()
        self.assertTrue(self.trip.is_public)
        self.assertTrue(self.trip.public_slug)
        # La página ya es accesible
        page = self.client.get(
            reverse('public_trip', args=[self.trip.public_slug]))
        self.assertEqual(page.status_code, 200)

    def test_no_owner_no_puede_publicar(self):
        self.client.login(username='stranger_pub', password=self.PASSWORD)
        response = self.client.post(
            reverse('trip_share', args=[self.trip.pk]), {'action': 'publish'})
        self.assertEqual(response.status_code, 404)
        self.trip.refresh_from_db()
        self.assertFalse(self.trip.is_public)

    def test_despublicar_oculta_la_pagina(self):
        slug = self._publish()
        self.client.login(username='owner_pub', password=self.PASSWORD)
        response = self.client.post(
            reverse('trip_share', args=[self.trip.pk]),
            {'action': 'unpublish'})
        self.assertEqual(response.status_code, 302)
        self.trip.refresh_from_db()
        self.assertFalse(self.trip.is_public)
        # El slug se conserva para republicar con la misma URL
        self.assertEqual(self.trip.public_slug, slug)
        page = self.client.get(reverse('public_trip', args=[slug]))
        self.assertEqual(page.status_code, 404)

    def test_trip_share_rechaza_get(self):
        self.client.login(username='owner_pub', password=self.PASSWORD)
        response = self.client.get(reverse('trip_share', args=[self.trip.pk]))
        self.assertEqual(response.status_code, 405)

    def test_slug_unico_entre_viajes_con_mismo_titulo(self):
        # Mismo título Y mismo año → misma base → debe generar sufijo único.
        otro = self.make_trip(
            self.owner, title='Tokio 2027', destination='Tokio, Japón',
            start=date(2027, 4, 5), end=date(2027, 4, 8))
        slug_uno = self.trip.build_public_slug()
        self.trip.public_slug = slug_uno
        self.trip.save()
        slug_dos = otro.build_public_slug()
        self.assertNotEqual(slug_uno, slug_dos)
        self.assertEqual(slug_dos, f'{slug_uno}-2')


class PublicTripSitemapTests(PoketripTestCase):
    @override_settings(SITE_PROTOCOL='https', SITE_DOMAIN='poketrip.es')
    def test_sitemap_incluye_solo_viajes_publicos(self):
        owner = self.make_user('owner_sitemap')
        publico = self.make_trip(owner, title='Lisboa 2027')
        publico.public_slug = publico.build_public_slug()
        publico.is_public = True
        publico.save()
        privado = self.make_trip(owner, title='Privado 2027')
        privado.public_slug = privado.build_public_slug()
        privado.save()  # slug puesto pero NO publicado

        body = self.client.get('/sitemap.xml').content.decode()
        self.assertIn(f'/viaje/{publico.public_slug}/', body)
        self.assertNotIn(f'/viaje/{privado.public_slug}/', body)

    def test_sitemap_local_sin_viajes(self):
        # En local (sin dominio público) no se emiten URLs absolutas.
        owner = self.make_user('owner_local')
        trip = self.make_trip(owner, title='Lisboa 2027')
        trip.public_slug = trip.build_public_slug()
        trip.is_public = True
        trip.save()
        body = self.client.get('/sitemap.xml').content.decode()
        self.assertNotIn('/viaje/', body)
        self.assertNotIn('localhost', body)


class SeedPublicTripTests(PoketripTestCase):
    def test_ensure_public_trip_publica_y_respeta_despublicado(self):
        owner = self.make_user('owner_seed')
        trip = self.make_trip(owner, title='Tokio 2027')
        spec = {'public': True}

        _ensure_public_trip(trip, spec)
        trip.refresh_from_db()
        self.assertTrue(trip.is_public)
        self.assertTrue(trip.public_slug)

        # Si el usuario lo despublica (conserva slug), el seed NO lo republica.
        trip.is_public = False
        trip.save(update_fields=['is_public'])
        _ensure_public_trip(trip, spec)
        trip.refresh_from_db()
        self.assertFalse(trip.is_public)

    def test_ensure_public_trip_ignora_viajes_no_markados(self):
        owner = self.make_user('owner_seed2')
        trip = self.make_trip(owner, title='Lisboa 2027')
        _ensure_public_trip(trip, {})
        trip.refresh_from_db()
        self.assertFalse(trip.is_public)
        self.assertFalse(trip.public_slug)

class ExampleCTAInLandingAndHubTests(PoketripTestCase):
    """La landing y el hub de guías promocionan el viaje público más
    reciente: si no hay ninguno, el bloque no debe aparecer."""

    def _publish(self):
        self.owner = self.make_user('owner_cta')
        self.trip = self.make_trip(
            self.owner, title='Tokio 2027', destination='Tokio, Japón')
        self.trip.public_slug = self.trip.build_public_slug()
        self.trip.is_public = True
        self.trip.save()

    def test_landing_muestra_viaje_ejemplo_si_hay_publico(self):
        self._publish()
        body = self.client.get(reverse('home')).content.decode()
        self.assertIn(f'/viaje/{self.trip.public_slug}/', body)
        self.assertIn('Viaje público de ejemplo', body)

    def test_landing_oculta_cta_sin_viaje_publico(self):
        self.make_user('owner_cta')
        body = self.client.get(reverse('home')).content.decode()
        self.assertNotIn('pk-example-cta', body)

    def test_hub_guias_muestra_viaje_ejemplo_si_hay_publico(self):
        self._publish()
        body = self.client.get(reverse('guides_index')).content.decode()
        self.assertIn(f'/viaje/{self.trip.public_slug}/', body)

    def test_hub_guias_oculta_cta_sin_viaje_publico(self):
        body = self.client.get(reverse('guides_index')).content.decode()
        self.assertNotIn('gd-example', body)
