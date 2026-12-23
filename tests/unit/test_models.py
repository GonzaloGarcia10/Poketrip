"""Tests unitarios de los modelos y helpers de PokeTrip."""
from datetime import date
from decimal import Decimal

from django.urls import reverse

from tests.base import PoketripTestCase
from trips.models import Expense, TripDay, TripMembership
from trips.views import _build_trip_summary, _sync_trip_days


class TripModelTests(PoketripTestCase):
    def test_str_incluye_titulo_y_destino(self):
        owner = self.make_user('owner1')
        trip = self.make_trip(owner, title='Ruta Roma', destination='Roma')
        self.assertEqual(str(trip), 'Ruta Roma — Roma')

    def test_build_trip_summary_suma_gastos_y_dias(self):
        owner = self.make_user('owner2')
        trip = self.make_trip(owner, start=date(2026, 5, 10), end=date(2026, 5, 14))
        Expense.objects.create(trip=trip, paid_by=owner, category='food',
                               concept='Cena', amount=Decimal('30.00'),
                               currency='EUR', date=date(2026, 5, 11))
        Expense.objects.create(trip=trip, paid_by=owner, category='transport',
                               concept='Metro', amount=Decimal('20.50'),
                               currency='EUR', date=date(2026, 5, 12))
        summary = {item['label']: item for item in _build_trip_summary(trip)}
        self.assertEqual(summary['Días']['value'], 5)
        self.assertEqual(summary['Gastos']['value'], 2)
        self.assertEqual(summary['Total gastado']['value'], '50.50 EUR')


class TripMembershipTests(PoketripTestCase):
    def test_token_se_autogenera_al_guardar(self):
        owner = self.make_user('owner3')
        trip = self.make_trip(owner)
        membership = TripMembership.objects.create(trip=trip, invited_email='a@b.com')
        self.assertTrue(membership.token)
        self.assertGreaterEqual(len(membership.token), 32)

    def test_tokens_son_unicos(self):
        owner = self.make_user('owner4')
        trip = self.make_trip(owner)
        m1 = TripMembership.objects.create(trip=trip, invited_email='x@y.com')
        m2 = TripMembership.objects.create(trip=trip, invited_email='z@w.com')
        self.assertNotEqual(m1.token, m2.token)

    def test_str_usa_email_cuando_no_hay_usuario(self):
        owner = self.make_user('owner5')
        trip = self.make_trip(owner)
        membership = TripMembership.objects.create(trip=trip, invited_email='inv@y.com')
        self.assertEqual(str(membership), 'inv@y.com — Viaje de prueba (invitado)')


class SyncTripDaysTests(PoketripTestCase):
    def test_genera_un_dia_por_cada_fecha_del_rango(self):
        owner = self.make_user('owner6')
        trip = self.make_trip(owner, start=date(2026, 7, 1), end=date(2026, 7, 5))
        _sync_trip_days(trip)
        days = list(trip.days.order_by('day_index'))
        self.assertEqual([d.date for d in days],
                         [date(2026, 7, i) for i in range(1, 6)])
        self.assertEqual([d.day_index for d in days], [1, 2, 3, 4, 5])

    def test_reindexa_y_borra_dias_fuera_de_rango_nuevo(self):
        owner = self.make_user('owner7')
        trip = self.make_trip(owner, start=date(2026, 7, 1), end=date(2026, 7, 5))
        _sync_trip_days(trip)
        trip.start_date = date(2026, 8, 10)
        trip.end_date = date(2026, 8, 11)
        _sync_trip_days(trip)
        days = list(trip.days.order_by('day_index'))
        self.assertEqual([d.date for d in days], [date(2026, 8, 10), date(2026, 8, 11)])
        self.assertEqual([d.day_index for d in days], [1, 2])

    def test_idempotente_si_no_cambian_las_fechas(self):
        owner = self.make_user('owner8')
        trip = self.make_trip(owner)
        _sync_trip_days(trip)
        before = trip.days.count()
        _sync_trip_days(trip)
        self.assertEqual(trip.days.count(), before)


class ExpenseModelTests(PoketripTestCase):
    def test_ordenados_por_fecha_descendente(self):
        owner = self.make_user('owner9')
        trip = self.make_trip(owner)
        Expense.objects.create(trip=trip, paid_by=owner, category='food',
                               concept='Viejo', amount=Decimal('10.00'),
                               currency='EUR', date=date(2026, 5, 10))
        Expense.objects.create(trip=trip, paid_by=owner, category='food',
                               concept='Nuevo', amount=Decimal('10.00'),
                               currency='EUR', date=date(2026, 5, 14))
        conceptos = [e.concept for e in Expense.objects.all()]
        self.assertEqual(conceptos, ['Nuevo', 'Viejo'])