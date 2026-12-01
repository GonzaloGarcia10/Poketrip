"""
Genera la versión estática del sitio público de PokeTrip para GitHub Pages.

GitHub Pages solo sirve archivos estáticos, por lo que aquí se renderizan las
plantillas públicas (home y política de cookies) y se copian los archivos
estáticos. La app completa (login, viajes, gastos, IA) sigue necesitando el
backend Django.

Uso:
    python scripts/build_gh_pages.py

El resultado se genera en `dist/`, listo para publicarse en la rama `gh-pages`
y servir la web en https://gonzalgarcia10.github.io/poketrip/
"""

import datetime
import re
import shutil
import sys
from pathlib import Path

import django
from django.conf import settings

BASE_DIR = Path(__file__).resolve().parent.parent
DIST_DIR = BASE_DIR / 'dist'

# URL pública del sitio en GitHub Pages. IMPORTANTE: GitHub Pages distingue
# mayúsculas de minúsculas en el host *y* en el prefijo (nombre del repo), así
# que hay que mantener exactamente "GonzaloGarcia10" (CamelCase) y "Poketrip".
SITE_URL = 'https://GonzaloGarcia10.github.io/Poketrip'
# A donde apuntan los botones de login/registro (no hay backend en Pages).
APP_URL = 'https://github.com/GonzaloGarcia10/Poketrip'
# Dominio antiguo del sitio, que se sustituye por la URL de GitHub Pages.
LEGACY_DOMAIN = 'https://poketrip.es'

# Configuración mínima de Django: solo lo necesario para renderizar plantillas
# y resolver las URLs de los estáticos. No se usa ninguna base de datos.
settings.configure(
    DEBUG=True,
    USE_TZ=True,
    ROOT_URLCONF='scripts.static_urls',
    INSTALLED_APPS=[
        'django.contrib.staticfiles',
    ],
    TEMPLATES=[
        {
            'BACKEND': 'django.template.backends.django.DjangoTemplates',
            'DIRS': [BASE_DIR / 'templates'],
            'APP_DIRS': True,
        },
    ],
    # El sitio se publica bajo /Poketrip/, así que los estáticos usan ese prefijo.
    STATIC_URL='/Poketrip/static/',
    STATICFILES_DIRS=[BASE_DIR / 'static'],
)
django.setup()

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from django.template import engines  # noqa: E402

template_engine = engines['django']


def render_template(name: str) -> str:
    return template_engine.get_template(name).render()


def adapt_urls(html: str, depth: int = 0) -> str:
    """Adapta el HTML renderizado al entorno estático de GitHub Pages."""
    # Prefijo para los enlaces relativos según la profundidad de la página
    # (la home está en la raíz del sitio; la política de cookies, un nivel abajo).
    base = '../' * depth if depth else './'

    # Enlaces de navegación que no existen en el sitio estático.
    html = html.replace('href="/"', f'href="{base}"')
    html = html.replace('href="/accounts/login/"', f'href="{APP_URL}"')
    html = html.replace('href="/accounts/register/"', f'href="{APP_URL}"')
    html = html.replace('href="/politica-de-cookies/"', f'href="{base}politica-de-cookies/"')

    # Dominio antiguo -> URL de GitHub Pages.
    html = html.replace(f'{LEGACY_DOMAIN}/', f'{SITE_URL}/')
    html = html.replace(LEGACY_DOMAIN, SITE_URL)
    # og:image y twitter:image combinan el dominio con {% static %}, lo que
    # produce un doble prefijo /Poketrip/Poketrip; se corrige aquí.
    html = html.replace(f'{SITE_URL}/Poketrip/static/', f'{SITE_URL}/static/')

    return html


def _404() -> str:
    return f'''<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Página no encontrada · PokeTrip</title>
  <meta name="robots" content="noindex">
  <link rel="icon" type="image/svg+xml" href="/Poketrip/static/favicon.svg">
  <link rel="stylesheet" href="/Poketrip/static/css/public.css">
</head>
<body class="pk">
  <main style="min-height: 60vh; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; padding: 20px;">
    <h1 style="font-size: 3rem; font-weight: 800; margin-bottom: 8px;">404</h1>
    <p style="margin-bottom: 24px;">La página que buscas no existe.</p>
    <a href="/Poketrip/" class="pk-btn pk-btn--primary">Volver al inicio</a>
  </main>
</body>
</html>
'''


def _robots() -> str:
    """robots.txt adaptado: sin rutas Dinámicas y sitemap en el dominio Pages."""
    robots = (BASE_DIR / 'templates' / 'robots.txt').read_text(encoding='utf-8')
    lines = [line for line in robots.splitlines() if not line.startswith('Disallow:')]
    return '\n'.join(lines).replace(f'{LEGACY_DOMAIN}/sitemap.xml', f'{SITE_URL}/sitemap.xml') + '\n'


def _sitemap() -> str:
    sitemap = (BASE_DIR / 'templates' / 'sitemap.xml').read_text(encoding='utf-8')
    sitemap = sitemap.replace(LEGACY_DOMAIN, SITE_URL)
    today = datetime.date.today().isoformat()
    return re.sub(r'<lastmod>.*?</lastmod>', f'<lastmod>{today}</lastmod>', sitemap)


def build() -> None:
    shutil.rmtree(DIST_DIR, ignore_errors=True)
    (DIST_DIR / 'politica-de-cookies').mkdir(parents=True)

    # Páginas públicas.
    (DIST_DIR / 'index.html').write_text(
        adapt_urls(render_template('public/home.html')), encoding='utf-8'
    )
    (DIST_DIR / 'politica-de-cookies' / 'index.html').write_text(
        adapt_urls(render_template('public/politica_cookies.html'), depth=1),
        encoding='utf-8',
    )
    (DIST_DIR / '404.html').write_text(_404(), encoding='utf-8')

    # Estáticos (CSS, JS, favicon), sin basura del sistema.
    shutil.copytree(
        BASE_DIR / 'static',
        DIST_DIR / 'static',
        ignore=shutil.ignore_patterns('.DS_Store'),
    )

    # SEO.
    (DIST_DIR / 'robots.txt').write_text(_robots(), encoding='utf-8')
    (DIST_DIR / 'sitemap.xml').write_text(_sitemap(), encoding='utf-8')

    print(f'Sitio estático generado en {DIST_DIR}')
    print(f'Público en: {SITE_URL}/')


if __name__ == '__main__':
    build()
