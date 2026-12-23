#!/bin/sh
# Despliegue de PokeTrip (Django) en Railway.
#
# Uso:
#   1) railway login          # se abre el navegador; autentica con tu cuenta
#   2) sh scripts/deploy_railway.sh
#
# El script crea/enlaza el proyecto, añade PostgreSQL, configura las variables
# de entorno desde .env y despliega. Es idempotente: si el proyecto ya existe,
# lo reutiliza.
set -eu

APP_NAME="${APP_NAME:-poketrip}"
ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

if ! railway whoami >/dev/null 2>&1; then
  echo "No estás autenticado en Railway. Ejecuta primero:  railway login"
  exit 1
fi

if [ ! -f .env ]; then
  echo "Falta el archivo .env con las claves del proyecto."
  exit 1
fi

# 1. Proyecto: usar el existente o crear uno nuevo.
if railway status >/dev/null 2>&1; then
  echo "Ya hay un proyecto enlazado, reutilizándolo."
else
  echo "Creando proyecto Railway '$APP_NAME'…"
  railway init --name "$APP_NAME" >/dev/null
fi

# 2. PostgreSQL gestionado (no duplica si ya existe).
if ! railway variables --service Postgres >/dev/null 2>&1; then
  echo "Añadiendo PostgreSQL…"
  railway add --database postgres >/dev/null
fi

# 3. Variables de entorno del proyecto.
echo "Configurando variables de entorno…"
railway variables --set "SECRET_KEY=$(grep -E '^SECRET_KEY=' .env | cut -d= -f2-)" >/dev/null
railway variables --set "DEBUG=False" >/dev/null
railway variables --set "SITE_PROTOCOL=https" >/dev/null
railway variables --set "ALLOWED_HOSTS=.up.railway.app,healthcheck.railway.app" >/dev/null
# El healthcheck HTTP de Railway exige un 2xx y llega por HTTP interno: con
# SECURE_SSL_REDIRECT=True toda respuesta sería un 301 y el healthcheck fallaría.
railway variables --set "SECURE_SSL_REDIRECT=false" >/dev/null

for key in OPENAI_API_KEY RESEND_API_KEY DEFAULT_FROM_EMAIL; do
  value="$(grep -E "^${key}=" .env | cut -d= -f2- || true)"
  [ -n "$value" ] && railway variables --set "${key}=${value}" >/dev/null
done

# 4. Desplegar.
echo "Lanzando despliegue…"
railway up --detach

# 5. Dominio público.
if ! railway domain >/dev/null 2>&1; then
  echo "Generando dominio público…"
  railway domain --generate >/dev/null
fi

echo ""
echo "Despliegue lanzado. URL pública:"
railway domain
echo ""
echo "Tras el arranque, añade el host real a ALLOWED_HOSTS y SITE_DOMAIN, p. ej.:"
echo "  railway variables --set ALLOWED_HOSTS=<tu-dominio>.up.railway.app"
echo "  railway variables --set SITE_DOMAIN=<tu-dominio>.up.railway.app"
