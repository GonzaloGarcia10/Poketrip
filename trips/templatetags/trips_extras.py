from django import template
from django.templatetags.static import static

from trips.covers import cover_for

register = template.Library()


@register.simple_tag
def trip_cover(trip):
    """URL estática de la portada ilustrada del viaje."""
    return static(cover_for(trip))