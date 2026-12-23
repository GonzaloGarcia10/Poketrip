"""Tests del SEO técnico: robots.txt, sitemap.xml y meta robots."""
from django.test import override_settings

from tests.base import PoketripTestCase


class RobotsSitemapTests(PoketripTestCase):
    @override_settings(SITE_PROTOCOL='https', SITE_DOMAIN='poketrip.es')
    def test_robots_apunta_al_sitemap_en_dominio_publico(self):
        response = self.client.get('/robots.txt')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/plain')
        body = response.content.decode()
        self.assertIn('Sitemap: https://poketrip.es/sitemap.xml', body)
        # Zonas privadas bloqueadas
        self.assertIn('Disallow: /trips/', body)
        self.assertIn('Disallow: /admin/', body)

    @override_settings(SITE_PROTOCOL='http', SITE_DOMAIN='localhost:8000')
    def test_robots_sin_sitemap_en_dominio_local(self):
        # En local no hay dominio público que declarar en robots.txt.
        response = self.client.get('/robots.txt')
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('Sitemap:', response.content.decode())

    def test_sitemap_sin_urls_en_dominio_local(self):
        # Sin dominio público no se declaran URLs absolutas inventadas.
        response = self.client.get('/sitemap.xml')
        self.assertEqual(response.status_code, 200)
        body = response.content.decode()
        self.assertIn('<urlset', body)
        self.assertNotIn('localhost', body)
        self.assertNotIn('127.0.0.1', body)

    def test_landing_declara_seo_tecnico_completo(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        body = response.content.decode()
        # Título y descripción orientados a la búsqueda
        self.assertIn('Planificador de viajes', body)
        self.assertIn('content="index, follow', body)
        # Imagen social en PNG con dimensiones reales
        self.assertIn('og:image', body)
        self.assertIn('poketrip-social', body)
        self.assertIn('twitter:image', body)
        self.assertIn('og:image:width', body)
        # Datos estructurados
        for kind in ('WebSite', 'SoftwareApplication', 'FAQPage'):
            self.assertIn(f'"@type": "{kind}"', body)
        # Enlaces internos descriptivos y salto de contenido
        self.assertIn('pk-skip-link', body)
        self.assertIn('href="#como-funciona"', body)

    @override_settings(SITE_PROTOCOL='https', SITE_DOMAIN='poketrip.es')
    def test_sitemap_es_xml_valido_con_home(self):
        response = self.client.get('/sitemap.xml')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/xml')
        body = response.content.decode()
        self.assertIn('<urlset', body)
        self.assertIn('<loc>https://poketrip.es/</loc>', body)
        self.assertIn('<loc>https://poketrip.es/politica-de-cookies/</loc>', body)