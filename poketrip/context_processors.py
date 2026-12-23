from django.conf import settings


def site(request):
    """Expone a las plantillas la URL del sitio y las integraciones de Google.

    - site_url: URL base construida con SITE_PROTOCOL/SITE_DOMAIN (evita
      hardcodear dominios en las plantillas).
    - google_analytics_id: id de medición GA4 (G-XXXXXXX) si está definido.
    - google_site_verification: código de verificación de Search Console.
    """
    return {
        'site_url': f"{settings.SITE_PROTOCOL}://{settings.SITE_DOMAIN}",
        'google_analytics_id': getattr(settings, 'GOOGLE_ANALYTICS_ID', ''),
        'google_site_verification': getattr(settings, 'GOOGLE_SITE_VERIFICATION', ''),
        'google_oauth_enabled': _google_oauth_enabled(),
    }


def _google_oauth_enabled():
    from accounts.views import google_oauth_enabled
    try:
        return google_oauth_enabled()
    except Exception:
        return False