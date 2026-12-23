"""Tests del servicio de lugares/reseñas (Foursquare) usado por el asistente IA."""
from tests.base import PoketripTestCase

from trips.places import eat_recommendations, is_eat_intent, recommendations_block


class EatIntentTests(PoketripTestCase):
    def test_detecta_pregunta_de_comida(self):
        self.assertTrue(is_eat_intent('¿Dónde comer cerca del hotel?'))
        self.assertTrue(is_eat_intent('Recomiéndame un restaurante en Tokio'))
        self.assertTrue(is_eat_intent('Quiero tapear esta tarde'))

    def test_no_detecta_preguntas_que_no_son_de_comida(self):
        self.assertFalse(is_eat_intent('¿Cuánto he gastado?'))
        self.assertFalse(is_eat_intent('Añade un museo al día 2'))
        self.assertFalse(is_eat_intent(''))


class PlacesServiceTests(PoketripTestCase):
    def setUp(self):
        self.owner = self.make_user('food_owner')
        self.trip = self.make_trip(self.owner)

    def test_sin_clave_devuelve_vacio_sin_salir_a_la_red(self):
        # FSQ_API_KEY se fuerza a '' en PoketripTestCase: el servicio debe
        # devolver [] sin ninguna llamada externa (ni geocoding ni Foursquare).
        self.assertEqual(eat_recommendations(self.trip), [])
        self.assertEqual(recommendations_block(self.trip), '')