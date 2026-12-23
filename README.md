# PokeTrip

PokeTrip es una aplicación web de planificación de viajes desarrollada con Django como proyecto final de DAW. La aplicación permite centralizar en un solo sitio la información principal de cada viaje: destino, fechas, itinerario, gastos, documentos, reservas y miembros invitados.
## Objetivo del proyecto
## Dependencias principales y para qué sirven

Estas son las dependencias directas del proyecto (las que realmente usa PokeTrip):

- `Django`: framework principal del backend y renderizado de plantillas.
- `python-decouple`: carga variables de entorno desde `.env`.
- `dj-database-url`: parsea `DATABASE_URL` para usar SQLite o PostgreSQL según entorno.
- `psycopg2-binary`: driver de PostgreSQL en producción.
- `gunicorn`: servidor WSGI para despliegue.
- `whitenoise`: servicio de archivos estáticos en producción.
- `Pillow`: gestión de imágenes (avatar de perfil).
- `django-anymail`: integración de envío de email con Resend.
- `openai`: cliente para el asistente IA del proyecto.
- `requests`: cliente HTTP para integraciones externas.

Dependencias como `anyio`, `httpx`, `pydantic`, `urllib3`, `sqlparse`, etc., son dependencias internas de las librerías principales y no se usan directamente en el código de negocio.

El objetivo de PokeTrip es ofrecer una herramienta práctica para organizar viajes de forma clara y colaborativa. En lugar de repartir la información entre notas, correos, documentos y capturas, la aplicación reúne todo en una única plataforma accesible desde distintos dispositivos.

## Funcionalidades principales
git clone https://github.com/GonzaloGarcia10/Poketrip.git
cd Poketrip
- Creación y edición de viajes con destino, fechas, presupuesto, moneda y estilo de viaje.
- Generación automática de los días del viaje a partir del rango de fechas.
- Itinerario por días con actividades, transporte, comidas, alojamiento u otros elementos.
- Gestión de gastos por viaje y vista global de control económico.
- Subida y gestión de documentos vinculados a cada viaje.
Copiar variables de entorno de ejemplo:

```bash
cp .env.example .env
```
- Registro de reservas, como vuelos, hoteles o actividades.
- Sistema de invitaciones para compartir viajes con otros usuarios.
- Información del destino obtenida desde APIs públicas.
- Asistente de viaje con IA para sugerencias y apoyo a la planificación.
- `RESEND_API_KEY`
- `DEFAULT_FROM_EMAIL`
- `SITE_DOMAIN`
- `SITE_PROTOCOL`
- Python 3
- Django 4
- Gunicorn como servidor WSGI en producción
- WhiteNoise para servir archivos estáticos en despliegue
- dj-database-url para configurar la base de datos mediante variables de entorno
- python-decouple para gestionar configuración sensible

### Base de datos

- SQLite en desarrollo
RESEND_API_KEY=
DEFAULT_FROM_EMAIL=noreply@tudominio.com
SITE_DOMAIN=localhost:8000
SITE_PROTOCOL=http
- PostgreSQL compatible en producción mediante `DATABASE_URL`

### Frontend

- HTML para las vistas renderizadas por Django
- CSS para el diseño de interfaz y adaptación responsive
- JavaScript para interacciones en cliente y consumo de APIs externas

#### Sistema de diseño «Estudio de viaje cálido»

- **Tipografía**: `Outfit` (titulares) y `Plus Jakarta Sans` (cuerpo), autoalojadas
  en `static/fonts/` con `@font-face` en `static/css/fonts.css` (sin llamadas a
  Google Fonts, compatible con RGPD).
- **Paleta**: neutros cálidos (`#1c1917` tinta, `#f6f4f0` papel), teal de marca
  `#0f766e`/`#115e59` y ámbar `#f5c542` como acentos; tokens CSS en `:root` de
  `static/css/global.css` y `static/css/public.css`.
