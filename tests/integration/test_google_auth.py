"""Tests del login/registro con Google.

Cubren lo verificado manualmente en producción:
  - sin credenciales el botón Google se oculta y la URL del OAuth redirige
    al login con un aviso (nunca un 500),
  - con credenciales (variables de entorno) el botón aparece y el guard
    redirige a accounts.google.com con client_id y redirect_uri correctos,
  - el adapter prioriza las credenciales de entorno sobre las SocialApp de
    la base de datos (sin esto, allauth lanza MultipleObjectsReturned),
  - si el email de la cuenta Google ya existe en PokeTrip, la cuenta se
    VINCULA al usuario existente (conserva todos sus datos) y se le avisa;
    si es un email nuevo, se registra automáticamente y se le avisa.
"""
from django.test import RequestFactory, override_settings

from tests.base import PoketripTestCase

GOOGLE_ENV = {
    'google': {
        'SCOPE': ['profile', 'email'],
        'APP': {
            'client_id': 'test-client-id.apps.googleusercontent.com',
            'secret': 'test-secret',
        },
    }
}


class GoogleAuthTests(PoketripTestCase):

    def setUp(self):
        # google_oauth_enabled() cachea 60 s: se resetea entre tests.
        from accounts import views as accounts_views
        accounts_views._GOOGLE_OK_CACHE.update(value=None, ts=0)
        self.addCleanup(
            lambda: accounts_views._GOOGLE_OK_CACHE.update(value=None, ts=0))

    # ── Sin credenciales ──

    def test_guard_sin_credenciales_redirige_al_login(self):
        response = self.client.get('/accounts/google/login/')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], '/accounts/login/')

    def test_guard_sin_credenciales_muestra_aviso(self):
        response = self.client.get('/accounts/google/login/', follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'aún no está disponible')

    def test_login_sin_credenciales_oculta_el_boton_google(self):
        response = self.client.get('/accounts/login/')
        self.assertNotContains(response, 'Continuar con Google')

    def test_register_sin_credenciales_oculta_el_boton_google(self):
        response = self.client.get('/accounts/register/')
        self.assertNotContains(response, 'Continuar con Google')

    def test_habilitado_false_sin_nada_configurado(self):
        from accounts.views import google_oauth_enabled
        self.assertFalse(google_oauth_enabled())

    # ── Con credenciales por variables de entorno ──

    @override_settings(SOCIALACCOUNT_PROVIDERS=GOOGLE_ENV)
    def test_habilitado_true_con_credenciales_de_env(self):
        from accounts.views import google_oauth_enabled
        self.assertTrue(google_oauth_enabled())

    @override_settings(SOCIALACCOUNT_PROVIDERS=GOOGLE_ENV)
    def test_login_con_credenciales_muestra_el_boton_google(self):
        response = self.client.get('/accounts/login/')
        self.assertContains(response, 'Continuar con Google')

    @override_settings(SOCIALACCOUNT_PROVIDERS=GOOGLE_ENV)
    def test_register_con_credenciales_muestra_el_boton_google(self):
        response = self.client.get('/accounts/register/')
        self.assertContains(response, 'Continuar con Google')

    @override_settings(SOCIALACCOUNT_PROVIDERS=GOOGLE_ENV)
    def test_guard_con_credenciales_redirige_a_google(self):
        response = self.client.get('/accounts/google/login/')
        self.assertEqual(response.status_code, 302)
        location = response['Location']
        self.assertTrue(
            location.startswith('https://accounts.google.com/'),
            f'Debe ir a Google, va a: {location[:80]}')
        self.assertIn('client_id=test-client-id.apps.googleusercontent.com',
                      location)
        self.assertIn('redirect_uri=', location)
        self.assertIn('callback', location)

    # ── Adapter: entorno por delante de la BD ──

    def test_adapter_prioriza_credenciales_de_env_sobre_bd(self):
        from allauth.socialaccount.models import SocialApp
        from accounts.adapters import SocialAccountAdapter

        SocialApp.objects.create(
            provider='google', name='Google BD',
            client_id='bd-client-id', secret='bd-secret')
        request = RequestFactory().get('/accounts/google/login/')
        adapter = SocialAccountAdapter(request)

        # Con credenciales de entorno debe devolver las de entorno aunque
        # exista una SocialApp en BD (antes: MultipleObjectsReturned).
        with override_settings(SOCIALACCOUNT_PROVIDERS=GOOGLE_ENV):
            app = adapter.get_app(request, 'google')
            self.assertEqual(
                app.client_id, 'test-client-id.apps.googleusercontent.com')

    def test_habilitado_true_con_socialapp_en_bd(self):
        from allauth.socialaccount.models import SocialApp
        from accounts.views import google_oauth_enabled

        SocialApp.objects.create(
            provider='google', name='Google', client_id='c', secret='s')
        self.assertTrue(google_oauth_enabled())


