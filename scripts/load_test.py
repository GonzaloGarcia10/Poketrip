#!/usr/bin/env python3
"""Test de estrés de PokeTrip (test no funcional #5).

Envía peticiones HTTP concurrentes contra un servidor en marcha (local o
desplegado) y reporta throughput, latencias (p50/p95/p99) y tasa de errores.

Uso:
    python scripts/load_test.py --url http://127.0.0.1:8000 --users 10 --duration 30
    python scripts/load_test.py --url https://poketrip-production.up.railway.app \
        --users 5 --duration 20 --path /accounts/login/

Solo usa la biblioteca estándar: no requiere dependencias extra.
"""
import argparse
import concurrent.futures
import statistics
import sys
import time
import urllib.error
import urllib.request


def fetch(url):
    """Hace un GET y devuelve (latencia_segundos, ok, detalle)."""
    started = time.perf_counter()
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'poketrip-load-test'})
        with urllib.request.urlopen(req, timeout=15) as resp:
            resp.read()
            latency = time.perf_counter() - started
            ok = 200 <= resp.status < 400
            return latency, ok, str(resp.status)
    except urllib.error.HTTPError as exc:
        latency = time.perf_counter() - started
        return latency, False, f'HTTP {exc.code}'
    except Exception as exc:  # noqa: BLE001 — todo error cuenta como fallo
        latency = time.perf_counter() - started
        return latency, False, exc.__class__.__name__


def percentile(values, pct):
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, int(round(pct / 100 * (len(ordered) - 1)))))
    return ordered[index]


def worker(url, stop_at, results):
    while time.perf_counter() < stop_at:
        results.append(fetch(url))


def main():
    parser = argparse.ArgumentParser(description='Test de estrés de PokeTrip')
    parser.add_argument('--url', default='http://127.0.0.1:8000',
                        help='URL base del servidor (p. ej. https://poketrip-production.up.railway.app)')
    parser.add_argument('--path', default='/', help='Ruta a martillear (por defecto /)')
    parser.add_argument('--users', type=int, default=10, help='Usuarios simulados (hilos)')
    parser.add_argument('--duration', type=int, default=30, help='Segundos de prueba')
    args = parser.parse_args()

    base = args.url.rstrip('/')
    target = base + args.path
    print(f'Estrés contra {target} — {args.users} usuarios, {args.duration}s')

    results = []
    stop_at = time.perf_counter() + args.duration
    started = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.users) as pool:
        futures = [pool.submit(worker, target, stop_at, results)
                   for _ in range(args.users)]
        for future in concurrent.futures.as_completed(futures):
            future.result()
    elapsed = time.perf_counter() - started

    latencies = [r[0] for r in results if r[1]]
    errors = [r for r in results if not r[1]]
    total = len(results)

    print()
    print('─'*46)
    print(f'  Peticiones totales   : {total}')
    print(f'  Throughput           : {total / elapsed:.1f} req/s')
    print(f'  Errores              : {len(errors)} ({(len(errors) / total * 100) if total else 0:.1f}%)')
    if latencies:
        print(f'  Latencia media       : {statistics.mean(latencies) * 1000:.0f} ms')
        print(f'  p50 / p95 / p99      : '
              f'{percentile(latencies, 50) * 1000:.0f} / '
              f'{percentile(latencies, 95) * 1000:.0f} / '
              f'{percentile(latencies, 99) * 1000:.0f} ms')
    if errors:
        sample = {}
        for _, _, detail in errors:
            sample[detail] = sample.get(detail, 0) + 1
        print(f'  Muestra de errores   : {list(sample.items())[:5]}')
    print('─'*46)

    error_rate = (len(errors) / total) if total else 1
    sys.exit(1 if error_rate > 0.05 else 0)


if __name__ == '__main__':
    main()