- **Tarjetas de viaje**: gradaciones tipo cartel de viaje por `nth-child`
  (teal, ámbar, índigo, coral, cielo, verde) con círculo decorativo y elevación
  al pasar el cursor.
- **Micro-interacciones**: sombras suaves, `hover` con elevación, anillo de foco
  accesible (`:focus-visible`), animación de entrada de páginas y soporte de
  `prefers-reduced-motion`.

### Librerías e integraciones adicionales

- Pillow para subida de imágenes, como el avatar de usuario
- OpenAI (o API compatible como qdiv0) para funcionalidades de asistencia y generación de contenido
- Open-Meteo para geolocalización y clima actual
- REST Countries para información del país
- Frankfurter para tipos de cambio de moneda

## Arquitectura general

El proyecto sigue una arquitectura monolítica basada en Django. La aplicación está separada en dos apps principales:

- `accounts`: gestiona autenticación, registro, perfil y recuperación de contraseña.
- `trips`: concentra la lógica de negocio relacionada con los viajes.

La entidad central del sistema es `Trip`, y a partir de ella se relacionan el resto de módulos: días del viaje, itinerario, gastos, reservas, documentos, miembros e interacciones con IA.

## Módulos del proyecto

Notas importantes:

- En local usa `DEBUG=True` para evitar redirecciones HTTPS del bloque de seguridad de producción.
- Si no defines `RESEND_API_KEY`, Django usará backend de consola para emails (útil en desarrollo).
### 1. Gestión de usuarios

Incluye registro, inicio de sesión, cierre de sesión, recuperación de contraseña y edición del perfil. Cada usuario dispone de un perfil extendido con avatar y biografía.

### 2. Gestión de viajes

Cada viaje almacena la información principal de planificación:

- título
- destino
- fecha de inicio y fin
- presupuesto
- moneda
- estilo de viaje

Cuando se crea o edita un viaje, el sistema genera automáticamente sus días para construir el itinerario.

### 3. Itinerario

El itinerario se organiza por días. Cada día puede contener actividades o elementos como transporte, comidas, alojamiento u otras anotaciones relevantes para la planificación.

### 4. Gastos

Los gastos se pueden registrar por categoría y quedan asociados al viaje correspondiente. La aplicación ofrece tanto una vista concreta por viaje como una vista global para revisar todos los gastos del usuario.

### 5. Documentos y reservas

El usuario puede adjuntar documentos relacionados con el viaje, como billetes, justificantes o archivos PDF, y registrar reservas de hotel, vuelo o actividades.

### 6. Colaboración entre usuarios

Los viajes pueden compartirse mediante invitaciones. El propietario genera un enlace asociado a un token, y el usuario invitado puede aceptar la invitación y formar parte del viaje.

### 7. Integración de APIs externas

La aplicación enriquece la pantalla de detalle del viaje con información obtenida en tiempo real desde servicios externos:

- Open-Meteo: geocodificación del destino y clima actual.
- REST Countries: capital, idiomas, moneda, bandera, región y población.
- Frankfurter: conversión de moneda a partir de la divisa del viaje.

### 8. Asistente con IA

PokeTrip incorpora un asistente de IA que responde preguntas sobre viajes y, desde el chat general, puede **proponer acciones que la web ejecuta con un clic del usuario**: crear un viaje (`create_trip`), añadir actividades al itinerario (`add_items`), añadir **gastos** (`add_expenses`), **reservas** (`add_reservations`) y **documentos** (`add_documents`, creados sin archivo como pendientes de subir). El modelo nunca escribe datos por su cuenta: siempre termina su respuesta con un bloque JSON que la web convierte en una tarjeta con botón de confirmación.

El proveedor se configura por variables de entorno: `QDIV0_API_KEY` (obligatoria), `QDIV0_API_BASE` (endpoint opcional; si se omite se usa la API oficial de OpenAI — p. ej. `https://api.qdiv0.com/v1` para qdiv0) y `QDIV0_MODEL` (identificador del modelo; por defecto `gpt-4o-mini`). Los antiguos nombres `OPENAI_*` siguen aceptándose como respaldo.

