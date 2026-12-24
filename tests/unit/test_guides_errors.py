"""Tests de las guías de destino públicas (/guias/) y de error 404/500."""
import os
from datetime import date

from django.conf import settings
from django.template.loader import get_template, render_to_string
from django.test import RequestFactory, SimpleTestCase, override_settings
from django.urls import reverse

from tests.base import PoketripTestCase
from trips.guides import GUIDES, GUIDES_BY_SLUG, get_guide


class GuidesDataIntegrityTests(SimpleTestCase):
    """Los datos editoriales deben mantenerse coherentes: los slugs de
    related existe, las portadas están en disco y las metas cumplen los
    límites de longitud que renderiza Google."""

    REQUIRED_KEYS = (
        'slug', 'cover', 'meta_title', 'meta_description', 'h1', 'kicker',
        'destination', 'intro', 'sections', 'faq', 'related',
        'example_trip_slug',
    )

    def test_related_apunta_a_guias_existentes(self):
        for guide in GUIDES:
            for slug in guide['related']:
                self.assertIn(slug, GUIDES_BY_SLUG, f"{guide['slug']} → {slug}")
                self.assertNotEqual(slug, guide['slug'])

    def test_covers_existen_en_disc(self):
        for guide in GUIDES:
            path = os.path.join(settings.BASE_DIR, 'static', guide['cover'])
            self.assertTrue(os.path.exists(path), guide['cover'])

    def test_campos_completos_y_meta_dentro_de_limites(self):
        for guide in GUIDES:
            for key in self.REQUIRED_KEYS:
                self.assertIn(key, guide, guide['slug'])
            self.assertLessEqual(len(guide['meta_title']), 75, guide['slug'])
            self.assertLessEqual(
                len(guide['meta_description']), 170, guide['slug'])
            self.assertGreaterEqual(len(guide['faq']), 3, guide['slug'])
            self.assertGreaterEqual(len(guide['sections']), 4, guide['slug'])
            self.assertTrue(guide['intro'], guide['slug'])

    def test_slugs_unicos(self):
        slugs = [guide['slug'] for guide in GUIDES]
        self.assertEqual(len(slugs), len(set(slugs)))


class GuidesTests(PoketripTestCase):
    def test_index_lista_todas_las_guias(self):
        response = self.client.get(reverse('guides_index'))
        self.assertEqual(response.status_code, 200)
        body = response.content.decode()
        self.assertIn('index, follow', body)
        for guide in GUIDES:
            self.assertIn(guide['h1'], body)
            self.assertIn(f"/guias/{guide['slug']}/", body)

    def test_detalle_completo_para_cada_guia(self):
        for guide in GUIDES:
            response = self.client.get(
                reverse('guide_detail', args=[guide['slug']]))
            self.assertEqual(response.status_code, 200, guide['slug'])
            body = response.content.decode()
            self.assertIn(guide['h1'], body)
            self.assertIn(guide['meta_description'], body)
            self.assertIn('"Article"', body)
            self.assertIn('"FAQPage"', body)
            self.assertIn(f"/guias/{guide['slug']}/", body)  # canonical
            for question, _ in guide['faq']:
                self.assertIn(question, body)

    def test_detalle_404_si_slug_inexistente(self):
        response = self.client.get('/guias/slug-fantasma/')
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, 'se perdió en el viaje', status_code=404)

    def test_viaje_ejemplo_solo_si_esta_publicado(self):
        guide = get_guide('que-hacer-en-tokio')
        url = reverse('guide_detail', args=[guide['slug']])
        # Sin viaje publicado: nada de bloque de ejemplo
        body = self.client.get(url).content.decode()
        self.assertNotIn('Ver itinerario', body)
        # Publicado con el slug de ejemplo: aparece el enlace
        owner = self.make_user('owner_example')
        trip = self.make_trip(
            owner, title='Tokio 2027',
            start=date(2027, 4, 5), end=date(2027, 4, 12))
        trip.public_slug = 'tokio-2027'
        trip.is_public = True
        trip.save()
        body = self.client.get(url).content.decode()
        self.assertIn('Ver itinerario', body)
        self.assertIn('/viaje/tokio-2027/', body)

    @override_settings(SITE_PROTOCOL='https', SITE_DOMAIN='poketrip.es')
    def test_sitemap_incluye_guias(self):
        body = self.client.get('/sitemap.xml').content.decode()
        self.assertIn('/guias/que-hacer-en-tokio/', body)
        self.assertIn('/guias/guia-malasia-tailandia/', body)


class ErrorPagesTests(PoketripTestCase):
    def test_404_personalizada_con_estilo_poketrip(self):
        response = self.client.get('/ruta-que-no-existe/')
        self.assertEqual(response.status_code, 404)
        body = response.content.decode()
        self.assertIn('404', body)
        self.assertIn('se perdió en el viaje', body)
        self.assertIn('noindex', body)
        self.assertIn('Volver al inicio', body)

    def test_404_en_rutas_publicas_inventadas(self):
        for url in ('/viaje/slug-fantasma/', '/guias/slug-fantasma/'):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 404)
            self.assertContains(response, 'se perdió en el viaje', status_code=404)

    def test_plantillas_de_error_existen_y_renderizan(self):
        for name in ('400.html', '403.html', '404.html', '500.html'):
            get_template(name)  # no debe lanzar TemplateDoesNotExist
        request = RequestFactory().get('/')
        html = render_to_string('500.html', request=request)
        self.assertIn('500', html)
        self.assertIn('equipaje', html)