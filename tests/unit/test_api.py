"""Tests de API: los endpoints JSON de la aplicación."""
import json

from django.urls import reverse

from tests.base import PoketripTestCase
from trips.models import Trip, TripMembership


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