El chat responde **en streaming (SSE)**: el texto aparece en la web mientras se genera. Para modelos "reasoning" como los Qwen de qdiv0, `QDIV0_REASONING_EFFORT=low` (valor por defecto) acorta el tiempo de respuesta; solo se envía cuando hay `QDIV0_API_BASE` configurado.

## Requisitos mínimos

- Python 3.11 recomendado
- Entorno virtual de Python
- Dependencias del archivo `requirements.txt`

## Instalación en local

```bash
git clone https://github.com/tu-usuario/poketrip.git
cd poketrip
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Variables de entorno

El proyecto utiliza variables de entorno para separar la configuración del código. Las principales son:

- `SECRET_KEY`
- `DEBUG`
- `ALLOWED_HOSTS`
- `CSRF_TRUSTED_ORIGINS`
- `DATABASE_URL`
- `QDIV0_API_KEY` (y opcionalmente `QDIV0_API_BASE` / `QDIV0_MODEL` para usar
  una API compatible con OpenAI en vez de la oficial; los nombres antiguos
  `OPENAI_*` siguen aceptándose como respaldo)

Ejemplo orientativo:

```env
SECRET_KEY=tu_clave_secreta
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
CSRF_TRUSTED_ORIGINS=
DATABASE_URL=sqlite:///db.sqlite3
QDIV0_API_KEY=
QDIV0_API_BASE=
QDIV0_MODEL=
```

## Ejecución del proyecto

Aplicar migraciones:

```bash
python manage.py migrate
```

Crear un superusuario:

```bash
python manage.py createsuperuser
```

Iniciar en desarrollo:

```bash
python manage.py runserver
```

La aplicación estará disponible en:

```text
http://127.0.0.1:8000/
```

## Ejecución con Docker Compose

El proyecto también puede levantarse mediante Docker Compose usando el archivo `.env` del proyecto.

Iniciar el entorno local:

```bash
docker compose up --build
```

O en segundo plano:

```bash
docker compose up -d --build
```

Con este arranque se levanta por defecto el servicio `web`, que ejecuta Django con Gunicorn y publica la aplicación en el puerto `8000`.

La aplicación estará disponible en:

```text
http://127.0.0.1:8000/
```

Si se quiere levantar también Nginx como proxy inverso para un escenario más cercano a producción, puede usarse el perfil `production`:

```bash
docker compose --profile production up --build
```

En ese caso, además del archivo `.env`, deben existir los certificados y rutas configuradas para HTTPS en `nginx.conf`.

## Despliegue

El proyecto está preparado para ejecutarse en producción con Gunicorn como servidor de aplicación. Los archivos estáticos se sirven mediante WhiteNoise y también existe configuración adicional para contenedores Docker.

Archivos relevantes del despliegue:

- `Procfile`: arranque del proyecto en producción (gunicorn).
- `Dockerfile`: imagen de la aplicación.
- `docker-compose.yml`: orquestación de servicios.
- `nginx.conf`: configuración de proxy inverso cuando se usa Nginx en contenedores.

> **Nota:** la app completa necesita un host que ejecute Python/Django (por
> ejemplo Render, Fly.io o un servidor propio). GitHub Pages solo sirve la parte
> pública estática. En producción, el proyecto debe desplegarse detrás de un
> proxy que envíe `X-Forwarded-Proto: https` (el proyecto ya lo confía mediante
> `SECURE_PROXY_SSL_HEADER`); si no, con `SECURE_SSL_REDIRECT=True` aparecen
> bucles 301 → HTTPS → 301.

## Publicación en GitHub Pages

La versión pública del sitio (página de inicio y política de cookies) está publicada en GitHub Pages:

<https://GonzaloGarcia10.github.io/Poketrip/>

GitHub Pages solo sirve archivos estáticos, por lo que esta versión no incluye el
backend Django (login, viajes, gastos ni IA); los botones de "Iniciar sesión" y
"Crear cuenta" apuntan al repositorio.

El sitio estático se genera desde las plantillas reales del proyecto, así no se
desincroniza de la app:

```bash
python scripts/build_gh_pages.py
```

El resultado se crea en `dist/`. Para actualizar la web:

```bash
# Genera el sitio estático (crea dist/)
python scripts/build_gh_pages.py

