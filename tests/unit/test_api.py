"""Tests de API: los endpoints JSON de la aplicación."""
import json

from django.urls import reverse

from tests.base import PoketripTestCase
from trips.models import Trip, TripMembership, Expense, Reservation, Document


class ApiUserTripsTests(PoketripTestCase):
    def test_requiere_autenticacion(self):
        response = self.client.get(reverse('api_user_trips'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response['Location'])

    def test_devuelve_json_con_los_viajes(self):
        owner = self.make_user('api_owner')
        self.client.force_login(owner)
        self.make_trip(owner, title='Viaje JSON', destination='Oslo')
        response = self.client.get(reverse('api_user_trips'))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data['trips']), 1)
        self.assertEqual(data['trips'][0]['title'], 'Viaje JSON')
        self.assertEqual(data['trips'][0]['destination'], 'Oslo')

    def test_lista_vacia_sin_viajes(self):
        self.client.force_login(self.make_user('api_vacio'))
        response = self.client.get(reverse('api_user_trips'))
        self.assertEqual(response.json(), {'trips': []})


class ApiIaTests(PoketripTestCase):
    def setUp(self):
        self.owner = self.make_user('ia_owner')
        self.trip = self.make_trip(self.owner)
        self.foraneo = self.make_user('ia_foraneo')

    def test_generate_prohibido_para_no_miembro(self):
        self.client.force_login(self.foraneo)
        response = self.client.post(
            reverse('api_ia_generate', kwargs={'trip_pk': self.trip.pk}))
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json(), {'error': 'Sin acceso'})

    def test_chat_rechaza_metodo_get(self):
        self.client.force_login(self.owner)
        response = self.client.get(
            reverse('api_ia_chat', kwargs={'trip_pk': self.trip.pk}))
        self.assertEqual(response.status_code, 405)

    def test_chat_sin_api_key_devuelve_503(self):
        # OPENAI_API_KEY se fuerza a '' en tests.base.PoketripTestCase
        self.client.force_login(self.owner)
        response = self.client.post(
            reverse('api_ia_chat', kwargs={'trip_pk': self.trip.pk}),
            data=json.dumps({'message': 'Hola'}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 503)
        self.assertIn('error', response.json())

    def test_chat_rechaza_json_invalido(self):
        self.client.force_login(self.owner)
        response = self.client.post(
            reverse('api_ia_chat', kwargs={'trip_pk': self.trip.pk}),
            data='esto no es json',
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 400)

    def test_create_trip_desde_chat_ia_crea_el_viaje(self):
        self.client.force_login(self.owner)
        response = self.client.post(
            reverse('api_ia_create_trip'),
            data=json.dumps({
                'action': 'create_trip',
                'title': 'Escapada a Roma',
                'destination': 'Roma',
                'start_date': '2027-03-01',
                'end_date': '2027-03-05',
                'travel_style': 'city',
            }),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['created'])
        trip = Trip.objects.get(pk=data['trip_id'])
        self.assertEqual(trip.owner, self.owner)
        self.assertEqual(trip.title, 'Escapada a Roma')
        self.assertEqual(trip.destination, 'Roma')
        self.assertEqual(trip.travel_style, 'city')
        self.assertEqual(data['trip_url'], f'/trips/{trip.pk}/')
        # Debe quedar como propietario y con los días sincronizados
        self.assertTrue(TripMembership.objects.filter(
            trip=trip, user=self.owner, role='owner', status='accepted').exists())
        self.assertEqual(trip.days.count(), 5)

    def test_create_trip_faltan_datos_devuelve_400(self):
        self.client.force_login(self.owner)
        response = self.client.post(
            reverse('api_ia_create_trip'),
            data=json.dumps({'title': 'Sin fechas', 'destination': ''}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.json())

    def test_create_trip_rechaza_metodo_get(self):
        self.client.force_login(self.owner)
        response = self.client.get(reverse('api_ia_create_trip'))
        self.assertEqual(response.status_code, 405)

    def test_create_trip_intercambia_fechas_invertidas(self):
        self.client.force_login(self.owner)
        response = self.client.post(
            reverse('api_ia_create_trip'),
            data=json.dumps({
                'title': 'Fechas al revés',
                'destination': 'Oslo',
                'start_date': '2027-05-10',
                'end_date': '2027-05-01',
            }),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200)
        trip = Trip.objects.get(pk=response.json()['trip_id'])
        self.assertLess(trip.start_date, trip.end_date)


class ApiIaAddTripDataTests(PoketripTestCase):
    """Endpoint api_ia_add_trip_data: gastos, reservas y documentos
    propuestos por la IA (acción confirmada con un clic)."""

    def setUp(self):
        self.owner = self.make_user('ad_owner')
        self.trip = self.make_trip(self.owner, title='Viaje Datos')
        self.foraneo = self.make_user('ad_foraneo')

    def _post(self, payload):
        return self.client.post(
            reverse('api_ia_add_trip_data', kwargs={'trip_pk': self.trip.pk}),
            data=json.dumps(payload),
            content_type='application/json',
        )

    # ── Gastos ──

    def test_anade_gastos_validos(self):
        self.client.force_login(self.owner)
        response = self._post({
            'action': 'add_expenses',
            'trip_id': self.trip.pk,
            'expenses': [
                {'concept': 'Vuelo ida', 'category': 'transport',
                 'amount': '320.50', 'currency': 'EUR', 'date': '2027-04-05'},
                {'concept': 'Hotel', 'category': 'categoria-inventada',
                 'amount': 80, 'date': '2027-04-05'},
            ],
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['added'], 2)
        self.assertEqual(response.json()['url'], f'/trips/{self.trip.pk}/expenses/')
        vuelo = Expense.objects.get(concept='Vuelo ida')
        self.assertEqual(vuelo.category, 'transport')
        self.assertEqual(str(vuelo.amount), '320.50')
        self.assertEqual(vuelo.paid_by, self.owner)
        # Categoría inválida → 'other'; moneda por defecto la del viaje
        hotel = Expense.objects.get(concept='Hotel')
        self.assertEqual(hotel.category, 'other')
        self.assertEqual(hotel.currency, self.trip.currency)

    def test_gastos_invalidos_se_descartan(self):
        self.client.force_login(self.owner)
        response = self._post({
            'action': 'add_expenses',
            'expenses': [
                {'concept': '', 'amount': 10, 'date': '2027-04-05'},      # sin concepto
                {'concept': 'Sin fecha', 'amount': 10},                     # sin fecha
                {'concept': 'Importe cero', 'amount': 0, 'date': '2027-04-05'},
                {'concept': 'Importe basura', 'amount': 'abc', 'date': '2027-04-05'},
            ],
        })
        self.assertEqual(response.status_code, 400)
        self.assertFalse(Expense.objects.filter(trip=self.trip).exists())

    def test_gastos_con_coma_decimal(self):
        self.client.force_login(self.owner)
        response = self._post({
            'kind': 'expenses',
            'expenses': [{'concept': 'Cena', 'category': 'food',
                          'amount': '25,75', 'date': '2027-04-06'}],
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(str(Expense.objects.get(concept='Cena').amount), '25.75')

    # ── Reservas ──

    def test_anade_reservas_validas(self):
        self.client.force_login(self.owner)
        response = self._post({
            'action': 'add_reservations',
            'trip_id': self.trip.pk,
            'reservations': [
                {'reservation_type': 'flight', 'provider': 'Iberia',
                 'locator': 'AB1234', 'start_date': '2027-04-05', 'end_date': '2027-04-12'},
                {'reservation_type': 'tipo-inventado', 'provider': 'Alquiler sol'},
            ],
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['added'], 2)
        vuelo = Reservation.objects.get(provider='Iberia')
        self.assertEqual(vuelo.reservation_type, 'flight')
        self.assertEqual(str(vuelo.start_date), '2027-04-05')
        sol = Reservation.objects.get(provider='Alquiler sol')
        self.assertEqual(sol.reservation_type, 'other')
        self.assertIsNone(sol.start_date)

    def test_reserva_sin_provider_se_descarta(self):
        self.client.force_login(self.owner)
        response = self._post({
            'kind': 'reservations',
            'reservations': [{'reservation_type': 'hotel'}, {'provider': '  '}],
        })
        self.assertEqual(response.status_code, 400)
        self.assertFalse(Reservation.objects.filter(trip=self.trip).exists())

    # ── Documentos ──

    def test_anade_documentos_sin_archivo(self):
        self.client.force_login(self.owner)
        response = self._post({
            'action': 'add_documents',
            'trip_id': self.trip.pk,
            'documents': [{'name': 'Pasaporte'}, {'name': 'Seguro de viaje'}, {'name': ''}],
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['added'], 2)
        doc = Document.objects.get(name='Pasaporte')
        self.assertFalse(doc.file)  # sin archivo: pendiente de subir
        self.assertEqual(doc.uploaded_by, self.owner)
        # La página de documentos del viaje renderiza sin romperse
        page = self.client.get(reverse('document_list', kwargs={'trip_pk': self.trip.pk}))
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, 'Pasaporte')

    # ── Validación general ──

    def test_tipo_desconocido_devuelve_400(self):
        self.client.force_login(self.owner)
        response = self._post({'kind': 'galletas', 'expenses': []})
        self.assertEqual(response.status_code, 400)

    def test_rechaza_no_miembros(self):
        self.client.force_login(self.foraneo)
        response = self._post({'kind': 'expenses', 'expenses': []})
        self.assertEqual(response.status_code, 403)

    def test_rechaza_metodo_get(self):
        self.client.force_login(self.owner)
        response = self.client.get(
            reverse('api_ia_add_trip_data', kwargs={'trip_pk': self.trip.pk}))
        self.assertEqual(response.status_code, 405)

    def test_rechaza_json_invalido(self):
        self.client.force_login(self.owner)
        response = self.client.post(
            reverse('api_ia_add_trip_data', kwargs={'trip_pk': self.trip.pk}),
            data='esto no es json',
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 400)