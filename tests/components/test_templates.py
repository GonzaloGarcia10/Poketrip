"""3. Tests de componente (UI): renderizado de plantillas."""
from django.urls import reverse

from tests.base import PoketripTestCase
from trips.models import Expense
from decimal import Decimal
from datetime import date


class PublicPagesTests(PoketripTestCase):
    def test_home_renderiza(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'PokeTrip')

    def test_pagina_de_cookies_renderiza(self):
        response = self.client.get(reverse('cookie_policy'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'cookies', html=False)


class AuthComponentsTests(PoketripTestCase):
    def test_formulario_de_login_componentes(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode()
        self.assertIn('name="username"', content)
        self.assertIn('name="password"', content)
        self.assertIn('csrfmiddlewaretoken', content)
        self.assertContains(response, 'Iniciar sesión')

    def test_formulario_de_registro_componentes(self):
        response = self.client.get(reverse('register'))
        content = response.content.decode()
        self.assertIn('name="username"', content)
        self.assertIn('name="email"', content)
        self.assertIn('name="password1"', content)
        self.assertIn('name="password2"', content)


class TripDetailComponentsTests(PoketripTestCase):
    def test_detalle_muestra_viaje_resumen_y_miembros(self):
        owner = self.make_user('ui_owner')
        trip = self.make_trip(owner, title='Tokio 2026', destination='Tokio')
        friend = self.make_user('ui_friend', email='ui_friend@example.com')
        from trips.models import TripMembership
        TripMembership.objects.create(trip=trip, user=friend,
                                      role='invitado', status='accepted')
        Expense.objects.create(trip=trip, paid_by=owner, category='food',
                               concept='Sushi', amount=Decimal('42.00'),
                               currency='EUR', date=date(2026, 5, 11))
        self.client.force_login(owner)
        response = self.client.get(reverse('trip_detail', kwargs={'pk': trip.pk}))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode()
        self.assertIn('Tokio 2026', content)
        self.assertIn('Total gastado', content)
        self.assertIn('42.00 EUR', content)
        self.assertIn('ui_friend', content)

    def test_dashboard_muestra_tarjetas_de_viajes(self):
        owner = self.make_user('ui_dash')
        self.make_trip(owner, title='Varsovia', destination='Varsovia')
        self.client.force_login(owner)
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Varsovia')