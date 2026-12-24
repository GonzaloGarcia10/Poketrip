# PokeTrip

**PokeTrip** es una aplicación web de planificación de viajes construida con Django.
Centraliza en un solo sitio todo lo que rodea a un viaje: itinerario día a día,
gastos con control de presupuesto, reservas, documentos y colaboradores — con un
**asistente de IA** que no solo responde, sino que **ejecuta acciones dentro de la
app** (crear viajes, añadir actividades, gastos, reservas o documentos) previa
confirmación del usuario con un clic.

- 🌍 Web: <https://poketrip.es>
- 🧪 Cuenta de demostración: `demo_poketrip` (rellenable con `manage.py seed_demo`)

## Funcionalidades principales

- **Viajes**: título, destino, fechas, presupuesto, moneda y estilo de viaje;
  generación automática de los días del viaje.
- **Itinerario por días**: actividades, transporte, comidas, alojamiento y otras
  entradas con hora, ubicación, coste estimado y estado.
- **Gastos**: por categoría, con vista por viaje y vista global, y aviso cuando
  se supera el presupuesto.
- **Reservas**: vuelos, hoteles, coches y actividades con localizador y fechas.
- **Documentos**: subida de billetes, confirmaciones y PDFs por viaje.
- **Colaboración**: invitaciones por enlace con token para compartir viajes.
- **Guías de destino**: hub `/guias/` con guías indexables (qué ver,
  presupuesto, transporte y FAQ por destino) con enlaces internos hacia
  viajes públicos y el registro.
- **Páginas de error personalizadas** (400/403/404/500) con la estética
  de PokeTrip y enlaces útiles.
- **Viaje público compartible**: cada viaje puede publicarse con un link
  (`/viaje/<slug>/`) con itinerario, presupuesto y gastos por categoría —
  sin documentos, localizadores ni datos personales. Las páginas públicas
  entran al sitemap y son indexables (SEO + compartir).
- **Asistente IA** con streaming (SSE) y acciones confirmables con un clic.
- **Restaurantes recomendados por zona** vía Foursquare Places, mostrados en el
  chat como tarjetas confirmables que se añaden al itinerario (dormante hasta
  configurar `FSQ_API_KEY`).
- **Info del destino en tiempo real**: clima y geocodificación (Open-Meteo),
  datos de país (REST Countries v4 vía jsDelivr) y tipo de cambio (Frankfurter).
- **Autenticación**: registro, login, recuperación de contraseña con email
  (Resend) e **inicio de sesión con Google** (OAuth, con vinculación de cuenta
  existente por email).
- **SEO técnico**: robots.txt y sitemap.xml sirvidos desde Django, verificación
  de Google Search Console por vista, páginas de app en `noindex, follow` y
  imagen social para OG/Twitter.
- **Diseño propio** «Warm Travel Studio»: paleta y tipografías autoalojadas
  (RGPD), portadas ilustradas por destino (SVG), modo responsive completo e
  incluye barra de navegación inferior en móvil.

### Cuenta demo y `seed_demo`

El comando `seed_demo` rellena la cuenta de demostración con 6 viajes realistas
(Tokio, Lisboa, Berlín, Edimburgo/Escocia, Alpes y Malasia-Tailandia):
itinerarios con landmarks reales, gastos por categoría, reservas y documentos
PDF generados. Es **no destructivo** por defecto (solo rellena viajes vacíos);
con `--force` reconstruye. Se ejecuta automáticamente en el arranque de
producción (`railway.json` → `startCommand`), por lo que la demo se mantiene
siempre llena:

```bash
python manage.py seed_demo            # rellena huecos, nunca pisa contenido
python manage.py seed_demo --force    # reconstruye desde cero
```

Las portadas ilustradas (`static/img/covers/`) se eligen por palabra clave del
destino (`trips/covers.py`) y se muestran en las tarjetas de viaje y como banner
en el detalle.

## Dependencias principales

- `Django` — framework y renderizado de plantillas.
- `python-decouple`, `dj-database-url` — configuración por entorno.
- `psycopg2-binary` + `PostgreSQL` — base de datos en producción.
- `gunicorn` + `whitenoise` — servidor y estáticos en producción.
- `Pillow` — gestión de imágenes (avatares).
- `django-anymail` — email transaccional vía Resend.
- `openai` — cliente del asistente IA (API compatible; qdiv0 o OpenAI).
- `requests` — integraciones externas (Foursquare, Open-Meteo, etc.).

## Arquitectura

Monolito Django con dos apps:

- `accounts`: autenticación, registro, perfil, OAuth de Google.
- `trips`: toda la lógica de negocio (viajes, días, itinerario, gastos,
  reservas, documentos, invitaciones, IA, Foursquare, portadas).

La entidad central es `Trip`, de la que dependen el resto de modelos.

