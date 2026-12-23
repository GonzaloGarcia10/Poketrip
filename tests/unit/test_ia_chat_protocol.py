"""Tests del protocolo SSE de los chats IA.

Usan un cliente de IA simulado (FakeClient): no se llama nunca a la API
real, pero verifican el flujo completo que ven los usuarios:
  - el texto se emite en eventos {'text': ...},
  - el bloque ```json final NO se muestra y se convierte en tarjetas
    (propuesta de viaje, actividades del itinerario),
  - el bug del "chunk único" (marcador + JSON en un solo delta) no
    vuelve a perder el bloque JSON.
"""
import json
from types import SimpleNamespace
from unittest import mock

from django.test import override_settings

from tests.base import PoketripTestCase
from trips.models import AIGeneration


def _chunk(text):
    """Un chunk de streaming con un delta de contenido."""
    return SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content=text))])


class FakeCompletions:
    def __init__(self, chunks):
        self._chunks = chunks
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return iter(self._chunks)


class FakeClient:
    """Simula openai.OpenAI lo justo para _ia_stream_sse."""

    def __init__(self, chunks):
        self.chat = SimpleNamespace(completions=FakeCompletions(chunks))


def _post_chat(client, url, message):
    response = client.post(
        url,
        data=json.dumps({'message': message}),
        content_type='application/json',
        stream=True,
    )
    return response


def _collect_sse(response):
    """Lee la respuesta SSE y devuelve la lista de eventos JSON."""
    events = []
    buf = b''
    for raw in response.streaming_content:
        buf += raw
        while b'\n\n' in buf:
            part, buf = buf.split(b'\n\n', 1)
            line = part.decode('utf-8').strip()
            if line.startswith('data: '):
                events.append(json.loads(line[6:]))
    return events


def _split_events(events):
    """Devuelve (texto_concatenado, evento_done)."""
    text = ''.join(e.get('text', '') for e in events if 'text' in e)
    done = next((e for e in events if e.get('done')), None)
    return text, done


