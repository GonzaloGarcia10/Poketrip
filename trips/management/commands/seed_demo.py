"""Carga el viaje de demostración con contenido realista.

Rellena los viajes del usuario demo (por defecto ``demo_poketrip``) con
itinerarios, gastos, reservas y documentos coherentes para que la cuenta de
prueba se vea viva y profesional. Es idempotente: relanzarlo reconstruye los
viajes demo desde cero (solo toca los viajes de ESE usuario).

Uso:  python manage.py seed_demo [--user demo_poketrip] [--force]

Sin ``--force`` solo rellena viajes vacíos (no pisa contenido existente),
por lo que puede ejecutarse en cada deploy sin dañar datos.
"""
from datetime import date, time, timedelta
from decimal import Decimal
from io import StringIO

from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from trips.models import (Document, Expense, ItineraryItem, Reservation,
                          Trip, TripDay)


# ── helpers de datos ──────────────────────────────────────────────────────
def T(hhmm):
    return time(int(hhmm[:2]), int(hhmm[3:5]))


def item(kind, title, start=None, end=None, loc='', cost=None,
         status='pending', desc=''):
    return {
        'type': kind, 'title': title,
        'start': T(start) if start else None,
        'end': T(end) if end else None,
        'loc': loc, 'cost': Decimal(cost) if cost else None,
        'status': status, 'desc': desc,
    }


def _simple_pdf(title, lines):
    """PDF mínimo de una página (Helvetica), sin dependencias externas."""
    def esc(t):
        return t.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')

    stream = ['BT', '/F1 18 Tf', '56 780 Td', f'({esc(title)}) Tj',
              '/F1 11 Tf', '0 -40 Td', '16 TL']
    for line in lines:
        stream.append(f'({esc(line)}) Tj T*')
    stream.append('ET')
    content = '\n'.join(stream).encode('latin-1', 'replace')
    objs = [
        b'<< /Type /Catalog /Pages 2 0 R >>',
        b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
        b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] '
        b'/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>',
        b'<< /Length %d >>\nstream\n' % len(content) + content + b'\nendstream',
        b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',
    ]
    out = bytearray(b'%PDF-1.4\n')
    offsets = []
    for i, body in enumerate(objs, 1):
        offsets.append(len(out))
        out += b'%d 0 obj\n' % i + body + b'\nendobj\n'
    xref = len(out)
    out += b'xref\n0 %d\n' % (len(objs) + 1)
    out += b'0000000000 65535 f \n'
    for off in offsets:
        out += b'%010d 00000 n \n' % off
    out += (b'trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n'
            % (len(objs) + 1, xref))
    return bytes(out)


