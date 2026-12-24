"""Tests de rendimiento: compresión gzip del HTML y caché de páginas públicas."""
from django.test import override_settings

from tests.base import PoketripTestCase

CACHE_ON = override_settings(CACHE_PUBLIC_PAGES=True)


class GzipHtmlTests(PoketripTestCase):
    """El HTML debe salir comprimido cuando el navegador lo acepta."""

    def test_guia_comprimida_con_accept_encoding(self):
        response = self.client.get(
            '/guias/que-ver-en-granada/',
            headers={'accept-encoding': 'gzip'},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers.get('Content-Encoding'), 'gzip')

    def test_home_comprimida_con_accept_encoding(self):
        response = self.client.get(
            '/', headers={'accept-encoding': 'gzip'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers.get('Content-Encoding'), 'gzip')


@CACHE_ON
class CachePublicPagesTests(PoketripTestCase):
    """Las páginas públicas anonimizan se sirven desde la caché en memoria."""

    def test_guia_miss_y_hit(self):
        first = self.client.get('/guias/que-ver-en-granada/')
        self.assertEqual(first.headers.get('X-Pk-Cache'), 'miss')
        second = self.client.get('/guias/que-ver-en-granada/')
        self.assertEqual(second.headers.get('X-Pk-Cache'), 'hit')
        self.assertEqual(second.content, first.content)

    def test_home_se_sirve_de_cache(self):
        first = self.client.get('/')
        self.assertEqual(first.headers.get('X-Pk-Cache'), 'miss')
        second = self.client.get('/')
        self.assertEqual(second.headers.get('X-Pk-Cache'), 'hit')

    def test_usuario_autenticado_no_usa_cache(self):
        user = self.make_user('cache_user')
        # Primero calienta la caché de forma anónima.
        self.client.get('/guias/que-ver-en-granada/')
        self.client.login(username='cache_user', password=self.PASSWORD)
        response = self.client.get('/guias/que-ver-en-granada/')
        # La vista se ejecuta fresca: el decorador no marca hit.
        self.assertNotEqual(response.headers.get('X-Pk-Cache'), 'hit')

    def test_parametro_cache_fuerza_version_fresca(self):
        self.client.get('/guias/que-ver-en-granada/')
        response = self.client.get('/guias/que-ver-en-granada/?cache=1')
        self.assertNotEqual(response.headers.get('X-Pk-Cache'), 'hit')

    def test_viaje_publico_se_cachea(self):
        from trips.models import Trip
        trip = self.make_trip(self.make_user('owner_pub'), title='Tokio QA')
        trip.is_public = True
        trip.public_slug = 'tokio-qa-cache'
        trip.save()
        first = self.client.get('/viaje/tokio-qa-cache/')
        self.assertEqual(first.status_code, 200)
        self.assertEqual(first.headers.get('X-Pk-Cache'), 'miss')
        second = self.client.get('/viaje/tokio-qa-cache/')
        self.assertEqual(second.headers.get('X-Pk-Cache'), 'hit')
        self.assertEqual(second.content, first.content)


class CacheDesactivadaTests(PoketripTestCase):
    """Con el flag maestro apagado (como en el resto de tests) no se marca."""

    def test_no_marca_x_pk_cache(self):
        response = self.client.get('/guias/que-ver-en-granada/')
        self.assertIsNone(response.headers.get('X-Pk-Cache'))