class GoogleLinkingTests(PoketripTestCase):
    """Vinculación de cuentas Google con cuentas PokeTrip existentes:
    si el email ya existe, la cuenta de Google se vincula al usuario
    (conserva todos sus datos) y se le avisa con un mensaje; si el email
    es nuevo, se registra automáticamente y también se le avisa."""

    UID = 'uid-google-test'

    def setUp(self):
        from django.contrib.messages.storage.fallback import FallbackStorage
        from django.contrib.sessions.backends.db import SessionStore
        self.request = RequestFactory().get('/accounts/google/login/callback/')
        self.request.session = SessionStore()
        self.request._messages = FallbackStorage(self.request)

    def _adapter(self):
        from accounts.adapters import SocialAccountAdapter
        return SocialAccountAdapter(self.request)

    def _social_login(self, email, uid=None):
        """Simula el SocialLogin que produce el callback de Google."""
        from unittest import mock
        from allauth.account.models import EmailAddress
        from allauth.socialaccount.models import SocialAccount, SocialLogin
        from django.contrib.auth.models import User

        account = SocialAccount(provider='google', uid=uid or self.UID)
        # Evita instanciar el provider real dentro de connect().
        account._provider = mock.Mock()
        return SocialLogin(
            user=User(email=email),
            account=account,
            email_addresses=[EmailAddress(email=email, verified=True)],
        )

    # ── Vinculación con cuentas existentes ──

    def test_vincula_por_emailaddress_verificado(self):
        from allauth.account.models import EmailAddress
        from allauth.socialaccount.models import SocialAccount

        user = self.make_user('linka_verif', email='linkaverif@example.com')
        EmailAddress.objects.create(
            user=user, email='linkaverif@example.com', verified=True, primary=True)
        sl = self._social_login('LINKAVERIF@EXAMPLE.COM')  # no distingue mayúsculas
        self._adapter().pre_social_login(self.request, sl)

        account = SocialAccount.objects.get(provider='google', uid=self.UID)
        self.assertEqual(account.user, user)
        self.assertTrue(sl.is_existing)

    def test_vincula_por_columna_email_del_usuario(self):
        # Usuario creado directamente: no tiene EmailAddress, solo User.email.
        from allauth.socialaccount.models import SocialAccount

        user = self.make_user('linka_column', email='linkacolumn@example.com')
        sl = self._social_login('linkacolumn@example.com')
        self._adapter().pre_social_login(self.request, sl)

        account = SocialAccount.objects.get(provider='google', uid=self.UID)
        self.assertEqual(account.user, user)

    def test_email_nuevo_no_vincula_nada(self):
        from allauth.socialaccount.models import SocialAccount

        sl = self._social_login('nadie@example.com')
        self._adapter().pre_social_login(self.request, sl)
        self.assertFalse(SocialAccount.objects.filter(
            provider='google', uid=self.UID).exists())
        self.assertIsNone(sl.account.user_id)

    def test_mensaje_al_vincular_con_cuenta_existente(self):
        from django.contrib.messages import get_messages

        self.make_user('linka_msg', email='linkamsg@example.com')
        sl = self._social_login('linkamsg@example.com')
        self._adapter().pre_social_login(self.request, sl)
        textos = [str(m) for m in get_messages(self.request)]
        self.assertTrue(any('vinculado' in t for t in textos), textos)

    def test_vinculacion_acepta_invitaciones_pendientes(self):
        from trips.models import TripMembership

        user = self.make_user('linka_invita', email='linkainvita@example.com')
        trip = self.make_trip(user, title='Viaje con invitación')
        TripMembership.objects.create(
            trip=trip, invited_email='linkainvita@example.com',
            role='invitado', status='pending')
        sl = self._social_login('linkainvita@example.com')
        self._adapter().pre_social_login(self.request, sl)

        membership = TripMembership.objects.get(
            invited_email='linkainvita@example.com')
        self.assertEqual(membership.status, 'accepted')
        self.assertEqual(membership.user, user)

    # ── Cuentas nuevas: registro automático + aviso ──

    def test_registro_nuevo_crea_usuario_cuenta_y_avisa(self):
        from allauth.socialaccount.models import SocialAccount
        from django.contrib.messages import get_messages

        sl = self._social_login('regnenuevo@example.com')
        user = self._adapter().save_user(self.request, sl)
        self.assertTrue(user.pk)
        self.assertTrue(SocialAccount.objects.filter(
            provider='google', uid=self.UID, user=user).exists())
        textos = [str(m) for m in get_messages(self.request)]
        self.assertTrue(any('registrado' in t for t in textos), textos)

    def test_registro_nuevo_envia_correo_bienvenida(self):
        from django.core import mail

        sl = self._social_login('correoGoog@example.com')
        user = self._adapter().save_user(self.request, sl)
        self.assertEqual(len(mail.outbox), 1)
        msg = mail.outbox[0]
        self.assertEqual(msg.to, ['correoGoog@example.com'])
        self.assertIn('PokeTrip', msg.subject)
        self.assertTrue(msg.alternatives, 'El correo debe incluir alternativa HTML')
        html = msg.alternatives[0][0]
        # Mensaje adaptado al registro con Google
        self.assertIn('Entraste con tu cuenta de Google', html)
        self.assertIn('Entrar en PokeTrip', html)
        self.assertNotIn('El equipo de PokeTrip', html)
        self.assertNotIn('El equipo de PokeTrip', msg.body)

    def test_vinculacion_a_cuenta_existente_no_envia_correo(self):
        """Vincular Google a una cuenta ya creada no dispara bienvenida."""
        from django.core import mail

        self.make_user('ya_tenia_cuenta', email='vincula@ejemplo.com')
        sl = self._social_login('vincula@ejemplo.com')
        self._adapter().pre_social_login(self.request, sl)
        self.assertEqual(len(mail.outbox), 0)

    def test_usuario_retornante_no_duplica_cuenta(self):
        from allauth.socialaccount.models import SocialAccount

        user = self.make_user('retorna', email='retorna@example.com')
        SocialAccount.objects.create(user=user, provider='google', uid='uid-retorno')
        sl = self._social_login('retorna@example.com', uid='uid-retorno')
        sl.user = user  # cuenta social ya existente → is_existing es True
        self._adapter().pre_social_login(self.request, sl)
        self.assertEqual(
            SocialAccount.objects.filter(user=user, provider='google').count(), 1)