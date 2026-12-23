"""Correo de bienvenida de PokeTrip.

Plantilla HTML + alternativa de texto plano, compartida por el registro
normal (email/contraseña) y el registro con Google. El envío nunca lanza:
si el proveedor de correo falla, el registro ya está completado y no debe
rotar por un email.
"""
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string


def send_welcome_email(user, via_google=False):
    """Envía el correo de bienvenida transaccional al usuario recién creado."""
    context = {
        'username': user.username,
        'domain': settings.SITE_DOMAIN,
        'protocol': settings.SITE_PROTOCOL,
        'url': f'{settings.SITE_PROTOCOL}://{settings.SITE_DOMAIN}',
        'via_google': via_google,
    }
    try:
        text_body = render_to_string('accounts/emails/welcome.txt', context)
        html_body = render_to_string('accounts/emails/welcome.html', context)
        message = EmailMultiAlternatives(
            subject=f'Tu cuenta en PokeTrip está lista, {user.username}',
            body=text_body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[user.email],
        )
        message.attach_alternative(html_body, 'text/html')
        message.send(fail_silently=True)
    except Exception:
        pass