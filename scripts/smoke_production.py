#!/usr/bin/env python3
"""Smoke test de producción de PokeTrip.

Replica las verificaciones manuales que se hacen tras cada despliegue:

  COMPROBACIONES PÚBLICAS (siempre):
    1. Home, login y registro responden 200.
    2. robots.txt y sitemap.xml responden 200 y citan el dominio.
    3. /accounts/google/login/ redirige a Google (credenciales configuradas)
       o al login con aviso (sin configurar) — nunca un 500.

  COMPROBACIONES AUTENTICADAS (con --user/--password o SMOKE_USER/SMOKE_PASS):
    4. Login con usuario/contraseña y acceso al Dashboard.
    5. Chat IA general: mide latencia del primer token y respuesta completa.
    6. El chat propone crear un viaje (bloque create_trip) y el endpoint
       /trips/api/ia/create-trip/ lo crea de verdad.

Uso:
    python scripts/smoke_production.py
    python scripts/smoke_production.py https://poketrip.es \
        --user demo_poketrip --password 'TuPass'

Sin credenciales solo se ejecutan las comprobaciones públicas (1-3).
Solo usa la biblioteca estándar.
"""
import argparse
import http.cookiejar
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

# Cloudflare rechaza user-agents de scripts: hacemos parecer un navegador.
UA = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/126 Safari/537.36')

RESULTADOS = []


def check(nombre, ok, detalle=''):
    RESULTADOS.append((nombre, ok))
    print(('PASS  ' if ok else 'FAIL  ') + nombre + ((' — ' + detalle) if detalle else ''))