# ── contenido de los viajes demo ──────────────────────────────────────────
TRIPS = [
    {
        'title': 'Tokio 2027', 'destination': 'Tokio, Japón',
        'start': date(2027, 4, 5), 'end': date(2027, 4, 12),
        'budget': Decimal('2000'), 'style': 'cultural',
        #Viaje público de la demo: genera una página indexable (/viaje/…).
        'public': True,
        'days': [
            [
                item('transport', 'Narita Express → Shinjuku', '10:30', '12:00',
                     'Aeropuerto de Narita T3', '30', desc='Asiento reservado; la tarjeta Suica se carga en la estación.'),
                item('accommodation', 'Check-in en Hotel Resol Trinity', '13:00',
                     loc='Shinjuku', status='confirmed',
                     desc='Reserva confirmada; habitación con vistas a la ciudad.'),
                item('activity', 'Crucero de Shibuya y estatuilla de Hachiko', '19:00',
                     loc='Shibuya', desc='El cruce más famoso de Tokio desde el tejado de Hikarie.'),
                item('meal', 'Ramen en Ichiran', '20:30', '21:30', 'Shibuya', '14',
                     desc='Caldo tonkotsu; pide el fideo extra.'),
            ],
            [
                item('activity', 'Santuario Meiji Jingū', '09:00', '10:30',
                     'Harajuku', desc='Bosque urbano y omamori (amuletos) en la entrada.'),
                item('activity', 'Calle Takeshita y modas de Harajuku', '11:00', '13:00',
                     'Harajuku', '20', desc='Crepes y tiendas vintage.'),
                item('activity', 'Hanami en Shinjuku Gyoen', '15:00', '17:30',
                     'Shinjuku', '5', desc='Cerzos en flor; zona de picnic reservada.'),
                item('meal', 'Izakaya en Omoide Yokochō', '20:00', '22:00',
                     'Shinjuku', '45', desc='Yakitori y highball en el callejón.'),
            ],
            [
                item('activity', 'Sensō-ji y calle Nakamise', '09:30', '11:30',
                     'Asakusa', desc='Kaminarimon antes de que se llene.'),
                item('activity', 'Parque Ueno y Museo Nacional de Tokio', '12:00', '16:00',
                     'Ueno', '15', desc='Hanami y colección de samurái.'),
                item('meal', 'Sushi en Uogashi (barra)', '19:30', '21:00',
                     'Ginza', '60', desc='Menú omakase; conviene reservar.'),
            ],
            [
                item('activity', 'teamLab Planets', '10:00', '12:30', 'Toyosu', '34',
                     status='confirmed', desc='Entrada comprada; zonas de agua y flores infinitas.'),
                item('meal', 'Brunch en mercado exterior de Tsukiji', '13:30', '15:00',
                     'Tsukiji', '40', desc='Tamagoyaki y puestos de atún.'),
                item('activity', 'Ginza e Itoya (papelería)', '16:30', '18:30', 'Ginza',
                     desc='La tienda de papelería de 8 plantas.'),
                item('activity', 'Tokio Tower de noche', '20:00', '21:30', 'Minato', '12',
                     desc='Mejor luz sobre las 21:30.'),
            ],
            [
                item('transport', 'Ida y vuelta a Hakone (Hakone Free Pass)', '07:30',
                     None, 'Shinjuku', '95',
                     desc='Teleférico, barco pirata y funicular incluidos.'),
                item('activity', 'Ōwakudani y teleférico', '10:00', '13:00', 'Hakone',
                     desc='Huevos negros y vista al Fuji si el cielo acompaña.'),
                item('activity', 'Onsen en Hakone Yumoto', '17:00', '19:00', 'Hakone', '25',
                     desc='Ryokan tradicional con baño privado.'),
            ],
            [
                item('activity', 'Akihabara y radio kaikan', '10:00', '12:30',
                     'Akihabara', '30', desc='Electrónica y videojuegos retro.'),
                item('activity', 'Nakano Broadway', '14:00', '16:30', 'Nakano', '20',
                     desc='Pisos de mandarake y figuras de anime.'),
                item('meal', 'Yakitori y soba en Yanaka', '19:30', '21:00', 'Yanaka', '35',
                     desc='Ambiente de barrio antiguo.'),
            ],
            [
                item('activity', 'Miraikan y rueda de Odaiba', '10:30', '13:30',
                     'Odaiba', '24', desc='Robots y vistas a la bahía.'),
                item('activity', 'Últimas compras: Shibuya 109 y Don Quijote', '16:00', '19:00',
                     'Shibuya', '120', desc='Tax free con el pasaporte.'),
                item('meal', 'Cena de despedida: sushi transmitado', '20:00', '21:30',
                     'Shibuya', '55', desc='Genki Sushi; reserva online.'),
            ],
            [
                item('activity', 'Paseo final por Shinjuku Gyoen', '08:30', '10:00',
                     'Shinjuku', '5'),
                item('transport', 'Narita Express al aeropuerto', '12:00', '14:00',
                     'Shinjuku', '30'),
                item('transport', 'Vuelo a Madrid', '15:45', loc='Narita T1',
                     status='confirmed', desc='ANA NH2108; puerta cierra 45 min antes.'),
            ],
        ],
        'expenses': [
            ('transport', 'Vuelo ida y vuelta Madrid–Tokio (ANA)', '612', 0, None, 'Dos maletas facturadas.'),
            ('accommodation', 'Hotel Resol Trinity (7 noches)', '585', 0, 7, ''),
            ('transport', 'Suica y Narita Express', '74', 0, None, ''),
            ('activities', 'teamLab Planets', '34', 3, None, ''),
            ('food', 'Sushi en Uogashi', '60', 2, None, ''),
            ('food', 'Izakaya en Omoide Yokochō', '45', 1, None, ''),
            ('activities', 'Hakone Free Pass', '95', 4, None, ''),
            ('food', 'Brunch en Tsukiji', '40', 3, None, ''),
            ('other', 'Compras y souvenirs', '148', 6, None, ''),
            ('food', 'Street food y konbini', '36', 1, None, ''),
        ],
        'reservations': [
            ('flight', 'ANA — Madrid ⇄ Tokio', 'NH2107 / NH2108', 0, 7,
             'Asientos 32K y 32J; maleta facturada.'),
            ('hotel', 'Resol Trinity Haneda', 'RS-4471', 0, 7,
             'Habitación twin; desayuno incluido.'),
            ('activity', 'teamLab Planets TOKYO DOME', 'TL-99213', 3, 3,
             'Entrada 10:00; zonas de agua.'),
        ],
        'documents': [
            ('billete_avion_ana.pdf', 'Billete electrónico ANA',
             ['Pasajero: G. García', 'Vuelo NH2107 MAD→NRT 05/04/2027 11:20',
              'Vuelo NH2108 NRT→MAD 12/04/2027 15:45', 'Localizador: NH2107 / NH2108']),
            ('confirmacion_hotel_resol.pdf', 'Confirmación Hotel Resol Trinity',
             ['Check-in: 05/04/2027 · Check-out: 12/04/2027',
              'Habitación Twin · 7 noches', 'Referencia: RS-4471']),
            ('seguro_viaje.pdf', 'Seguro de viaje Europa-Asia',
             ['Cobertura médica: 300.000 EUR', 'Equipaje: 150 EUR',
              'Póliza: 2027-ES-004412']),
        ],
    },
    {
        'title': 'Viaje a Lisboa', 'destination': 'Lisboa, Portugal',
        'start': date(2026, 3, 10), 'end': date(2026, 3, 15),
        'budget': Decimal('600'), 'style': 'city',
        'days': [
            [
                item('transport', 'Vuelo y Aerobus al centro', '10:00', '11:30',
                     'Aeropuerto de Lisboa'),
                item('activity', 'Paseo por Alfama', '14:00', '17:00', 'Alfama',
                     desc='Calles de miradores y azulejos.'),
                item('meal', 'Sardinas a la parrilla en Casa Mae', '20:00', '21:30',
                     'Alfama', '22'),
                item('activity', 'Fado en una casa de fado', '22:00', '23:30',
                     'Alfama', '25', desc='Reserva recomendada.'),
            ],
            [
                item('activity', 'Belém: Jerónimos y pastéis de nata', '10:00', '13:00',
                     'Belém', '12'),
                item('activity', 'MAAT y paseo por el Tajo', '15:00', '17:00', 'Belém'),
                item('meal', 'Time Out Market', '20:00', '21:30', 'Cais do Sodré', '35'),
            ],
            [
                item('transport', 'Tren a Sintra', '08:30', '09:30', 'Estación de Rossio',
                     '10'),
                item('activity', 'Palacio da Pena', '10:00', '12:30', 'Sintra', '20',
                     desc='Entrada por franjas horarias.'),
                item('activity', 'Castillo de los Moros', '15:00', '17:00', 'Sintra', '8'),
                item('meal', 'Cena en el pueblo de Sintra', '20:00', '21:30', 'Sintra', '30'),
            ],
            [
                item('activity', 'Tranvía 28 y mirador da Graça', '10:00', '12:00',
                     'Centro', desc='Sube pronto para evitar colas.'),
                item('activity', 'Castelo de São Jorge', '12:30', '14:30', 'Castelo', '15'),
                item('meal', 'Cervejaria Ramiro', '21:00', '22:30', 'Intendente', '45',
                     desc='Gambas y percebes; sin reserva, con espera.'),
            ],
            [
                item('activity', 'LX Factory y compras', '11:00', '14:00', 'Alcântara'),
                item('activity', 'Fundação Gulbenkian y Eduardo VII', '15:30', '18:00',
                     'Avenidas', desc='Jardines y colecciones modernistas.'),
                item('meal', 'Cena de despedida en Bairro Alto', '20:30', '22:30',
                     'Bairro Alto', '40'),
            ],
            [
                item('transport', 'Aerobus al aeropuerto', '09:00', '09:40',
                     'Aeropuerto de Lisboa', '6'),
                item('transport', 'Vuelo de vuelta', '12:30', loc='Lisboa T1'),
            ],
        ],
        'expenses': [
            ('transport', 'Vuelo TAP Madrid–Lisboa', '74', 0, None, ''),
            ('accommodation', 'Memory Royal Alcântara (5 noches)', '210', 0, 5, ''),
            ('transport', 'Tren a Sintra y Aerobus', '26', 2, None, ''),
            ('food', 'Sardinas y petiscos', '47', 1, None, ''),
            ('food', 'Time Out Market', '35', 1, None, ''),
            ('food', 'Cervejaria Ramiro', '45', 3, None, ''),
            ('food', 'Cena de despedida', '40', 4, None, ''),
            ('activities', 'Pena, castillos y fado', '70', 2, None, ''),
            ('other', 'Souvenirs y azulejos', '38', 4, None, ''),
        ],
        'reservations': [
            ('flight', 'TAP Air Portugal — Madrid ⇄ Lisboa', 'TP 1035 / TP 1034',
             0, 5, 'Asientos 12A y 12F.'),
            ('hotel', 'Memory Royal Alcântara', 'MR-2214', 0, 5,
             'Habitación doble; desayuno incluido.'),
        ],
        'documents': [
            ('billete_tap.pdf', 'Billete electrónico TAP',
             ['Pasajero: G. García', 'TP 1035 MAD→LIS 10/03/2026 09:15',
              'TP 1034 LIS→MAD 15/03/2026 12:30', 'Localizador: TP1035']),
            ('confirmacion_hotel_lisboa.pdf', 'Confirmación Memory Royal',
             ['Check-in: 10/03/2026 · Check-out: 15/03/2026',
              'Habitación doble · 5 noches', 'Referencia: MR-2214']),
        ],
    },
    {
        'title': 'Escocia en coche', 'destination': 'Edimburgo, Reino Unido',
        'start': date(2026, 9, 5), 'end': date(2026, 9, 12),
        'budget': Decimal('1400'), 'style': 'nature',
        'days': [
            [
                item('transport', 'Vuelo y recogida de coche en el aeropuerto', '09:00',
                     '11:00', 'Edimburgo Airport'),
                item('activity', 'Check-in y Royal Mile', '14:00', '18:00', 'Old Town'),
                item('meal', 'Cena en Cowgate', '20:00', '21:30', 'Cowgate', '25'),
            ],
            [
                item('activity', 'Castillo de Edimburgo', '09:30', '12:00', 'Old Town',
                     '22', desc='Las joyas de la corona a primera hora.'),
                item('activity', 'Arthur’s Seat al atardecer', '15:00', '17:30',
                     'Salisbury Crags', desc='Subida corta con vistas 360º.'),
                item('meal', 'Haggis y whisky en O’Neill’s', '19:00', '21:00',
                     'Cowgate', '24'),
            ],
            [
                item('transport', 'Conducir a Glencoe', '08:00', '10:00', 'Glencoe',
                     desc='Ruta escénica por Rannoch Moor.'),
                item('activity', 'Glencoe y los Tres Glens', '10:00', '13:00', 'Glencoe'),
                item('meal', 'Almuerzo de inn en el valle', '13:30', '14:30', 'Glencoe', '18'),
            ],
            [
                item('activity', 'Nevis Range y Fort William', '10:00', '13:30',
                     'Fort William', '35', desc='Teleférico hasta Aonach Mor.'),
                item('activity', 'Viaducto de Glenfinnan', '15:00', '16:30', 'Glenfinnan',
                     desc='El puente del expreso de Hogwarts.'),
            ],
            [
                item('transport', 'Conducir a Mallaig', '09:00', '10:30', 'Mallaig'),
                item('transport', 'Ferry a la Isle of Skye', '12:00', '13:30', 'Mallaig',
                     '45', desc='Reserva el trayente de vehículos.'),
                item('activity', 'Check-in en Portree', '15:00', '16:00', 'Portree'),
            ],
            [
                item('activity', 'Quiraing y Old Man of Storr', '09:30', '13:00',
                     'Isle of Skye', desc='Parkings de contención: temprano.'),
                item('activity', 'Castillo de Dunvegan', '15:00', '17:00', 'Dunvegan', '18'),
                item('meal', 'Marisco en Uig', '20:00', '21:30', 'Uig', '38'),
            ],
            [
                item('transport', 'Ruta escénica por Glen Roy a Inverness', '09:00',
                     '12:30', 'Glen Roy'),
                item('activity', 'Loch Ness y castillo de Urquhart', '13:30', '16:00',
                     'Loch Ness', '12'),
                item('meal', 'Cena en Inverness', '20:00', '21:30', 'Inverness', '32'),
            ],
            [
                item('transport', 'Vuelta a Edimburgo y devolución del coche', '09:00',
                     '11:30', 'Edimburgo Airport'),
                item('transport', 'Vuelo de vuelta', '14:00', loc='Edimburgo Airport'),
            ],
        ],
        'expenses': [
            ('transport', 'Vuelo Madrid–Edimburgo (Vueling)', '118', 0, None, ''),
            ('transport', 'Coche SUV 7 días', '340', 0, 7, 'Franquicia reducida contratada.'),
            ('transport', 'Combustible y peajes', '95', 1, None, ''),
            ('accommodation', 'Gîtes y hotels (7 noches)', '520', 0, 7, ''),
            ('food', 'Comidas y whiskies', '160', 1, None, ''),
            ('activities', 'Castillos, Nevis Range y ferry', '80', 2, None, ''),
        ],
        'reservations': [
            ('car', 'Enterprise — SUV 4x4', 'SC-8812', 0, 7,
             'Recogida y devolución en el aeropuerto.'),
            ('hotel', 'Premier Inn Edinburgh', 'PI-5521', 0, 2, 'Primera noche tras el vuelo.'),
            ('hotel', 'Skye Bridge Hotel', 'SB-3308', 4, 6, 'Dos noches en Portree.'),
        ],
        'documents': [
            ('voucher_coche_scotland.pdf', 'Voucher del coche de alquiler',
             ['Vehículo: SUV 4x4 · Enterprise', 'Recogida: 05/09/2026 11:00',
              'Devolución: 12/09/2026 11:00', 'Referencia: SC-8812']),
            ('billete_vueling.pdf', 'Billete electrónico Vueling',
             ['Pasajero: G. García', 'VY 1071 MAD→EDI 05/09/2026 07:00',
              'VY 1072 EDI→MAD 12/09/2026 14:00']),
        ],
    },
    {
        'title': 'Roadtrip Alpes', 'destination': 'Ginebra, Suiza',
        'start': date(2026, 7, 1), 'end': date(2026, 7, 8),
        'budget': Decimal('1700'), 'style': 'adventure',
        'days': [
            [
                item('transport', 'Vuelo a Ginebra y recogida de coche', '10:00', '12:00',
                     'Ginebra Airport'),
                item('activity', 'Lago Lemano y Jet d’Eau', '15:00', '18:00', 'Ginebra'),
                item('meal', 'Fondue en el casco antiguo', '20:00', '21:30', 'Ginebra', '38'),
            ],
            [
                item('transport', 'Conducir a Annecy', '09:00', '10:30', 'Annecy'),
                item('activity', 'Annecy: canalas y casco viejo', '11:00', '14:00',
                     'Annecy', desc='La Venecia de los Alpes.'),
                item('meal', 'Cena a orillas del lago', '20:00', '21:30', 'Annecy', '42'),
            ],
            [
                item('transport', 'Conducir a Chamonix', '09:30', '11:30', 'Chamonix'),
                item('activity', 'Aiguille du Midi', '12:00', '15:00', 'Chamonix', '95',
                     desc='A 3.842 m; reserva la franja de mañana.'),
                item('meal', 'Cena de montaña', '20:00', '21:30', 'Chamonix', '45'),
            ],
            [
                item('activity', 'Tren del Mer de Glace', '10:00', '12:00', 'Chamonix',
                     '52', desc='El tren sube al glacé en 20 min.'),
                item('activity', 'Caminita alta hacia el lago Miage', '14:00', '17:30',
                     'Chamonix', desc='Senderismo suave de 3 h.'),
            ],
            [
                item('transport', 'Conducir a Zermatt', '08:30', '12:00', 'Zermatt',
                     desc='Sin coche: el pueblo es solo para peatones.'),
                item('activity', 'Gornergrat y el Matterhorn', '13:00', '17:00', 'Zermatt',
                     '60', desc='Tren cremallera a 3.089 m.'),
            ],
            [
                item('activity', 'Cinco lagos de Zermatt', '09:00', '13:00', 'Zermatt',
                     desc='Caminata circular con reflectos del Matterhorn.'),
                item('meal', 'Raclette de despedida', '20:00', '21:30', 'Zermatt', '40'),
            ],
            [
                item('transport', 'Conducir de vuelta y devolver coche en Ginebra',
                     '09:00', '14:00', 'Ginebra'),
                item('activity', 'Ginebra: casco antiguo y jardines', '15:30', '18:00',
                     'Ginebra'),
            ],
            [
                item('transport', 'Vuelo de vuelta', '13:00', loc='Ginebra Airport'),
            ],
        ],
        'expenses': [
            ('transport', 'Vuelo Madrid–Ginebra (easyJet)', '95', 0, None, ''),
            ('transport', 'Coche compacto 7 días', '310', 0, 7, ''),
            ('transport', 'Combustible y vignette suiza', '120', 1, None, ''),
            ('accommodation', 'Hoteles y refugios (7 noches)', '640', 0, 7, ''),
            ('food', 'Fondue, raclette y marchés', '260', 1, None, ''),
            ('activities', 'Teleféricos y trenes del glacé', '210', 2, None, ''),
        ],
        'reservations': [
            ('car', 'Enterprise — Compacta', 'EP-4410', 0, 7,
             'Recogida en Ginebra Airport.'),
            ('hotel', 'Hôtel du Léman (Annecy)', 'HD-1174', 1, 2, 'Una noche junto al lago.'),
            ('hotel', 'Hotel Monte Rosa (Zermatt)', 'MR-6520', 4, 6, 'Dos noches en el pueblo.'),
        ],
        'documents': [
            ('confirmacion_hoteles_alpes.pdf', 'Confirmaciones de hotel (Alpes)',
             ['Hôtel du Léman: 02/07/2026 · 1 noche',
              'Hotel Monte Rosa: 05/07/2026 · 2 noches',
              'Referencias: HD-1174 / MR-6520']),
            ('billete_easyjet.pdf', 'Billete electrónico easyJet',
             ['Pasajero: G. García', 'EZY 1234 MAD→GVA 01/07/2026 08:10',
              'EZY 1235 GVA→MAD 08/07/2026 13:00']),
        ],
    },
    {
        'title': 'Berlín techno', 'destination': 'Berlín, Alemania',
        'start': date(2027, 1, 15), 'end': date(2027, 1, 19),
        'budget': Decimal('450'), 'style': 'city',
        'days': [
            [
                item('transport', 'Vuelo a BER y check-in', '10:00', '12:00',
                     'Berlin Brandenburg'),
                item('activity', 'East Side Gallery', '14:00', '16:00', 'Mühlenstraße',
                     desc='El tramo al aire libre del Muro.'),
                item('meal', 'Döner de Mustafa’s', '19:00', '19:45', 'Kreuzberg', '8',
                     desc='La fila vale la pena.'),
            ],
            [
                item('activity', 'Fernsemturm y panorámica', '10:00', '12:00', 'Mitte',
                     desc='Plataforma giratoria a 206 m.'),
                item('activity', 'Isla de los Museos (Pergamo)', '14:00', '17:00', 'Mitte',
                     '12'),
                item('meal', 'Cena vegana en Vega', '20:00', '21:30', 'Mitte', '24'),
            ],
            [
                item('activity', 'Checkpoint Charlie y la Guerra Fría', '15:00', '17:00',
                     'Kreuzberg'),
                item('activity', 'Noche en Tresor', '23:00', '06:00', 'Wasserkunst', '25',
                     desc='Cola desde las 23:00; sin fotos en el interior.'),
            ],
            [
                item('activity', 'Tempelhof y street art', '11:00', '13:30', 'Tempelhof',
                     desc='El antiguo aeropuerto como parque.'),
                item('meal', 'Curry 36', '14:00', '14:45', 'Kreuzberg', '6'),
                item('activity', 'Sala principal de Berghain', '23:00', '07:00',
                     'Nordbahnhof', desc='Selección estricta en la puerta; actitud respetuosa.'),
            ],
            [
                item('activity', 'Mercado de Kreuzberg (brunch)', '11:00', '13:00',
                     'Kreuzberg'),
                item('transport', 'Vuelo de vuelta', '16:00', loc='Berlin Brandenburg'),
            ],
        ],
        'expenses': [
            ('transport', 'Vuelo Madrid–Berlín (Eurowings)', '92', 0, None, ''),
            ('accommodation', 'Wombat’s City Hostel (4 noches)', '160', 0, 4,
             'Cama en room compartida.'),
            ('food', 'Döner, curry y mercados', '70', 0, None, ''),
            ('activities', 'Entradas de clubes y museos', '85', 2, None, ''),
        ],
        'reservations': [
            ('flight', 'Eurowings — Madrid ⇄ Berlín', 'EW 5512 / EW 5513', 0, 4,
             'Maleta de mano incluida.'),
            ('hotel', 'Wombat’s City Hostel Berlin', 'WB-9034', 0, 4,
             'Check-in desde las 15:00.'),
        ],
        'documents': [
            ('billete_eurowings.pdf', 'Billete electrónico Eurowings',
             ['Pasajero: G. García', 'EW 5512 MAD→BER 15/01/2027 08:30',
              'EW 5513 BER→MAD 19/01/2027 16:00']),
            ('voucher_hostal_berlin.pdf', 'Voucher del hostel',
             ['Wombat’s City Hostel Berlin', '15/01/2027 → 19/01/2027 · 4 noches',
              'Referencia: WB-9034']),
        ],
    },
    {
        'title': 'Malasia y Tailandia', 'destination': 'Bangkok, Tailandia',
        'start': date(2026, 11, 2), 'end': date(2026, 11, 20),
        'budget': Decimal('1200'), 'style': 'beach',
        'days': [
            [
                item('transport', 'Vuelo a Kuala Lumpur', '08:00', '14:00',
                     'KUL', desc='Escala corta; traslados en grab.'),
                item('activity', 'Batu Caves', '15:30', '17:30', 'Kuala Lumpur',
                     desc='272 escalones y templo hindú.'),
                item('meal', 'Street food en Jalan Alor', '20:00', '21:30',
                     'Kuala Lumpur', '18'),
            ],
            [
                item('activity', 'Torres Petronas y KL Park', '10:00', '13:00',
                     'Kuala Lumpur'),
                item('activity', 'Central Market y Chinatown (Petaling Street)', '15:00',
                     '18:00', 'Kuala Lumpur'),
                item('meal', 'Cena en Chinatown', '20:00', '21:30', 'Kuala Lumpur', '12'),
            ],
            [
                item('transport', 'Vuelo KL–Bangkok', '09:00', '11:00', 'Suvarnabhumi',
                     desc='Terminal nueva; tren a la ciudad.'),
                item('activity', 'Wat Pho y Wat Arun', '13:00', '17:00', 'Bangkok',
                     desc='Código de vestimenta: hombros y rodillas cubiertos.'),
                item('meal', 'Food street de Yaowarat', '19:30', '21:00', 'Bangkok', '15'),
            ],
            [
                item('activity', 'Gran Palacio y museo', '09:00', '12:00', 'Bangkok', '15'),
                item('activity', 'Clase de masaje thai', '14:00', '16:00', 'Bangkok', '20'),
                item('meal', 'Cena de pato laqueado', '19:00', '20:30', 'Bangkok', '30'),
            ],
            [
                item('transport', 'Van a Ao Nang', '08:00', '13:00', 'Krabi',
                     desc='Carretera costera de 5 h.'),
                item('activity', 'Playa de Railay', '15:00', '18:00', 'Railay',
                     desc='Llegada en barca desde Ao Nang.'),
                item('meal', 'Marisco en Ao Nang', '20:00', '21:30', 'Ao Nang', '26'),
            ],
            [
                item('activity', 'Tour de las 4 islas con snorkel', '08:30', '16:00',
                     'Ao Nang', '45', desc='Phra Nang, Khanabad y isla de pineapple.'),
                item('meal', 'BBQ en la playa', '19:00', '20:30', 'Ao Nang', '24'),
            ],
            [
                item('activity', 'Kayak en la laguna de Phra Nang', '09:00', '12:00',
                     'Railay', '30'),
                item('meal', 'Cena en Railay', '20:00', '21:30', 'Railay', '22'),
            ],
            [
                item('activity', 'Día libre de playa', '10:00', '18:00', 'Ao Nang',
                     desc='Hamaca y mar de Andamán.'),
                item('meal', 'Cena thai de la casa', '19:30', '21:00', 'Ao Nang', '18'),
            ],
            [
                item('transport', 'Regreso a Bangkok (van y vuelo)', '09:00', '15:00',
                     'Bangkok', '60'),
                item('activity', 'Rooftop al atardecer', '18:00', '20:00', 'Bangkok', '25',
                     desc='Código smart casual.'),
            ],
            [
                item('activity', 'Mercado flotante de Maeklong', '07:00', '10:00',
                     'Samut Songkhram', '30', desc='El tren cruza entre los puestos.'),
                item('meal', 'Almuerzo en mercado flotante', '12:00', '13:30',
                     'Samut Songkhram', '10'),
            ],
            [
                item('activity', 'Barrio de Talat Noi y street art', '10:00', '13:00',
                     'Bangkok'),
                item('meal', 'Cena en Thonglor', '20:00', '21:30', 'Bangkok', '28'),
            ],
            [
                item('activity', 'Wat Saket (Golden Mount) al atardecer', '17:00', '18:30',
                     'Bangkok', desc='318 escalones y vista del casco viejo.'),
                item('meal', 'Cena thai familiar', '20:00', '21:30', 'Bangkok', '20'),
            ],
            [
                item('activity', 'Día libre y masajes', '10:00', '18:00', 'Bangkok'),
                item('meal', 'Cena en Sukhumvit', '20:00', '21:30', 'Bangkok', '22'),
            ],
            [
                item('transport', 'Excursión a Ayutthaya', '07:30', '09:30',
                     'Ayutthaya', '25', desc='Tren de las 7:30.'),
                item('activity', 'Ruinas de Ayutthaya', '10:00', '13:00', 'Ayutthaya',
                     desc='Antigua capital; bicicleta entre templos.'),
                item('meal', 'Almuerzo junto al río', '13:30', '14:30', 'Ayutthaya', '15'),
            ],
            [
                item('activity', 'Rattanakosin a pie', '10:00', '13:00', 'Bangkok',
                     desc='Wat Phra Kaew y mural del palacio.'),
                item('meal', 'Cena de despedida thai', '20:00', '21:30', 'Bangkok', '35'),
            ],
            [
                item('activity', 'Últimas compras y check-out', '10:00', '13:00',
                     'Bangkok'),
                item('meal', 'Comida tardía en hotel', '15:00', '16:30', 'Bangkok', '12'),
            ],
            [
                item('activity', 'Día libre antes del vuelo', '10:00', '18:00', 'Bangkok'),
            ],
            [
                item('activity', 'Día libre y packing', '10:00', '14:00', 'Bangkok'),
            ],
            [
                item('transport', 'Traslado al aeropuerto', '07:00', '08:00',
                     'Suvarnabhumi'),
                item('transport', 'Vuelo de vuelta', '10:30', loc='Suvarnabhumi'),
            ],
        ],
        'expenses': [
            ('transport', 'Vuelos y vans (KL, Bangkok, Ao Nang)', '480', 0, 16, ''),
            ('accommodation', 'Hostales y guesthouses (18 noches)', '420', 0, 17, ''),
            ('food', 'Street food y mercados', '210', 0, None, ''),
            ('activities', 'Tours, snorkel y entradas', '190', 3, None, ''),
            ('other', 'SIM, lavandería y propinas', '45', 1, None, ''),
        ],
        'reservations': [
            ('flight', 'Malaysia Airlines — Madrid ⇄ Kuala Lumpur', 'MH-1027', 0, 18,
             'Escala en Doha.'),
            ('flight', 'AirAsia — Kuala Lumpur → Bangkok', 'KT-3321', 2, 2,
             'Vuelo interno de 2 h.'),
            ('hotel', 'Ao Nang Sandy Beach Resort', 'AN-77', 4, 8, 'Cuatro noches frente al mar.'),
            ('hotel', 'Rattana Hostel (Bangkok)', 'RH-118', 8, 16,
             'Barrio de Rattanakosin.'),
        ],
        'documents': [
            ('billetes_airasia_mh.pdf', 'Billetes Malaysia Airlines / AirAsia',
             ['Pasajero: G. García', 'MH 1027 MAD→KUL 02/11/2026 08:00',
              'KT 3321 KUL→DMK 04/11/2026 09:00', 'MH 1028 KUL→MAD 20/11/2026 10:30']),
            ('vouchers_alojamiento_tailandia.pdf', 'Vouchers de alojamiento',
             ['Ao Nang Sandy Beach Resort: 06/11 → 10/11/2026',
              'Rattana Hostel: 10/11 → 18/11/2026',
              'Referencias: AN-77 / RH-118']),
        ],
    },
]


