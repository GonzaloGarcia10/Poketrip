"""Tests del seed de la cuenta demo y del mapping de portadas."""
from types import SimpleNamespace

from django.core.management import call_command
from django.core.files.storage import default_storage

from tests.base import PoketripTestCase

from trips.covers import cover_for
from trips.models import Document, ItineraryItem, Trip


class SeedDemoTests(PoketripTestCase):
    def setUp(self):
        self.owner = self.make_user('seeder_demo')

    def test_seed_rellena_todos_los_viajes_demo(self):
        call_command('seed_demo', '--user', self.owner.username)
        trips = Trip.objects.filter(owner=self.owner)
        self.assertEqual(trips.count(), 6)
        for trip in trips:
            self.assertGreater(trip.days.count(), 0, trip.title)
            self.assertGreater(
                ItineraryItem.objects.filter(day__trip=trip).count(), 0,
                trip.title)
            self.assertGreater(trip.expenses.count(), 0, trip.title)
            self.assertGreater(trip.reservations.count(), 0, trip.title)
            self.assertGreater(trip.documents.count(), 0, trip.title)
            self.assertIsNotNone(trip.budget, trip.title)

    def test_seed_es_idempotente(self):
        call_command('seed_demo', '--user', self.owner.username)
        first = {
            'items': ItineraryItem.objects.count(),
            'docs': Document.objects.count(),
            'trips': Trip.objects.count(),
        }
        call_command('seed_demo', '--user', self.owner.username)
        self.assertEqual(first['items'], ItineraryItem.objects.count())
        self.assertEqual(first['docs'], Document.objects.count())
        self.assertEqual(first['trips'], Trip.objects.count())

    def test_documentos_del_seed_son_pdfs_reales(self):
        call_command('seed_demo', '--user', self.owner.username)
        doc = Document.objects.exclude(file='').first()
        self.assertIsNotNone(doc)
        self.assertTrue(default_storage.exists(doc.file.name))
        with doc.file.open('rb') as fh:
            head = fh.read(5)
        self.assertEqual(head, b'%PDF-')

    def test_seed_sin_usuario_error_controlado(self):
        call_command('seed_demo', '--user', 'no_existe_xyz')
        # No lanza: reporta y termina.
        self.assertEqual(Trip.objects.count(), 0)

    def test_sin_force_no_pisa_contenido_personalizado(self):
        call_command('seed_demo', '--user', self.owner.username)
        trip = Trip.objects.filter(owner=self.owner,
                                   title='Viaje a Lisboa').first()
        day = trip.days.first()
        ItineraryItem.objects.create(day=day, item_type='activity',
                                     title='Mi actividad propia')
        call_command('seed_demo', '--user', self.owner.username)
        self.assertTrue(ItineraryItem.objects.filter(
            title='Mi actividad propia').exists())

    def test_force_reconstruye(self):
        call_command('seed_demo', '--user', self.owner.username)
        trip = Trip.objects.filter(owner=self.owner,
                                   title='Viaje a Lisboa').first()
        day = trip.days.first()
        ItineraryItem.objects.create(day=day, item_type='activity',
                                     title='Mi actividad propia')
        call_command('seed_demo', '--user', self.owner.username, '--force')
        self.assertFalse(ItineraryItem.objects.filter(
            title='Mi actividad propia').exists())


class CoverMappingTests(PoketripTestCase):
    def test_portada_por_destino(self):
        cases = {
            ('Tokio 2027', 'Tokio, Japón'): 'tokio.svg',
            ('Viaje a Lisboa', 'Lisboa, Portugal'): 'lisboa.svg',
            ('Berlín techno', 'Berlín, Alemania'): 'berlin.svg',
            ('Escocia en coche', 'Edimburgo, Reino Unido'): 'escocia.svg',
            ('Roadtrip Alpes', 'Ginebra, Suiza'): 'alpes.svg',
            ('Malasia y Tailandia', 'Bangkok, Tailandia'): 'tailandia.svg',
        }
        for (title, destination), expected in cases.items():
            trip = SimpleNamespace(title=title, destination=destination)
            self.assertTrue(cover_for(trip).endswith(expected), trip.title)

    def test_portada_genérica_para_destino_desconocido(self):
        trip = SimpleNamespace(title='X', destination='Wakanda')
        self.assertTrue(cover_for(trip).endswith('fallback.svg'))