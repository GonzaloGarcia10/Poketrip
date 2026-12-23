"""Tests de integración del flujo de viajes: creación, días, gastos,
itinerario, reservas, documentos y miembros."""
from datetime import date
from decimal import Decimal

from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from tests.base import PoketripTestCase
from trips.models import (Document, Expense, Reservation, TripDay,
                          TripMembership)


class TripCreationTests(PoketripTestCase):
    def test_crear_viaje_genera_dias_y_membresia_owner(self):
        user = self.make_user('creador')
        self.client.force_login(user)
        response = self.client.post(reverse('trip_create'), {
            'title': 'Madrid gastronómico',
            'destination': 'Madrid',
            'start_date': '2026-10-01',
            'end_date': '2026-10-04',
            'budget': '800.00',
            'currency': 'EUR',
            'travel_style': 'cultural',
        })
        self.assertEqual(response.status_code, 302)
        trip = TripMembership.objects.filter(user=user, role='owner').first().trip
        self.assertEqual(trip.title, 'Madrid gastronómico')
        # 4 días de viaje
        self.assertEqual(trip.days.count(), 4)
        self.assertEqual(trip.days.first().day_index, 1)
        # El creador queda como miembro owner aceptado
        self.assertTrue(TripMembership.objects.filter(
            trip=trip, user=user, role='owner', status='accepted').exists())

    def test_no_miembro_no_puede_ver_el_viaje(self):
        owner = self.make_user('owner_priv')
        trip = self.make_trip(owner)
        ajeno = self.make_user('ajeno')
        self.client.force_login(ajeno)
        response = self.client.get(reverse('trip_detail', kwargs={'pk': trip.pk}))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/trips/', response['Location'])

    def test_owner_ve_el_detalle(self):
        owner = self.make_user('owner_ve')
        trip = self.make_trip(owner)
        self.client.force_login(owner)
        response = self.client.get(reverse('trip_detail', kwargs={'pk': trip.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, trip.title)


class TripContentTests(PoketripTestCase):
    def setUp(self):
        self.owner = self.make_user('owner_content')
        self.trip = self.make_trip(self.owner)
        self.client.force_login(self.owner)
        self.day = self.trip.days.first() or TripDay.objects.create(
            trip=self.trip, date=self.trip.start_date, day_index=1)

    def test_anadir_elemento_al_itinerario(self):
        response = self.client.post(
            reverse('itinerary_item_create',
                    kwargs={'trip_pk': self.trip.pk, 'day_pk': self.day.pk}), {
                'item_type': 'activity',
                'title': 'Museo del Prado',
                'description': '',
                'start_time': '10:00',
                'end_time': '12:00',
                'location_text': 'Paseo del Prado',
                'estimated_cost': '15.00',
                'status': 'pending',
            })
        self.assertEqual(response.status_code, 302)
        from trips.models import ItineraryItem
        item = ItineraryItem.objects.get(title='Museo del Prado')
        self.assertEqual(item.day, self.day)
        self.assertEqual(item.item_type, 'activity')

    def test_crear_gasto(self):
        response = self.client.post(
            reverse('expense_list', kwargs={'trip_pk': self.trip.pk}), {
                'concept': 'Hotel', 'amount': '120.00',
                'category': 'accommodation', 'currency': 'EUR',
                'date': '2026-05-11', 'date_end': '', 'notes': '',
            })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Expense.objects.count(), 1)

    def test_crear_reserva(self):
        response = self.client.post(
            reverse('reservation_list', kwargs={'trip_pk': self.trip.pk}), {
                'reservation_type': 'hotel', 'provider': 'Hotel Central',
                'locator': 'ABC123', 'start_date': '2026-05-10',
                'end_date': '2026-05-14', 'notes': '',
            })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Reservation.objects.count(), 1)

    def test_subir_documento(self):
        response = self.client.post(
            reverse('document_list', kwargs={'trip_pk': self.trip.pk}), {
                'name': 'Billete de avión',
                'file': SimpleUploadedFile('billete.pdf', b'%PDF-1.4 fake',
                                           content_type='application/pdf'),
            })
        self.assertEqual(response.status_code, 302)
        doc = Document.objects.get(name='Billete de avión')
        self.assertEqual(doc.uploaded_by, self.owner)