class SinRedirecciones(urllib.request.HTTPRedirectHandler):
    """Devuelve la respuesta 3xx tal cual (con su Location) en vez de seguirla."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def construir_opener(seguir=True):
    jar = http.cookiejar.CookieJar()
    handlers = [urllib.request.HTTPCookieProcessor(jar)]
    if not seguir:
        handlers.append(SinRedirecciones())
    opener = urllib.request.build_opener(*handlers)
    opener.addheaders = [('User-Agent', UA)]
    return opener, jar


def csrf_de_cookie(jar, nombre='csrftoken'):
    for c in jar:
        if c.name == nombre:
            return c.value
    return ''


def comprobar_publicas(base, opener):
    # 1. Páginas principales
    for ruta, nombre in [('/', 'Home'), ('/accounts/login/', 'Login'),
                         ('/accounts/register/', 'Registro')]:
        try:
            with opener.open(base + ruta, timeout=30) as r:
                check(f'{nombre} responde 200', r.status == 200, f'HTTP {r.status}')
        except urllib.error.HTTPError as e:
            check(f'{nombre} responde 200', False, f'HTTP {e.code}')

    # 2. robots.txt y sitemap.xml citan el dominio
    for ruta in ['/robots.txt', '/sitemap.xml']:
        try:
            with opener.open(base + ruta, timeout=30) as r:
                cuerpo = r.read().decode('utf-8', 'replace')
            dominio = urllib.parse.urlparse(base).netloc
            check(f'{ruta} responde 200 y cita {dominio}',
                  dominio in cuerpo, f'{len(cuerpo)} chars')
        except urllib.error.HTTPError as e:
            check(f'{ruta} responde 200', False, f'HTTP {e.code}')

    # 3. Guard de Google: o a Google (configurado) o al login (aviso), nunca 500
    opener_nr, _ = construir_opener(seguir=False)
    try:
        with opener_nr.open(base + '/accounts/google/login/', timeout=30) as r:
            check('google/login no da 500', False, f'HTTP {r.status} sin redirect')
    except urllib.error.HTTPError as e:
        if e.code in (301, 302, 303, 307, 308):
            destino = e.headers.get('Location', '')
            if destino.startswith('https://accounts.google.com/'):
                check('google/login → Google (credenciales OK)', True, destino[:90])
            elif '/accounts/login/' in destino:
                check('google/login → login con aviso (sin credenciales)', True, destino)
            else:
                check('google/login redirige a un destino conocido', False, destino[:90])
        else:
            check('google/login no da 500', False, f'HTTP {e.code}')
    except Exception as e:
        check('google/login accesible', False, str(e)[:90])


def comprobar_chat_ia(base, opener, jar, usuario, password):
    # 4. Login
    token_login = ''
    with opener.open(base + '/accounts/login/', timeout=30) as r:
        html = r.read().decode('utf-8', 'replace')
    m = re.search(r'name="csrfmiddlewaretoken"\s+value="([^"]+)"', html)
    if m:
        token_login = m.group(1)
    datos = urllib.parse.urlencode({
        'csrfmiddlewaretoken': token_login,
        'username': usuario,
        'password': password,
    }).encode()
    req = urllib.request.Request(base + '/accounts/login/', data=datos, headers={
        'Referer': base + '/accounts/login/'})
    try:
        with opener.open(req, timeout=30) as r:
            final = r.geturl()
        check('Login de usuario demo', '/trips/dashboard/' in final, final[:70])
    except urllib.error.HTTPError as e:
        check('Login de usuario demo', False, f'HTTP {e.code}')
        return

    token = csrf_de_cookie(jar)

    # 5. Chat general: latencia + propuesta de crear viaje
    mensaje = 'Quiero crear un viaje a Madrid en septiembre de 2027, 3 días, estilo city'
    cuerpo = json.dumps({'message': mensaje}).encode()
    req = urllib.request.Request(base + '/trips/api/ia/chat/', data=cuerpo, headers={
        'Content-Type': 'application/json',
        'X-CSRFToken': token,
        'Referer': base + '/trips/dashboard/'})
    t0 = time.perf_counter()
    primero = None
    propuesta = None
    texto = ''
    try:
        with opener.open(req, timeout=90) as r:
            buf = b''
            for raw in r:
                buf += raw
                while b'\n\n' in buf:
                    parte, buf = buf.split(b'\n\n', 1)
                    linea = parte.decode('utf-8', 'replace').strip()
                    if not linea.startswith('data: '):
                        continue
                    if primero is None:
                        primero = time.perf_counter() - t0
                    evt = json.loads(linea[6:])
                    if 'text' in evt:
                        texto += evt['text']
                    if evt.get('done'):
                        propuesta = evt.get('proposal')
    except urllib.error.HTTPError as e:
        check('Chat IA responde', False, f'HTTP {e.code}')
        return
    total = time.perf_counter() - t0
    check('Chat IA: primer token < 5 s', primero is not None and primero < 5,
          f'{primero:.1f} s' if primero else 'sin eventos')
    check('Chat IA: respuesta completa < 20 s', total < 20, f'{total:.1f} s')
    check('El texto visible no contiene JSON crudo',
          '```' not in texto and '{"action"' not in texto)

    # 6. Crear viaje desde la propuesta
    if propuesta and propuesta.get('action') == 'create_trip':
        check('Chat propone create_trip', True,
              json.dumps(propuesta, ensure_ascii=False)[:100])
        req = urllib.request.Request(base + '/trips/api/ia/create-trip/',
                                     data=json.dumps(propuesta).encode(), headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': token,
            'Referer': base + '/trips/dashboard/'})
        try:
            with opener.open(req, timeout=30) as r:
                d = json.load(r)
            check('Endpoint create-trip crea el viaje',
                  bool(d.get('created')) and bool(d.get('trip_url')),
                  d.get('trip_url', str(d)[:80]))
        except urllib.error.HTTPError as e:
            check('Endpoint create-trip crea el viaje', False, f'HTTP {e.code}')
    else:
        check('Chat propone create_trip', False,
              'el modelo no devolvió propuesta (revisar respuesta): ' + texto[:80])


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('base_url', nargs='?',
                        default=os.environ.get('SMOKE_BASE_URL', 'https://poketrip.es'))
    parser.add_argument('--user', default=os.environ.get('SMOKE_USER', ''))
    parser.add_argument('--password', default=os.environ.get('SMOKE_PASS', ''))
    args = parser.parse_args()
    base = args.base_url.rstrip('/')

    print(f'Smoke test de {base}\n' + '─' * 50)
    opener, jar = construir_opener(seguir=True)
    comprobar_publicas(base, opener)
    if args.user and args.password:
        print('─' * 50)
        comprobar_chat_ia(base, opener, jar, args.user, args.password)
    else:
        print('(sin --user/--password: se omiten las pruebas autenticadas)')

    fallos = sum(1 for _, ok in RESULTADOS if not ok)
    print('─' * 50)
    print(f'RESUMEN: {len(RESULTADOS) - fallos}/{len(RESULTADOS)} PASS'
          + (f', {fallos} FAIL' if fallos else ' 🎉'))
    sys.exit(1 if fallos else 0)


if __name__ == '__main__':
    main()