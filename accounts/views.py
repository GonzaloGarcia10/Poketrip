from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from .forms import RegisterForm, ProfileForm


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
