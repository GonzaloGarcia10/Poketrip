from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from .forms import RegisterForm, ProfileForm

import time as _time

_GOOGLE_OK_CACHE = {'value': None, 'ts': 0}


def google_oauth_enabled():
    """True si el login con Google está configurado.

    Se considers configurado si hay credenciales por variables de entorno
    (SOCIALACCOUNT_PROVIDERS['google']['APP']) o una SocialApp de Google en
    la base de datos con client_id y secret. El resultado se cachea 60 s
    para no consultar la BD en cada petición.
    """
    now = _time.time()
    if _GOOGLE_OK_CACHE['value'] is not None and now - _GOOGLE_OK_CACHE['ts'] < 60:
        return _GOOGLE_OK_CACHE['value']
    app = (getattr(settings, 'SOCIALACCOUNT_PROVIDERS', {}).get('google', {}) or {}).get('APP') or {}
    enabled = bool(app.get('client_id') and app.get('secret'))
    if not enabled:
        try:
            from allauth.socialaccount.models import SocialApp
            enabled = any(sa.client_id and sa.secret
                          for sa in SocialApp.objects.filter(provider='google'))
        except Exception:
            enabled = False
    _GOOGLE_OK_CACHE.update(value=enabled, ts=now)
    return enabled


def google_login_guard(request):
    """Arranca el OAuth de Google sin reventar si falta configuración.

    Si no hay credenciales, redirige al login con un aviso en vez de devolver
    un error 500 (el proveedor de allauth lanza una excepción al no encontrar
    la SocialApp/credenciales).
    """
    if not google_oauth_enabled():
        messages.info(
            request,
            'El inicio de sesión con Google aún no está disponible. '
            'Usa tu email y contraseña, o regístrate.',
        )
        return redirect('login')
    # allauth >= 62: la vista de inicio OAuth2 se construye con adapter_view
    from allauth.socialaccount.providers.google.views import GoogleOAuth2Adapter
    from allauth.socialaccount.providers.oauth2.views import OAuth2LoginView
    return OAuth2LoginView.adapter_view(GoogleOAuth2Adapter)(request)


def _accept_pending_invites(user):
    from trips.models import TripMembership
    pending = TripMembership.objects.filter(invited_email=user.email, status='pending')
    for membership in pending:
        membership.user = user
        membership.status = 'accepted'
        membership.save()


def _send_welcome_email(email, username, template):
    domain = settings.SITE_DOMAIN
    protocol = settings.SITE_PROTOCOL
    body = render_to_string(template, {
        'username': username,
        'domain': domain,
        'protocol': protocol,
    })
    send_mail(
        subject='Bienvenido a PokeTrip 🌍',
        message=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
        fail_silently=True,
    )


def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    next_url = request.GET.get('next') or request.POST.get('next', '')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            _send_welcome_email(user.email, user.username, 'accounts/welcome_email.txt')
            _accept_pending_invites(user)
            messages.success(request, f'Bienvenido, {user.username}!')
            return redirect(next_url or 'dashboard')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form, 'next': next_url})


@login_required
def profile(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=request.user.profile)
        if form.is_valid():
            # Guardar campos del modelo User
            user = request.user
            user.username = form.cleaned_data['username']
            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']
            user.email = form.cleaned_data['email']
            user.save()
            # Eliminar avatar si se marcó
            profile = form.save(commit=False)
            if form.cleaned_data.get('remove_avatar'):
                if profile.avatar:
                    profile.avatar.delete(save=False)
                    profile.avatar = None
            profile.save()
            messages.success(request, 'Perfil actualizado correctamente.')
            return redirect('profile')
    else:
        form = ProfileForm(instance=request.user.profile)
    return render(request, 'accounts/profile.html', {'form': form})
