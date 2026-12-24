"""Clase base común para los tests de PokeTrip."""
from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase, override_settings


@override_settings(
    # Nunca enviar correos reales durante los tests.
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    # Nunca llamar a la IA (qdiv0/OpenAI) durante los tests.
    QDIV0_API_KEY='',
    OPENAI_API_KEY='',
    # Nunca llamar a Foursquare (reseñas de comida) durante los tests.
    FSQ_API_KEY='',
    # Nunca llamar a Nominatim (geocodificación del mapa) durante los tests.
    NOMINATIM_ENABLED=False,
    # En CI (DEBUG=False) el site fuerza redirección SSL y todos los tests
    # HTTP recibirían 301; los tests hablan por http y nunca deben redirigir.
    SECURE_SSL_REDIRECT=False,
    # Los tests nunca usan la caché de páginas públicas: cada caso parte
    # en frío para no arrastrar HTML de otro test.
    CACHE_PUBLIC_PAGES=False,
    # Nunca usar credenciales reales de Google OAuth (aunque estén en el
    # entorno/.env): los tests de Google Auth las simulan con override.
    SOCIALACCOUNT_PROVIDERS={'google': {'SCOPE': ['profile', 'email']}},
)
class PoketripTestCase(TestCase):
    """TestCase con utilidades y sin efectos externos (email, OpenAI)."""

    PASSWORD = 'TestPass2026!x'

    def setUp(self):
        # La caché LocMem vive fuera de la transacción de cada test: se
        # limpia en setUp para que ningún HTML cacheado sobreviva entre
        # casos aunque algún test active la caché con override_settings.
        from django.core.cache import cache
        cache.clear()
        super().setUp()

    def make_user(self, username, email=None, password=None):
        email = email or f'{username}@example.com'
        return User.objects.create_user(
            username=username, email=email, password=password or self.PASSWORD
        )

    def make_trip(self, owner, title='Viaje de prueba', destination='Lisboa',
                  start=date(2026, 5, 10), end=date(2026, 5, 14), **kwargs):
        from trips.models import Trip
        kwargs.setdefault('budget', Decimal('500.00'))
        kwargs.setdefault('currency', 'EUR')
        return Trip.objects.create(
            owner=owner, title=title, destination=destination,
            start_date=start, end_date=end, **kwargs
        )