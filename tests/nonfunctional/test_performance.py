"""5. Tests no funcionales: recuento de consultas (detección de N+1)
y ráfagas de peticiones en proceso.

El test de estrés propiamente dicho (carga contra un servidor en marcha)
está en `scripts/load_test.py`.
"""
from datetime import date
from decimal import Decimal

from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from tests.base import PoketripTestCase
from trips.models import Expense, Reservation, TripDay, TripMembership


class QueryCountTests(PoketripTestCase):
    """Las vistas principales deben renderizarse con un número acotado
    de consultas: sirve de red de seguridad contra problemas N+1."""

    def _seed(self, owner, n_trips=5):
        from datetime import timedelta
        base = date(2026, 6, 1)
        for i in range(n_trips):
            start = base + timedelta(days=i * 10)
            trip = self.make_trip(owner, title=f'Viaje {i}', start=start,
                                  end=start + timedelta(days=4))
            for d in range((trip.end_date - trip.start_date).days + 1):
                TripDay.objects.create(trip=trip,
                                       date=trip.start_date + timedelta(days=d),
                                       day_index=d + 1)
            Expense.objects.create(trip=trip, paid_by=owner, category='food',
                                   concept='Gasto', amount=Decimal('10.00'),
                                   currency='EUR', date=trip.start_date)
            Reservation.objects.create(trip=trip, reservation_type='hotel',
                                       provider='H', start_date=trip.start_date,
                                       end_date=trip.end_date)
            TripMembership.objects.create(trip=trip, user=owner,
                                          role='owner', status='accepted')

    def test_dashboard_con_varios_viajes_menor_acotado(self):
        owner = self.make_user('perf_dash')
        self._seed(owner)
        self.client.force_login(owner)
        with CaptureQueriesContext(connection) as ctx:
            response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertLess(len(ctx.captured_queries), 30,
                        f'Dashboard con {len(ctx.captured_queries)} consultas '
                        '(posible N+1)')

    def test_detalle_viaje_menor_acotado(self):
        owner = self.make_user('perf_detail')
        trip = self.make_trip(owner)
        for d in range(5):
            TripDay.objects.create(trip=trip, date=trip.start_date + date.resolution * d,
                                   day_index=d + 1)
        self.client.force_login(owner)
        with CaptureQueriesContext(connection) as ctx:
            response = self.client.get(reverse('trip_detail', kwargs={'pk': trip.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertLess(len(ctx.captured_queries), 50,
                        f'Detalle con {len(ctx.captured_queries)} consultas '
                        '(posible N+1)')


class SmokeBurstTests(PoketripTestCase):
    """Ráfaga secuencial de peticiones: todas deben responder 200."""

    def test_rafaga_de_peticiones(self):
        for i in range(25):
            response = self.client.get(reverse('home'))
            self.assertEqual(response.status_code, 200, f'fallo en petición {i}')
        for i in range(10):
            response = self.client.get(reverse('login'))
            self.assertEqual(response.status_code, 200, f'fallo en login {i}')