```text
poketrip/          Configuración del proyecto Django (settings, urls, views SEO)
accounts/          Autenticación, registro, perfil y Google OAuth
trips/             Viajes e itinerario, gastos, reservas, documentos e IA
  covers.py        Mapping destino → portada ilustrada
  places.py        Cliente Foursquare Places (restaurantes por zona)
  management/commands/seed_demo.py   Seed de la cuenta demo
templates/         Plantillas HTML compartidas (base, públicas, sitemap)
static/            CSS, fuentes autoalojadas, JS e ilustraciones SVG
static/img/covers/ Portadas ilustradas por destino
media/             Archivos subidos por los usuarios
tests/             Suite por capas (unit, integration, components,
                   functional, nonfunctional)
scripts/           build_gh_pages, deploy_railway, smoke_production, load_test
```

## Variables de entorno

Principales (ver `.env.example`):

```env
SECRET_KEY=
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
CSRF_TRUSTED_ORIGINS=
DATABASE_URL=sqlite:///db.sqlite3

# Asistente IA (qdiv0 u otra API compatible con OpenAI)
QDIV0_API_KEY=
QDIV0_API_BASE=          # p. ej. https://api.qdiv0.com/v1
QDIV0_MODEL=             # p. ej. unlimited:qwen/qwen4-35b
QDIV0_REASONING_EFFORT=low

# Email transaccional (Resend)
RESEND_API_KEY=
DEFAULT_FROM_EMAIL=noreply@tudominio.com

# Dominio público (sitemap/robots/emails)
SITE_DOMAIN=
SITE_PROTOCOL=

# Google OAuth
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=

# Foursquare Places (restaurantes por zona; opcional)
FSQ_API_KEY=
```

Los antiguos `OPENAI_*` siguen aceptándose como respaldo de `QDIV0_*`.

## Instalación en local

```bash
git clone https://github.com/GonzaloGarcia10/Poketrip.git
cd Poketrip
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # y rellenar valores
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Aplicación en <http://127.0.0.1:8000/>.

### Docker Compose

```bash
docker compose up --build          # web en :8000
docker compose --profile production up --build   # con Nginx (requiere certs)
```

## Despliegue (Railway)

La app vive en Railway con PostgreSQL gestionado y dominio propio
(`poketrip.es` + `poketrip-production.up.railway.app`). El arranque
(`railway.json` → `startCommand`) ejecuta `migrate`, `collectstatic` y
`seed_demo` antes de lanzar Gunicorn.

Puntos clave de configuración:

- `SECURE_SSL_REDIRECT=False`: el proxy de Railway manda
  `X-Forwarded-Proto: https` (el proyecto lo confía con
  `SECURE_PROXY_SSL_HEADER`); con `True` el healthcheck de Railway falla.
- Healthcheck: `GET /accounts/login/` → `healthcheck.railway.app` debe estar en
  `ALLOWED_HOSTS`.
- `SITE_DOMAIN`/`SITE_PROTOCOL` activan la línea `Sitemap:` en robots.txt y los
  enlaces absolutos de emails.
- Los emails (Resend) solo salen desde dominios verificados en su cuenta.
- Los subidos a `media/` son efímeros en Railway (sin volumen): las portadas de
  la demo viven en `static/` para sobrevivir a los deploys.

Scripts: `scripts/deploy_railway.sh` (bootstrap), `scripts/build_gh_pages.py`
(sitio público estático en GitHub Pages), `scripts/smoke_production.py`
(verificaciones post-deploy) y `scripts/load_test.py` (estrés).

## Tests

Suite en `tests/` por capas (unit, integration, components, functional,
nonfunctional) + `trips/tests.py`. Ejecutar:

```bash
python manage.py test
```

Garantías de la suite: **nunca** envía emails, **nunca** llama a la API de IA,
Google, Foursquare ni Open-Meteo (credenciales forzadas a vacías/simuladas en
`tests/base.py`). Cubre entre otras cosas: protocolo SSE del chat IA (crear
viaje, añadir items/gastos/reservas/documentos), guard de Google OAuth sin
credenciales, SEO (robots/sitemap/verificación), seed demo (idempotencia y
PDFs reales) y recuento de consultas (N+1).

### Gates antes de subir

1. **Hook `pre-push`** (`.githooks/`): corre la suite antes de cada push.
   Activar una vez por clon: `git config core.hooksPath .githooks`.
   Bypass: `SKIP_TESTS=1 git push`.
2. **GitHub Action** `.github/workflows/tests.yml`: suite completa en cada push
   a `main` y cada PR (Python 3.11 + `collectstatic`).

## Diseño «Warm Travel Studio»

- **Tipografía**: `Outfit` (titulares) + `Plus Jakarta Sans` (cuerpo),
  autoalojadas en `static/fonts/` con `@font-face` (sin Google Fonts, RGPD).
- **Paleta**: papel `#f6f4f0`, tinta `#1c1917`, teal `#0f766e`/`#115e59`,
  ámbar `#f5c542`; tokens en `:root` de `static/css/global.css` y
  `static/css/public.css`.
- **Portadas de viaje**: SVG ilustrados por destino (Fuji y torii para Tokio,
  tranvía 28 para Lisboa, Fernsehturm para Berlín…) en tarjetas y banner de
  detalle; fallback genérico para destinos desconocidos.
- **Mobile**: layout adaptado con barra de navegación inferior; soporte de
  `prefers-reduced-motion` y anillos de foco accesibles.

## Autor

Gonzalo — Proyecto Final de Grado Superior DAW