import uuid
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings


class SocialAccountAdapter(DefaultSocialAccountAdapter):

    def get_app(self, request, provider, client_id=None):
        """Si hay credenciales del proveedor vía settings (variables de
        entorno), se usan y se ignoran las SocialApp de la base de datos.
        Sin esto, allauth encontraría "dos apps" (settings + BD) y lanzaría
        MultipleObjectsReturned al iniciar el flujo OAuth.
        """
        pcfg = (getattr(settings, 'SOCIALACCOUNT_PROVIDERS', {}) or {}).get(provider) or {}
        app_cfg = pcfg.get('APP') or {}
        if app_cfg.get('client_id') and app_cfg.get('secret'):
            from allauth.socialaccount.models import SocialApp
            app = SocialApp(provider=provider)
            app.client_id = app_cfg['client_id']
            app.secret = app_cfg['secret']
            return app
        return super().get_app(request, provider, client_id=client_id)

    def is_auto_signup_allowed(self, request, sociallogin):
        return True

    def populate_user(self, request, sociallogin, data):
        user = super().populate_user(request, sociallogin, data)
        if not user.username:
            email = data.get('email', '')
            base = email.split('@')[0] if email else 'user'
            user.username = f"{base}_{uuid.uuid4().hex[:6]}"
        return user

    def save_user(self, request, sociallogin, form=None):
        is_new = not sociallogin.is_existing
        user = super().save_user(request, sociallogin, form)
        if is_new and sociallogin.account.provider == 'google' and user.email:
            _accept_pending_invites(user)
            try:
                body = render_to_string('accounts/welcome_google_email.txt', {
                    'domain': settings.SITE_DOMAIN,
                    'protocol': settings.SITE_PROTOCOL,
                })
                send_mail(
                    subject='Ya formas parte de PokeTrip 🌍',
                    message=body,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    fail_silently=True,
                )
            except Exception:
                pass
        return user

    def pre_social_login(self, request, sociallogin):
        if sociallogin.is_existing:
            _accept_pending_invites(sociallogin.user)


def _accept_pending_invites(user):
    from trips.models import TripMembership
    pending = TripMembership.objects.filter(invited_email=user.email, status='pending')
    for membership in pending:
        membership.user = user
        membership.status = 'accepted'
        membership.save()