def _ensure_public_trip(trip, spec):
    """Garantiza slug y publicación en los viajes marcados 'public' en la demo.

    No republica si el usuario lo despublicó (el slug se conserva al
    despublicar): solo actúa si el viaje nunca ha estado publicado.
    """
    if spec.get('public') and not trip.public_slug:
        trip.public_slug = trip.build_public_slug()
        trip.is_public = True
        trip.save(update_fields=['public_slug', 'is_public'])


class Command(BaseCommand):
    help = ('Rellena los viajes de la cuenta demo con itinerarios, gastos, '
            'reservas y documentos realistas (idempotente).')

    def add_arguments(self, parser):
        parser.add_argument('--user', default='demo_poketrip',
                            help='Usuario dueño de los viajes demo.')
        parser.add_argument('--force', action='store_true',
                            help='Reconstruye aunque los viajes ya tengan '
                                 'contenido (por defecto solo rellena huecos).')

    def handle(self, *args, **options):
        user = User.objects.filter(username=options['user']).first()
        if not user:
            self.stderr.write(self.style.ERROR(
                f'No existe el usuario "{options["user"]}". '
                'Crea la cuenta demo primero.'))
            return

        for spec in TRIPS:
            trip = Trip.objects.filter(owner=user, title=spec['title']).first()
            if trip is None:
                trip = Trip.objects.create(
                    owner=user, title=spec['title'],
                    destination=spec['destination'],
                    start_date=spec['start'], end_date=spec['end'],
                    currency='EUR', budget=spec['budget'],
                    travel_style=spec['style'],
                )
                _ensure_public_trip(trip, spec)
            else:
                _ensure_public_trip(trip, spec)
                if not options['force']:
                    # Sin --force: solo rellena viajes vacíos y garantiza presupuesto.
                    if trip.days.exists():
                        continue
                    if not trip.budget:
                        trip.budget = spec['budget']
                        trip.save(update_fields=['budget'])
                elif not trip.budget:
                    trip.budget = spec['budget']
                    trip.save(update_fields=['budget'])

            # Reconstruye desde cero (solo viajes de este usuario demo).
            ItineraryItem.objects.filter(day__trip=trip).delete()
            trip.expenses.all().delete()
            trip.reservations.all().delete()
            trip.documents.all().delete()
            trip.days.all().delete()

            for index, day_items in enumerate(spec['days'], 1):
                day = TripDay.objects.create(
                    trip=trip,
                    date=trip.start_date + timedelta(days=index - 1),
                    day_index=index,
                )
                for data in day_items:
                    ItineraryItem.objects.create(
                        day=day, item_type=data['type'], title=data['title'],
                        description=data['desc'], start_time=data['start'],
                        end_time=data['end'], location_text=data['loc'],
                        estimated_cost=data['cost'], status=data['status'],
                    )

            for category, concept, amount, off, off_end, notes in spec['expenses']:
                Expense.objects.create(
                    trip=trip, paid_by=user, category=category, concept=concept,
                    amount=Decimal(amount), currency=trip.currency,
                    date=trip.start_date + timedelta(days=off),
                    date_end=(trip.start_date + timedelta(days=off_end)
                              if off_end is not None else None),
                    notes=notes,
                )

            for kind, provider, locator, off, off_end, notes in spec['reservations']:
                Reservation.objects.create(
                    trip=trip, reservation_type=kind, provider=provider,
                    locator=locator,
                    start_date=trip.start_date + timedelta(days=off),
                    end_date=trip.start_date + timedelta(days=off_end),
                    notes=notes,
                )

            for name, title, lines in spec['documents']:
                Document.objects.create(
                    trip=trip, uploaded_by=user, name=name,
                    mime_type='application/pdf',
                    file=ContentFile(_simple_pdf(title, lines), name=name),
                )

            self.stdout.write(self.style.SUCCESS(
                f'{trip.title}: {trip.days.count()} días · '
                f'{ItineraryItem.objects.filter(day__trip=trip).count()} actividades · '
                f'{trip.expenses.count()} gastos · {trip.reservations.count()} reservas · '
                f'{trip.documents.count()} documentos'
            ))