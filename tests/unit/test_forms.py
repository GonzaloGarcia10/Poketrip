"""Tests unitarios de los formularios."""
from datetime import date
from decimal import Decimal

from django.core.files.uploadedfile import SimpleUploadedFile

from tests.base import PoketripTestCase
from accounts.forms import RegisterForm
from trips.forms import DocumentForm, ExpenseForm, TripForm


class RegisterFormTests(PoketripTestCase):
    def datos_validos(self, **extra):
        data = {
            'username': 'nuevo_user',
            'email': 'nuevo_user@example.com',
            'password1': 'TestPass2026!x',
            'password2': 'TestPass2026!x',
        }
        data.update(extra)
        return data

    def test_formulario_valido(self):
        form = RegisterForm(data=self.datos_validos())
        self.assertTrue(form.is_valid(), form.errors)

    def test_rechaza_email_duplicado(self):
        self.make_user('existente', email='dup@example.com')
        form = RegisterForm(data=self.datos_validos(email='dup@example.com'))
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)

    def test_rechaza_contrasenas_distintas(self):
        form = RegisterForm(data=self.datos_validos(password2='OtraCosa2026!'))
        self.assertFalse(form.is_valid())

    def test_rechaza_contrasena_corta(self):
        form = RegisterForm(data=self.datos_validos(password1='abc', password2='abc'))
        self.assertFalse(form.is_valid())


class TripFormTests(PoketripTestCase):
    def datos(self, **extra):
        data = {
            'title': 'Viaje X',
            'destination': 'Berlín',
            'start_date': '2026-09-01',
            'end_date': '2026-09-05',
            'currency': 'EUR',
        }
        data.update(extra)
        return data

    def test_valido(self):
        self.assertTrue(TripForm(data=self.datos()).is_valid())

    def test_fin_anterior_a_inicio_da_error(self):
        form = TripForm(data=self.datos(start_date='2026-09-10', end_date='2026-09-05'))
        self.assertFalse(form.is_valid())
        self.assertIn('La fecha de fin no puede ser anterior a la de inicio.',
                      [str(e) for errores in form.errors.values() for e in errores])


class ExpenseFormTests(PoketripTestCase):
    def test_rechaza_fecha_fuera_del_viaje(self):
        owner = self.make_user('owner_exp')
        trip = self.make_trip(owner, start=date(2026, 5, 10), end=date(2026, 5, 14))
        form = ExpenseForm(trip=trip, data={
            'concept': 'Hotel', 'amount': '100.00', 'category': 'accommodation',
            'currency': 'EUR', 'date': '2026-05-20', 'date_end': '', 'notes': '',
        })
        self.assertFalse(form.is_valid())
        self.assertIn('date', form.errors)

    def test_acepta_fecha_dentro_del_viaje(self):
        owner = self.make_user('owner_exp2')
        trip = self.make_trip(owner)
        form = ExpenseForm(trip=trip, data={
            'concept': 'Hotel', 'amount': '100.00', 'category': 'accommodation',
            'currency': 'EUR', 'date': '2026-05-12', 'date_end': '', 'notes': '',
        })
        self.assertTrue(form.is_valid(), form.errors)

    def test_fin_anterior_a_inicio_da_error(self):
        owner = self.make_user('owner_exp3')
        trip = self.make_trip(owner)
        form = ExpenseForm(trip=trip, data={
            'concept': 'X', 'amount': '1.00', 'category': 'other',
            'currency': 'EUR', 'date': '2026-05-12', 'date_end': '2026-05-10',
            'notes': '',
        })
        self.assertFalse(form.is_valid())


class DocumentFormTests(PoketripTestCase):
    def test_rechaza_extension_no_permitida(self):
        form = DocumentForm(data={'name': 'virus'}, files={
            'file': SimpleUploadedFile('malware.exe', b'MZ', content_type='application/octet-stream')
        })
        self.assertFalse(form.is_valid())
        self.assertIn('file', form.errors)

    def test_acepta_pdf(self):
        form = DocumentForm(data={'name': 'Billete'}, files={
            'file': SimpleUploadedFile('billete.pdf', b'%PDF-1.4', content_type='application/pdf')
        })
        self.assertTrue(form.is_valid(), form.errors)