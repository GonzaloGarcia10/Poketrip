"""Suite de tests de PokeTrip, organizada por tipo de test.

- tests.unit/          1. Unitarios / de API (modelos, formularios, endpoints JSON)
- tests.integration/   2. De integración (auth y flujo de viaje contra la BD)
- tests.components/    3. De componente UI (renderizado de plantillas)
- tests.functional/    4. Funcionales / E2E (recorridos completos de usuario)
- tests.nonfunctional/ 5. No funcionales (recuento de consultas, ráfagas)

El test de estrés se ejecuta aparte con `python scripts/load_test.py`.
"""