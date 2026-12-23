from django.http import HttpResponse
from django.shortcuts import redirect, render


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'public/home.html')


def google_site_verification_file(request, filename):
    """Sirve los ficheros de verificación de Google Search Console.

    Google emite ficheros tipo ``google<TOKEN>.html`` cuyo contenido debe
    ser ``google-site-verification: <nombre-del-fichero>``. En Railway no
    se pueden subir ficheros sueltos al servidor, así que se generan aquí.
    """
    return HttpResponse(f'google-site-verification: google{filename}',
                        content_type='text/html')