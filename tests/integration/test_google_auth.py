"""Tests del login/registro con Google.

Cubren lo verificado manualmente en producción:
  - sin credenciales el botón Google se oculta y la URL del OAuth redirige
    al login con un aviso (nunca un 500),
  - con credenciales (variables de entorno) el botón aparece y el guard
    redirige a accounts.google.com con client_id y redirect_uri correctos,
  - el adapter prioriza las credenciales de entorno sobre las SocialApp de
    la base de datos (sin esto, allauth lanza MultipleObjectsReturned).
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