# Copia el contenido a la rama gh-pages y lo publica
git worktree add --detach /tmp/poketrip-pages gh-pages
rsync -a --delete dist/ /tmp/poketrip-pages/
git -C /tmp/poketrip-pages add -A
git -C /tmp/poketrip-pages commit -m "Actualizar sitio estático de GitHub Pages"
git -C /tmp/poketrip-pages push
git worktree remove /tmp/poketrip-pages
```

El sitio se refresca en unos minutos en la misma URL.

Configuración única ya aplicada: GitHub → Settings → Pages → Source:
*Deploy from a branch* → rama `gh-pages` / carpeta `(root)`.

> **Importante:** GitHub Pages distingue mayúsculas y minúsculas en el
> subdominio. La URL correcta es <https://GonzaloGarcia10.github.io/Poketrip/>
> (con `GonzaloGarcia10` en CamelCase); la versión todo en minúsculas devuelve
> 404.

### App completa (backend) en Railway

La versión de GitHub Pages es solo la parte pública. Para tener la aplicación
funcionando al completo (registro, login, viajes, gastos, IA…) hay que desplegar
el backend Django en Railway:

```bash
railway login               # autentica en el navegador
sh scripts/deploy_railway.sh
```

El script crea el proyecto, añade PostgreSQL, configura las variables de
entorno desde `.env` y despliega. Requiere un plan de Railway activo.

Variables relevantes en producción:

- `DEBUG=False`
- `ALLOWED_HOSTS=poketrip-production.up.railway.app,healthcheck.railway.app,.railway.app`
- `SITE_DOMAIN=poketrip-production.up.railway.app` y `SITE_PROTOCOL=https`
- `DATABASE_URL` (PostgreSQL gestionado del proyecto)
- `SECRET_KEY`, `QDIV0_API_KEY`, `RESEND_API_KEY`, `DEFAULT_FROM_EMAIL`
- `SECURE_SSL_REDIRECT=false`

> **Healthcheck:** Railway comprueba `GET /accounts/login/` esperando un `2xx`
> y envía la petición con `Host: healthcheck.railway.app`. Por eso ese host debe
> estar en `ALLOWED_HOSTS` y `SECURE_SSL_REDIRECT` debe ir en `false`: con
> `True` toda petición HTTP responde `301` y el healthcheck nunca pasa (el
> despliegue se marca como fallido). El tráfico real llega siempre por HTTPS
> desde el proxy de Railway, que envía `X-Forwarded-Proto: https`, así que la
> app no pierde cifrado por esto.
>
> **Email:** Resend solo envía desde dominios verificados en su cuenta. Si el
> dominio de `DEFAULT_FROM_EMAIL` no está verificado, los emails (p. ej. el de
> recuperación de contraseña) no se enviarán hasta configurarlo.

## Tests

La suite de tests vive en `tests/` y está organizada por tipo de test:

| Directorio | Tipo | Qué cubre |
|---|---|---|
| `tests/unit/` | 1. Unitarios / de API | Modelos, formularios y endpoints JSON |
| `tests/integration/` | 2. De integración | Autenticación y flujo de viaje contra la BD |
| `tests/components/` | 3. De componente (UI) | Renderizado de plantillas y estructura HTML |
| `tests/functional/` | 4. Funcionales / E2E | Recorridos completos de usuario (registro → viaje → invitación) |
| `tests/nonfunctional/` | 5. No funcionales | Recuento de consultas (N+1) y ráfagas de peticiones |

Además, `trips/tests.py` contiene tests específicos de gastos y fechas.

Destacados de la suite:
- `tests/unit/test_ia_chat_protocol.py`: protocolo SSE de los chats IA con un
  cliente simulado (crear viaje, añadir al itinerario, gastos, reservas y
  documentos, y la regresión del "chunk único" que perdía el bloque JSON).
  Nunca llama a la API.
- `tests/integration/test_google_auth.py`: guard de Google OAuth sin
  credenciales (nunca 500), redirección a Google con credenciales, visibilidad
  del botón, prioridad de las credenciales de entorno sobre la BD y
  vinculación de la cuenta Google con un usuario PokeTrip existente por email
  (registro automático + aviso si el email es nuevo).

Ejecutar toda la suite:

```bash
python manage.py test
```

O por tipo: `python manage.py test tests.unit`, `tests.integration`, etc.

Los tests nunca envían correos reales, nunca llaman a OpenAI ni usan
credenciales reales de Google (se fuerzan a vacías/simuladas en
`tests/base.py`, aunque estén definidas en el entorno o el `.env`).

### Gate antes de subir: pre-push hook + CI

Para que nada roto entre al repo hay dos capas:

1. **Hook `pre-push` (local, antes del push)**: la suite corre antes de
   subir; si falla, el push se bloquea. Una vez por clon se activa:

   ```bash
   git config core.hooksPath .githooks
   ```

   Bypass de emergencia (cambios solo de docs, por ejemplo):
   `SKIP_TESTS=1 git push`.
2. **GitHub Action `.github/workflows/tests.yml`**: corre la suite en cada
   push a `main` y en cada pull request (Python 3.11, `pip install -r
   requirements.txt`, `python manage.py test`). Sirve de red de seguridad y
   deja el estado visible en GitHub.

### Smoke test de producción

`scripts/smoke_production.py` replica las verificaciones que se hacen tras
cada despliegue (solo biblioteca estándar):

```bash
# Comprobaciones públicas (home, robots/sitemap, guard de Google)
python scripts/smoke_production.py https://poketrip.es

