"""4. Tests funcionales / E2E: recorridos completos de usuario."""
from django.contrib.auth.models import User
from django.urls import reverse

from tests.base import PoketripTestCase
from trips.models import Expense, Trip, TripMembership


class ColaboracionJourneyTests(PoketripTestCase):
    """Ana crea un viaje e invita a Bea; Bea se registra y acepta."""

    def test_recorrido_completo_de_colaboracion(self):
        # 1. Ana se registra
        self.client.post(reverse('register'), {
            'username': 'ana', 'email': 'ana@example.com',
            'password1': 'TestPass2026!x', 'password2': 'TestPass2026!x',
        })
        # 2. Ana crea un viaje
        self.client.post(reverse('trip_create'), {
            'title': 'Viaje conjunt', 'destination': 'Lisboa',
            'start_date': '2026-11-02', 'end_date': '2026-11-06',
            'currency': 'EUR',
        })
        trip = Trip.objects.get(title='Viaje conjunt')

        # 3. Ana invita a Bea por email
        response = self.client.post(
            reverse('trip_invite', kwargs={'trip_pk': trip.pk}),
            {'email': 'bea@example.com', 'role': 'invitado'},
        )
        self.assertEqual(response.status_code, 302)
        invitation = TripMembership.objects.get(trip=trip, invited_email='bea@example.com')
        self.assertEqual(invitation.status, 'pending')

        # 4. Bea se registra
        self.client.post(reverse('register'), {
            'username': 'bea', 'email': 'bea@example.com',
            'password1': 'TestPass2026!x', 'password2': 'TestPass2026!x',
        })

        # 5. Bea abre el enlace de invitación y la acepta
        response = self.client.get(
            reverse('trip_accept_invite', args=[invitation.token]))
        self.assertEqual(response.status_code, 302)
        invitation.refresh_from_db()
        self.assertEqual(invitation.status, 'accepted')
        self.assertEqual(invitation.user.username, 'bea')

        # 6. El viaje de Ana aparece en el dashboard de Bea
        response = self.client.get(reverse('dashboard'))
        self.assertContains(response, 'Viaje conjunt')

        # 7. Ana ve a Bea como miembro en el detalle
        self.client.post(reverse('logout'))
        self.client.force_login(User.objects.get(username='ana'))
        response = self.client.get(reverse('trip_detail', kwargs={'pk': trip.pk}))
        self.assertContains(response, 'bea')

    def test_invitado_anonimo_es_llevado_a_login(self):
        ana = self.make_user('ana2')
        trip = self.make_trip(ana)
        invitation = TripMembership.objects.create(trip=trip, invited_email='bea2@example.com')
        response = self.client.get(
            reverse('trip_accept_invite', args=[invitation.token]))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response['Location'])


class PerfilJourneyTests(PoketripTestCase):
    def test_usuario_actualiza_su_perfil(self):
        user = self.make_user('perfil_old', email='old@example.com')
        self.client.force_login(user)
        response = self.client.post(reverse('profile'), {
            'username': 'perfil_new',
            'first_name': 'Per', 'last_name': 'Il',
            'email': 'new@example.com',
        })
        self.assertEqual(response.status_code, 302)
        user.refresh_from_db()
        self.assertEqual(user.username, 'perfil_new')
        self.assertEqual(user.email, 'new@example.com')


class GastosJourneyTests(PoketripTestCase):
    def test_registrar_gastos_y_verlos_en_el_detalle(self):
        owner = self.make_user('gastos_user')
        trip = self.make_trip(owner, budget=100)
        self.client.force_login(owner)
        self.client.post(reverse('expense_list', kwargs={'trip_pk': trip.pk}), {
            'concept': 'Bus', 'amount': '25.00', 'category': 'transport',
            'currency': 'EUR', 'date': '2026-05-11', 'date_end': '', 'notes': '',
        })
        response = self.client.get(reverse('trip_detail', kwargs={'pk': trip.pk}))
        self.assertContains(response, '25.00 EUR')
        # La vista global de gastos también los incluye
        response = self.client.get(reverse('expenses_global'))
        self.assertContains(response, 'Bus')