@override_settings(OPENAI_API_KEY='clave-de-test')
class ChatProtocolTests(PoketripTestCase):
    """Los tests fuerzan una clave no vacía para pasar el guard 503,
    pero el cliente real se sustituye por FakeClient en cada test."""

    def setUp(self):
        self.owner = self.make_user('proto_owner')
        self.trip = self.make_trip(self.owner, title='Lisboa26')
        self.client.force_login(self.owner)
        self.patcher = mock.patch('trips.views._ia_client')
        self.mock_client_factory = self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def _use_chunks(self, chunks):
        fake = FakeClient(chunks)
        self.mock_client_factory.return_value = fake
        return fake

    # ── Chat general ──

    def test_general_propone_crear_viaje(self):
        self._use_chunks([
            _chunk('¡Genial! Te dejo el viaje propuesto: '),
            _chunk('pulsa Crear viaje.'),
            _chunk('```json\n{"action": "create_trip", "title": "Viaje a Tokio", '
                   '"destination": "Tokio, Japón", "start_date": "2027-04-05", '
                   '"end_date": "2027-04-12", "travel_style": "city"}\n```'),
        ])
        response = _post_chat(self.client, '/trips/api/ia/chat/',
                              'Quiero un viaje a Tokio')
        self.assertEqual(response.status_code, 200)
        text, done = _split_events(_collect_sse(response))
        self.assertIsNotNone(done)
        proposal = done.get('proposal')
        self.assertIsNotNone(proposal, 'El evento done debe traer la propuesta')
        self.assertEqual(proposal['action'], 'create_trip')
        self.assertEqual(proposal['title'], 'Viaje a Tokio')
        # El JSON nunca debe aparecer en el texto visible
        self.assertNotIn('```', text)
        self.assertNotIn('{"action"', text)

    def test_general_add_items_con_viaje_del_usuario(self):
        self._use_chunks([
            _chunk('Hecho, te dejo las actividades:'),
            _chunk('```json\n{"action": "add_items", "trip_id": %d, "items": ['
                   '{"day": 1, "title": "Museo", "item_type": "activity", '
                   '"start_time": "10:00", "location_text": "Centro"}]}\n```' % self.trip.pk),
        ])
        response = _post_chat(self.client, '/trips/api/ia/chat/',
                              'Añade un museo a mi itinerary')
        text, done = _split_events(_collect_sse(response))
        self.assertEqual(done.get('trip_id'), self.trip.pk)
        self.assertEqual(len(done.get('items', [])), 1)
        self.assertEqual(done['items'][0]['title'], 'Museo')
        self.assertNotIn('```', text)

    def test_general_propone_add_expenses(self):
        self._use_chunks([
            _chunk('Te dejo el presupuesto:'),
            _chunk('```json\n{"action": "add_expenses", "trip_id": %d, "expenses": ['
                   '{"concept": "Vuelo ida", "category": "transport", "amount": 320.5, '
                   '"currency": "EUR", "date": "2027-04-05"}]}\n```' % self.trip.pk),
        ])
        response = _post_chat(self.client, '/trips/api/ia/chat/',
                              'Añade el vuelo a los gastos de mi viaje')
        text, done = _split_events(_collect_sse(response))
        proposal = done.get('proposal')
        self.assertIsNotNone(proposal)
        self.assertEqual(proposal['action'], 'add_expenses')
        self.assertEqual(proposal['trip_id'], self.trip.pk)
        self.assertEqual(len(proposal['expenses']), 1)
        self.assertEqual(proposal['expenses'][0]['concept'], 'Vuelo ida')
        # No debe tratarse como items de itinerario
        self.assertEqual(done.get('items', []), [])
        self.assertNotIn('```', text)

    def test_general_propone_add_reservations(self):
        self._use_chunks([
            _chunk('Anotado:'),
            _chunk('```json\n{"action": "add_reservations", "trip_id": %d, "reservations": ['
                   '{"reservation_type": "flight", "provider": "Iberia", '
                   '"start_date": "2027-04-05"}]}\n```' % self.trip.pk),
        ])
        response = _post_chat(self.client, '/trips/api/ia/chat/',
                              'Guarda mi reserva de vuelo')
        text, done = _split_events(_collect_sse(response))
        proposal = done.get('proposal')
        self.assertIsNotNone(proposal)
        self.assertEqual(proposal['action'], 'add_reservations')
        self.assertEqual(proposal['reservations'][0]['provider'], 'Iberia')
        self.assertEqual(done.get('items', []), [])
        self.assertNotIn('```', text)

    def test_general_propone_add_documents(self):
        self._use_chunks([
            _chunk('Lista de documentos:'),
            _chunk('```json\n{"action": "add_documents", "trip_id": %d, "documents": ['
                   '{"name": "Pasaporte"}, {"name": "Seguro de viaje"}]}\n```' % self.trip.pk),
        ])
        response = _post_chat(self.client, '/trips/api/ia/chat/',
                              'Añade los documentos que debo llevar')
        text, done = _split_events(_collect_sse(response))
        proposal = done.get('proposal')
        self.assertIsNotNone(proposal)
        self.assertEqual(proposal['action'], 'add_documents')
        self.assertEqual(len(proposal['documents']), 2)
        self.assertEqual(done.get('items', []), [])
        self.assertNotIn('```', text)

    def test_general_json_completo_en_un_solo_chunk(self):
        """Regresión: si el proveedor manda marcador + JSON + cierre en un
        único delta, el bloque ya no se pierde (bug del chunk único)."""
        self._use_chunks([
            _chunk('¡Aquí tienes! ```json\n{"action": "create_trip", "title": "Roma", '
                   '"destination": "Roma", "start_date": "2027-05-01", '
                   '"end_date": "2027-05-04", "travel_style": "cultural"}\n```'),
        ])
        response = _post_chat(self.client, '/trips/api/ia/chat/',
                              'Crea un viaje a Roma')
        text, done = _split_events(_collect_sse(response))
        proposal = done.get('proposal')
        self.assertIsNotNone(proposal, 'El JSON de un solo chunk debe detectarse')
        self.assertEqual(proposal['title'], 'Roma')
        self.assertNotIn('```', text)

    def test_general_pregunta_normal_sin_tarjetas(self):
        self._use_chunks([_chunk('Tokio en abril es '), _chunk('genial 🌸')])
        response = _post_chat(self.client, '/trips/api/ia/chat/',
                              '¿Qué clima tiene Tokio?')
        text, done = _split_events(_collect_sse(response))
        self.assertEqual(text, 'Tokio en abril es genial 🌸')
        self.assertEqual(done.get('items', []), [])
        self.assertIsNone(done.get('proposal'))

    # ── Chat de viaje ──

    def test_viaje_genera_items_y_registra_generacion(self):
        items_json = json.dumps([
            {'day': 1, 'title': 'Torre de Belém', 'item_type': 'activity',
             'start_time': '10:00', 'location_text': 'Belém'},
            {'day': 1, 'title': 'Pastéis de Belém', 'item_type': 'meal',
             'start_time': '12:00', 'location_text': 'Belém'},
        ], ensure_ascii=False)
        self._use_chunks([
            _chunk('Aquí tienes el día 1:'),
            _chunk('```json\n' + items_json + '\n```'),
        ])
        response = _post_chat(self.client, f'/trips/api/ia/{self.trip.pk}/chat/',
                              'Genera actividades para el día 1')
        self.assertEqual(response.status_code, 200)
        text, done = _split_events(_collect_sse(response))
        items = done.get('items', [])
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]['title'], 'Torre de Belém')
        self.assertNotIn('```', text)
        # El chat de viaje guarda el registro AIGeneration
        gen = AIGeneration.objects.filter(trip=self.trip).first()
        self.assertIsNotNone(gen)
        self.assertEqual(len(gen.response['items']), 2)
        self.assertEqual(gen.response['reply'], text.strip())

    def test_viaje_json_malformado_no_rompe_el_chat(self):
        self._use_chunks([
            _chunk('Casi: ```json'),
            _chunk('\n[{ day: 1, title: x }'),  # JSON inválido a propósito
        ])
        response = _post_chat(self.client, f'/trips/api/ia/{self.trip.pk}/chat/',
                              'Genera algo')
        self.assertEqual(response.status_code, 200)
        text, done = _split_events(_collect_sse(response))
        # No debe explotar: items vacíos y el registro se guarda igualmente
        self.assertEqual(done.get('items', []), [])
        self.assertTrue(AIGeneration.objects.filter(trip=self.trip).exists())