# Con pruebas autenticadas (login, latencia del chat IA y crear viaje desde el chat)
python scripts/smoke_production.py https://poketrip.es --user demo_poketrip --password 'TU_PASSWORD'
```

Devuelve código de salida 0 si todo pasa y 1 si algún check falla.

### Test de estrés (no funcional)

`scripts/load_test.py` envía peticiones concurrentes a un servidor en marcha
y reporta req/s, latencias p50/p95/p99 y tasa de errores. Solo usa la
biblioteca estándar:

```bash
# contra el servidor local
python manage.py runserver
python scripts/load_test.py --url http://127.0.0.1:8000 --users 10 --duration 30

# contra producción (con carga conservada)
python scripts/load_test.py --url https://poketrip-production.up.railway.app \
    --users 5 --duration 20 --path /accounts/login/
```

## Estructura del proyecto

```text
poketrip/          Configuración principal del proyecto Django
accounts/          Autenticación, registro y perfil de usuario
trips/             Viajes, itinerario, gastos, reservas, documentos e IA
templates/         Plantillas HTML compartidas
static/            Archivos estáticos globales
media/             Archivos subidos por los usuarios
```

## Documentación funcional resumida

El flujo habitual de uso de la aplicación es el siguiente:

1. El usuario crea una cuenta o inicia sesión.
2. Accede al dashboard con un resumen de sus viajes.
3. Crea un viaje indicando destino, fechas y datos generales.
4. El sistema genera automáticamente los días del viaje.
5. El usuario completa el itinerario, añade gastos, documentos y reservas.
6. Si lo desea, invita a otros usuarios a colaborar.
7. La aplicación muestra información del destino en tiempo real y ofrece ayuda mediante IA.

## Autor

Gonzalo  
Proyecto Final de Grado Superior DAW

