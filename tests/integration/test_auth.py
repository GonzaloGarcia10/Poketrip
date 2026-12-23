"""Tests de integración del flujo de autenticación completo."""
import re

from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.core import mail
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from tests.base import PoketripTestCase


class RegistroIntegracionTests(PoketripTestCase):
    def test_registro_crea_usuario_e_inicia_sesion(self):
        response = self.client.post(reverse('register'), {
            'username': 'integrado1',
            'email': 'integrado1@example.com',
            'password1': 'TestPass2026!x',
            'password2': 'TestPass2026!x',
        }, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(User.objects.filter(username='integrado1').exists())
        # La sesión queda iniciada: el dashboard responde con el usuario
        self.assertEqual(response.context['user'].username, 'integrado1')

    def test_repetir_username_no_permite_registro(self):
        self.make_user('duplicado')
        response = self.client.post(reverse('register'), {
            'username': 'duplicado',
            'email': 'otro@example.com',
            'password1': 'TestPass2026!x',
            'password2': 'TestPass2026!x',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(email='otro@example.com').exists())

    def test_registro_envia_correo_bienvenida_profesional(self):
        self.client.post(reverse('register'), {
            'username': 'correo_ok',
            'email': 'correo_ok@example.com',
            'password1': 'TestPass2026!x',
            'password2': 'TestPass2026!x',
        }, follow=True)
        self.assertEqual(len(mail.outbox), 1)
        msg = mail.outbox[0]
        self.assertEqual(msg.to, ['correo_ok@example.com'])
        self.assertIn('PokeTrip', msg.subject)
        # Alternativa HTML presente y con el contenido de marca
        self.assertTrue(msg.alternatives, 'El correo debe incluir alternativa HTML')
        html = msg.alternatives[0][0]
        self.assertEqual(msg.alternatives[0][1], 'text/html')
        self.assertIn('Entrar en PokeTrip', html)
        self.assertIn('correo_ok', html)
        self.assertIn('PokeTrip', html)
        # La firma genérica «El equipo de PokeTrip» ya no se usa
        self.assertNotIn('El equipo de PokeTrip', msg.body)
        self.assertNotIn('El equipo de PokeTrip', html)
        # El texto plano también lleva el enlace de entrada
        self.assertIn('http', msg.body)


class LoginIntegracionTests(PoketripTestCase):
    def test_login_correcto_redirige_al_dashboard(self):
        user = self.make_user('login_ok')
        response = self.client.post(reverse('login'), {
            'username': 'login_ok', 'password': self.PASSWORD,
        })
        self.assertEqual(response.status_code, 302)
        self.assertIn('/trips/dashboard/', response['Location'])

    def test_login_incorrecto_muestra_error(self):
        self.make_user('login_mal')
        response = self.client.post(reverse('login'), {
            'username': 'login_mal', 'password': 'no-la-contraseña',
        })
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].errors)

    def test_logout_cierra_la_sesion(self):
        user = self.make_user('logout_user')
        self.client.force_login(user)
        response = self.client.get(reverse('logout'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response['Location'])


class PasswordResetIntegracionTests(PoketripTestCase):
    def test_flujo_completo_de_recuperacion(self):
        user = self.make_user('reset_user', email='reset_user@example.com')

        # 1. Solicita el enlace de recuperación
        response = self.client.post(reverse('password_reset'), {'email': 'reset_user@example.com'})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        body = mail.outbox[0].body

        # 2. Extrae uid y token del enlace del correo
        match = re.search(r'/accounts/password-reset/([^/]+)/([^/]+)/', body)
        self.assertIsNotNone(match, 'El correo no contiene el enlace de recuperación')
        uid, token = match.group(1), match.group(2)

        # 3. Cambia la contraseña con el enlace válido. Django hace el cambio
        # en dos pasos: el primer POST con token redirige a la misma URL con
        # "set-password" (token en sesión, para no filtrarlo por Referer) y
        # el segundo POST envía el formulario.
        response = self.client.post(
            reverse('password_reset_confirm', kwargs={'uidb64': uid, 'token': token}),
            {'new_password1': 'ContraseñaNueva2026!', 'new_password2': 'ContraseñaNueva2026!'},
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn('set-password', response['Location'])
        response = self.client.post(
            response['Location'],
            {'new_password1': 'ContraseñaNueva2026!', 'new_password2': 'ContraseñaNueva2026!'},
        )
        self.assertEqual(response.status_code, 302)

        # 4. Ya puede entrar con la contraseña nueva
        user.refresh_from_db()
        self.assertTrue(user.check_password('ContraseñaNueva2026!'))
        response = self.client.post(reverse('login'), {
            'username': 'reset_user', 'password': 'ContraseñaNueva2026!',
        })
        self.assertEqual(response.status_code, 302)

    def test_token_invalido_no_permite_cambiar(self):
        user = self.make_user('reset_mal')
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        response = self.client.post(
            reverse('password_reset_confirm', kwargs={'uidb64': uid, 'token': 'token-falso'}),
            {'new_password1': 'Hack12345!x', 'new_password2': 'Hack12345!x'},
        )
        self.assertNotEqual(response.status_code, 302)
        user.refresh_from_db()
        self.assertFalse(user.check_password('Hack12345!x'))