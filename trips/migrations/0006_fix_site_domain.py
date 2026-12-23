# Corrige el dominio del Site de producción (id=2).
#
# La migración 0005 dejaba "poketrip.es" fijado, pero ese dominio ya no es del
# proyecto. Este ajuste lee SITE_DOMAIN de las variables de entorno (en Railway
# es el dominio .up.railway.app del servicio) y actualiza el Site para que
# allauth construya bien las URLs (p. ej. el callback de Google OAuth).
import os

from django.db import migrations


def fix_site_domain(apps, schema_editor):
    Site = apps.get_model('sites', 'Site')
    domain = os.environ.get('SITE_DOMAIN', '').strip()
    if domain:
        Site.objects.filter(id=2).update(domain=domain, name='PokeTrip')


def noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('trips', '0005_setup_sites'),
        ('sites', '0002_alter_domain_unique'),
    ]

    operations = [
        migrations.RunPython(fix_site_domain, noop),
    ]