from django.urls import path
from django.contrib.auth import views as auth_views
from django.conf import settings
from . import views
from .forms import CustomPasswordResetForm

urlpatterns = [
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', views.register, name='register'),
    # Guard del login con Google: debe declararse ANTES del include de
    # allauth.urls (ver poketrip/urls.py) para evitar el 500 cuando no
    # hay credenciales configuradas.
    path('google/login/', views.google_login_guard, name='google_login_guard'),
    path('profile/', views.profile, name='profile'),
    # Password reset
    path('password-reset/',
        auth_views.PasswordResetView.as_view(
            template_name='accounts/password_reset.html',
            email_template_name='accounts/password_reset_email.txt',
            subject_template_name='accounts/password_reset_subject.txt',
            form_class=CustomPasswordResetForm,
            extra_email_context={
                'domain': settings.SITE_DOMAIN,
                'protocol': settings.SITE_PROTOCOL,
            },
            success_url='/accounts/password-reset/done/',
        ),
        name='password_reset'),
    path('password-reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='accounts/password_reset_done.html',
        ),
        name='password_reset_done'),
    path('password-reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='accounts/password_reset_confirm.html',
            success_url='/accounts/password-reset/complete/',
        ),
        name='password_reset_confirm'),
    path('password-reset/complete/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='accounts/password_reset_complete.html',
        ),
        name='password_reset_complete'),
]
