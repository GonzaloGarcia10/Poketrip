"""Tests del SEO técnico: robots.txt, sitemap.xml y meta robots."""
from django.test import override_settings
from django.urls import reverse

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


class JsonLdEmitidoTests(PoketripTestCase):
    """El JSON-LD de guías y viajes públicos debe emitirse con el tipo
    application/ld+json: con application/json (json_script de Django) Google
    ignora los datos estructurados y perdemos los rich results."""

    def test_guia_detalle_emite_ld_json(self):
        response = self.client.get('/guias/que-hacer-en-tokio/')
        body = response.content.decode()
        self.assertIn('<script type="application/ld+json">', body)
        for kind in ('Article', 'FAQPage', 'BreadcrumbList'):
            self.assertIn(f'"@type": "{kind}"', body)

    def test_hub_guias_emite_ld_json(self):
        body = self.client.get('/guias/').content.decode()
        self.assertIn('<script type="application/ld+json">', body)
        self.assertIn('"@type": "CollectionPage"', body)

    def _publicar(self):
        from datetime import date
        from trips.models import Trip
        owner = self.make_user('owner_ld')
        trip = self.make_trip(
            owner, title='Tokio 2027', destination='Tokio, Japón',
            start=date(2027, 4, 5), end=date(2027, 4, 8))
        trip.public_slug = trip.build_public_slug()
        trip.is_public = True
        trip.save()
        return trip

    def test_viaje_publico_emite_ld_json(self):
        trip = self._publicar()
        body = self.client.get(
            reverse('public_trip', args=[trip.public_slug])).content.decode()
        self.assertIn('<script type="application/ld+json">', body)

    def test_ld_json_escapa_cierre_de_script(self):
        # Un título malicioso no debe poder cerrar la etiqueta JSON-LD.
        from datetime import date
        owner = self.make_user('owner_ld2')
        trip = self.make_trip(
            owner, title='</script><img src=x onerror=alert(1)>',
            destination='X')
        trip.public_slug = trip.build_public_slug()
        trip.is_public = True
        trip.save()
        body = self.client.get(
            reverse('public_trip', args=[trip.public_slug])).content.decode()
        self.assertEqual(body.count('<script type="application/ld+json">'), 1)
        self.assertNotIn('<img src=x', body)