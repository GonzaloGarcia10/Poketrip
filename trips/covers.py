"""Portadas ilustradas por destino (SVG auto-alojados, paleta del sitio).

El mapping es por palabra clave sobre título+destinado en minúsculas. Si no
hay coincidencia se usa la portada genérica: toda tarjeta de viaje tiene
siempre una imagen coherente, sin huecos visuales.
"""

COVERS = (
    ('tokio', 'img/covers/tokio.svg'),
    ('japón', 'img/covers/tokio.svg'),
    ('lisboa', 'img/covers/lisboa.svg'),
    ('berlín', 'img/covers/berlin.svg'),
    ('berlin', 'img/covers/berlin.svg'),
    ('escocia', 'img/covers/escocia.svg'),
    ('edimburgo', 'img/covers/escocia.svg'),
    ('alpes', 'img/covers/alpes.svg'),
    ('ginebra', 'img/covers/alpes.svg'),
    ('suiza', 'img/covers/alpes.svg'),
    ('malasia', 'img/covers/tailandia.svg'),
    ('tailandia', 'img/covers/tailandia.svg'),
    ('bangkok', 'img/covers/tailandia.svg'),
)

FALLBACK = 'img/covers/fallback.svg'


def cover_for(trip):
    """Ruta estática de la portada para un viaje (nunca vacía)."""
    text = f'{trip.title} {trip.destination}'.lower()
    for key, path in COVERS:
        if key in text:
            return path
    return FALLBACK