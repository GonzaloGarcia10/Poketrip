import uuid

from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.template.loader import render_to_string

from allauth.socialaccount.adapter import DefaultSocialAccountAdapter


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
            messages.success(
                request,
                '🎉 ¡Te has registrado en PokeTrip con tu cuenta de Google! '
                'Este es tu dashboard: crea tu primer viaje cuando quieras.',
            )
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
            # Usuario que ya había entrado con Google antes.
            _accept_pending_invites(sociallogin.user)
            return
        # Cuenta de Google nueva cuyo email YA existe en PokeTrip (se
        # registró antes con ese email): vinculamos la cuenta de Google al
        # usuario existente para que conserve todos sus datos. Se hace aquí
        # de forma explícita (y no con el "email authentication" de allauth)
        # porque este borraría la contraseña del usuario al vincular.
        user = _find_user_by_email(sociallogin)
        if user:
            sociallogin.connect(request, user)
            _accept_pending_invites(user)
            messages.success(
                request,
                '🔗 Ya tenías cuenta en PokeTrip con ese email: la hemos '
                'vinculado a tu cuenta de Google. Todos tus viajes y datos '
                'siguen aquí.',
            )


def _find_user_by_email(sociallogin):
    """Busca un usuario de PokeTrip cuyo email coincida con el de la cuenta
    social (el email de Google llega verificado)."""
    from django.contrib.auth import get_user_model
    from allauth.account.models import EmailAddress

    emails = [ea.email.lower() for ea in sociallogin.email_addresses
              if ea.verified and ea.email]
    if not emails and sociallogin.user.email:
        emails.append(sociallogin.user.email.lower())
    for email in emails:
        # 1) EmailAddress verificado.
        ea = (EmailAddress.objects.filter(email__iexact=email, verified=True)
              .select_related('user').first())
        if ea:
            return ea.user
        # 2) Cualquier EmailAddress (registro con verificación 'none').
        ea = EmailAddress.objects.filter(email__iexact=email).select_related('user').first()
        if ea:
            return ea.user
        # 3) Columna email del propio usuario.
        user = get_user_model().objects.filter(email__iexact=email).first()
        if user:
            return user
    return None


def _accept_pending_invites(user):
    from trips.models import TripMembership
    pending = TripMembership.objects.filter(invited_email=user.email, status='pending')
    for membership in pending:
        membership.user = user
        membership.status = 'accepted'
        membership.save()