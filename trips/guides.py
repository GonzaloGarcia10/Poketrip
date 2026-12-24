"""Guías de destino estáticas e indexables (/guias/<slug>/).

Contenido editorial curado (no generado en runtime): cada guía es una
página pública con texto único, FAQ y datos prácticos pensada para SEO
orgánico y para enlazar hacia el producto (registro + viaje de ejemplo).

Estructura de cada guía:
    slug, cover, meta_title, meta_description, h1, kicker, destination,
    intro (párrafos), sections (heading/paras/items), budget
    (rows/note dentro de la section), faq (preguntas), related (slugs),
    example_trip_slug
"""

GUIDES = (
    {
        'slug': 'que-hacer-en-tokio',
        'cover': 'img/covers/tokio.svg',
        'meta_title': 'Qué hacer en Tokio: guía de viaje práctica | PokeTrip',
        'meta_description': (
            'Guía real para tu viaje a Tokio: qué ver, barrios, transporte, '
            'presupuesto por día y consejos. Planifica tu itinerario gratis con PokeTrip.'
        ),
        'h1': 'Qué hacer en Tokio: la guía práctica para tu primer viaje',
        'kicker': 'Guía de destino · Japón',
        'destination': 'Tokio, Japón',
        'intro': [
            'Tokio intimida a primera vista y enamora a la segunda. Es una ciudad '
            'de contrastes: templos con siglos de historia junto a rascacielos, '
            'barrios enteros dedicados a una sola cosa (la moda en Harajuku, la '
            'electrónica en Akihabara) y la mejor escena gastronómica del planeta '
            'sin necesidad de gastar como en un restaurante con estrella.',
            'Esta guía es lo que le contarías a un amigo antes de su primer viaje: '
            'qué merece la pena de verdad, cómo moverte sin volverte loco y cuánto '
            'dinero llevar. Al final tienes un itinerario de ejemplo de 8 días que '
            'puedes clonar y editar en PokeTrip.',
        ],
        'sections': [
            {
                'heading': 'Cuándo viajar a Tokio',
                'paras': [
                    'De finales de marzo a principios de abril llega la sakura '
                    '(cerezo en flor): espectaculares, pero los días más caros y '
                    'concurridos del año. Noviembre y diciembre ofrecen el clima '
                    'más agradable y cielos despejados. Evita julio y agosto '
                    '(humedad y tifones), salvo que quieras un festival veraniego '
                    'como el Sumidagawa.',
                ],
            },
            {
                'heading': 'Qué ver y hacer',
                'paras': [
                    'Tokio se recorre por barrios: cada zona tiene personalidad '
                    'propia. Concéntrate en una o dos por día para no pasar la '
                    'vida dentro del metro.',
                ],
                'bullets': [
                    'Senso-ji y Asakusa: el templo de la gran linterna y la calle '
                    'Nakamise; ve antes de las 9 para evitar multitudes.',
                    'Shibuya: el cruce peatonal más famoso del mundo, el perro '
                    'Hachikō y las izakayas de neón de Yodobashi.',
                    'teamLab (Planets o Arima): arte digital inmersivo; reserva la '
                    'entrada con varios días de antelación.',
                    'Mercado exterior de Tsukiji: desayunos de sushi y tamago '
                    'fresísimo a precio de mercado.',
                    'Shinjuku: rascacielos, Golden Gai y los microbares de neón de '
                    'Omoide Yokocho para cenar.',
                    'Harajuku y Takeshita: modas extremas y crepes; sigue hasta '
                    'Meiji Jingū, el santuario del bosque urbano.',
                    'Excursión a Hakone o al Monte Fuji: un día fuera de la ciudad '
                    'con onsen y vistas al Fuji (con cielo despejado, postal).',
                ],
            },
            {
                'heading': 'Cómo moverte',
                'paras': [
                    'Compra una tarjeta Suica o Pasmo (en el aeropuerto o en '
                    'cualquier máquina): sirve para metro, tren y tiendas 24 h. El '
                    'metro es rapidísimo y toda la señalización incluye romaji; '
                    'con Google Maps offline sobra. Para el Shinkansen fuera de '
                    'Tokio, evalúa el JR Pass solo si haces varios trayectos '
                    'largos: para quedarse en la ciudad no compensa.',
                ],
            },
            {
                'heading': 'Presupuesto orientativo por día',
                'paras': [],
                'budget_rows': [
                    ('Alojamiento (hostal u hotel 3 estrellas)', '45–120 €'),
                    ('Comida (mercado e izakaya moderada)', '25–45 €'),
                    ('Metro y trenes urbanos', '8–15 €'),
                    ('Atracciones y templos', '10–30 €'),
                ],
                'budget_note': (
                    'Con 120–180 € al día viajas cómodo en perfil medio. Las '
                    'tiendas 24 h (kombini) salvan cualquier presupuesto: comida '
                    'sorprendentemente buena por 5–8 €.'
                ),
            },
            {
                'heading': 'Consejos locales',
                'paras': [
                    'Aunque Tokio es cashless en muchos sitios, lleva efectivo: '
                    'templos, mercados y algunas izakayas solo aceptan yen. En el '
                    'metro no se habla ni se llama por teléfono, y la basura se '
                    'lleva a la kombini (casi no hay cubos en la calle). Y come '
                    'donde veas cola de locales: el sushi de pie de 3 € suele '
                    'ganarle a menús de 40 €.',
                ],
            },
        ],
        'faq': [
            ('¿Cuántos días necesito para Tokio?',
             'Con 4–5 días tienes lo esencial (barrios, mercados y una excursión). '
             'Para inclinar Kioto u Osaka, suma días.'),
            ('¿El JR Pass compensa para visitar solo Tokio?',
             'No. El JR Pass se amortiza con trayectos largos (Tokio–Kioto a ida '
             'y vuelta). Si tu viaje es solo Tokio, paga trayectos sueltos con '
             'Suica.'),
            ('¿Hace falta hablar japonés?',
             'En zonas turísticas el inglés basta y las señales incluyen romaji. '
             'Aprender cinco frases (sumimasen, arigatō gozaimashita) mejora '
             'toda la experiencia.'),
            ('¿Es seguro viajar a Tokio?',
             'Es una de las grandes ciudades más seguras del mundo. El cuidado '
             'habitual de ciudad grande es todo lo que requiere.'),
        ],
        'related': ('que-ver-en-lisboa', 'guia-malasia-tailandia'),
        'example_trip_slug': 'tokio-2027',
    },
    {
        'slug': 'que-ver-en-lisboa',
        'cover': 'img/covers/lisboa.svg',
        'meta_title': 'Qué ver en Lisboa: guía de viaje por barrios | PokeTrip',
        'meta_description': (
            'Lisboa en 3–4 días: barrios, miradouros, tranvía 28, Sintra y cuánto '
            'dinero llevar. Itinerario gratis y editable en PokeTrip.'
        ),
        'h1': 'Qué ver en Lisboa: barrios, miradouros y tabernas sin trampas',
        'kicker': 'Guía de destino · Portugal',
        'destination': 'Lisboa, Portugal',
        'intro': [
            'Lisboa es la ciudad de las siete colinas, los azulejos y una luz que '
            'rellena de oro solo aquí. Es compacta, asequible para los estándares '
            'del norte de Europa y una de las mejores capitales para un primer '
            'viaje corto: se recorre a pie (con respeto por las cuestas) y se '
            'come de maravilla con poco dinero.',
            'Esta guía te deja preparar 3–4 días perfectos: qué barrios ver y en '
            'qué orden, cuándo subir a un mirador (y cómo evitar el tranvía 28 a '
            'horas punta) y cuánto gastar al día.',
        ],
        'sections': [
            {
                'heading': 'Cuándo viajar',
                'paras': [
                    'Marzo–mayo y septiembre–octubre: clima agradable y luz de '
                    'postal. Julio y agosto son calurosos (33–38 °C), pero traen '
                    'las fiestas de barrio y las noches largas. El invierno es '
                    'suave y barato, con días cortos.',
                ],
            },
            {
                'heading': 'Qué ver (y en qué orden)',
                'paras': [
                    'Lisboa funciona por barrios conectados por colinas y '
                    'tranvías. Agrúpalos por zona para no subir y bajar '
                    'constantemente:',
                ],
                'bullets': [
                    'Alfama: el barrio morisco laberíntico; callejeo, fado y el '
                    'Miradouro de Santa Luzia al atardecer.',
                    'Castelo de São Jorge: la mejor vista de la ciudad; entra a la '
                    'apertura para evitar colas.',
                    'Belém: Torre de Belém, Mosteiro dos Jerónimos y el pastel de '
                    'nata original de la fábrica de Belém (calientito, con '
                    'canela).',
                    'Baixa y Chiado: la ciudad pomplina; elevador de Santa Justa '
                    'y tertulia en el Café A Brasileira.',
                    'LX Factory: antigua nave industrial convertida en concept '
                    'stores, librerías y brunch.',
                    'Time Out Market: comida de chefs a precio de mercado; ve en '
                    'hora punta y comparte mesa.',
                    'Excursión a Sintra: palacios y pena en un día (tren desde '
                    'Rossio; reserva la fila del Pena online).',
                ],
            },
            {
                'heading': 'Transporte y mapa',
                'paras': [
                    'El metro llega a todo lo importante y la tarjeta Viva '
                    'Viagem zapping sale más barata que el billete sencillo. El '
                    'tranvía 28 es atracción en sí misma, pero a las 10 de la '
                    'mañana es una trampa: úsalo a primera hora o sube en el '
                    'funicular de Glória. Y calzado cómodo: la calçada (adoquín) '
                    'es bonita y resbaladiza a la vez.',
                ],
            },
            {
                'heading': 'Presupuesto orientativo por día',
                'paras': [],
                'budget_rows': [
                    ('Alojamiento (hostal u hotel 3 estrellas)', '40–100 €'),
                    ('Comida (menú del día y tabernas)', '20–40 €'),
                    ('Metro y tranvías', '5–7 €'),
                    ('Entradas y miradouros', '5–15 €'),
                ],
                'budget_note': (
                    'Con 70–110 € al día comes de maravilla. El menú do prato '
                    '(plato del día con sopa, bebida y café) ronda los 10–13 €.'
                ),
            },
            {
                'heading': 'Qué comer sin fallar',
                'paras': [
                    'Pasteles de nata (recién salidos del horno), bacallao '
                    'preparado de mil maneras, caldos de marisco en las tabernas '
                    'de Graça y una ginjinha de trago. Para fado, evita los '
                    'restaurantes con espectáculo y busca casas pequeñas de Alfama '
                    'con reserva.',
                ],
            },
        ],
        'faq': [
            ('¿Cuántos días bastan para Lisboa?',
             '3 días para lo esencial y 4 si incluyes Sintra con calma. Más días '
             'se combinan bien con Porto o el Alentejo.'),
            ('¿Lisboa o Porto primero?',
             'Lisboa tiene más oferta de transporte y alojamiento; Porto es más '
             'compacta y gastronómica. Ambas en un viaje de 7–10 días es el '
             'clásico que funciona.'),
            ('¿Valen la pena los miradouros?',
             'Sí, y son gratis. Los mejores al atardecer: Santa Luzia, Portas do '
             'Sol y Senhora do Monte. Llega 40 minutos antes para conseguir sitio.'),
        ],
        'related': ('que-hacer-en-tokio', 'que-ver-en-berlin'),
        'example_trip_slug': None,
    },
    {
        'slug': 'que-ver-en-berlin',
        'cover': 'img/covers/berlin.svg',
        'meta_title': 'Qué ver en Berlín: guía por barrios y presupuesto | PokeTrip',
        'meta_description': (
            'Berlín en 3–4 días: historia, barrios, vida nocturna y cuánto '
            'cuesta de verdad. Itinerario editable gratis en PokeTrip.'
        ),
        'h1': 'Qué ver en Berlín: de la memoria histórica al techno sin perderse',
        'kicker': 'Guía de destino · Alemania',
        'destination': 'Berlín, Alemania',
        'intro': [
            'Berlín es una ciudad que se estudia caminando: su siglo XX está '
            'etiquetado en la calle (el Muro, la franja de la muerte, la '
            'Alexanderplatz de la RDA) conviviendo con barrios alternativos, arte '
            'urbano y la mejor escena electrónica del mundo. Y para una capital '
            'europea, sorprendentemente asequible.',
            'Te preparamos 3–4 días: qué memoria ver, qué barrios recorrer y '
            'cuánto dinero llevar para comer y moverte sin pensar demasiado.',
        ],
        'sections': [
            {
                'heading': 'Cuándo viajar',
                'paras': [
                    'Mayo–septiembre para terrazas y parques; diciembre para los '
                    'mercados navideños (de los mejores de Europa). El otoño '
                    'berlinés (septiembre–octubre) ofrece largas tardes de luz y '
                    'ciudad barata.',
                ],
            },
            {
                'heading': 'Qué ver',
                'paras': [
                    'Berlín se mide en capas históricas. Orden recomendado por '
                    'zonas:',
                ],
                'bullets': [
                    'Puerta de Brandeburgo y Reichstag: sube a la cúpula del '
                    'Parlamento (gratis, con reserva online con días de '
                    'antelación).',
                    'East Side Gallery y Memorial del Muro: los tramos que quedan '
                    'y el contexto que los explica.',
                    'Isla de los Museos: Pergamo y Neue Nationalgalerie; reserva '
                    'mañana y tarde por separado.',
                    'Alexanderplatz y el Fernsehturm: la vista clásica de la '
                    'ciudad desde sus 200 metros.',
                    'Kreuzberg y Prenzlauer Berg: grafitis, cafés de '
                    'especialidad y vida de barrio.',
                    'Vida nocturna: Berghain es leyenda; para empezar, Bar 25 o '
                    'Watergate a orillas del Spree.',
                ],
            },
            {
                'heading': 'Transporte',
                'paras': [
                    'El BVG (U-Bahn, S-Bahn, tranvía y bus) es impecable y las '
                    'tarifas son por zona: el pase diario (Tageskarte) sale a '
                    'cuenta a partir de dos o tres trayectos. Del aeropuerto BER '
                    'al centro en 40 minutos con FEX o RB. Es la ciudad más '
                    'amigable con la bici de Alemania: carril bici por todas '
                    'partes.',
                ],
            },
            {
                'heading': 'Presupuesto orientativo por día',
                'paras': [],
                'budget_rows': [
                    ('Alojamiento (hostal u hotel 3 estrellas)', '40–95 €'),
                    ('Comida (currywurst, döner y mercados)', '18–35 €'),
                    ('Transporte BVG', '6–10 €'),
                    ('Entradas y museos', '8–20 €'),
                ],
                'budget_note': (
                    'Berlín es de las capitales más asequibles del oeste: con '
                    '80–120 € al día viajas holgado, con margen para la noche.'
                ),
            },
            {
                'heading': 'Consejos berlineses',
                'paras': [
                    'Los domingos cierran casi todo menos cafés y gasolineras '
                    '(los museos siguen abiertos). La cultura del Späti (tienda '
                    '24 h con cerveza a 2 €) es patrimonio local. Y en la Isla de '
                    'los Museos, el Museumsinsel-Pass combinado amortiza a partir '
                    'de dos o tres museos.',
                ],
            },
        ],
        'faq': [
            ('¿Cuántos días necesito para Berlín?',
             '3 días para lo esencial y 4 para añadir Potsdam (los palacios '
             'prusianos, a 40 minutos en tren).'),
            ('¿Berlín es caro?',
             'No: para una capital europea es sorprendentemente asequible. Comer '
             'y moverte cuesta la mitad que en París o Londres.'),
            ('¿Hace falta reserva para el Reichstag?',
             'Sí: es gratis, pero la cúpula tiene plazas limitadas. Reserva en la '
             'web del Bundestag con una o dos semanas de antelación.'),
        ],
        'related': ('que-ver-en-lisboa', 'road-trip-escocia'),
        'example_trip_slug': None,
    },
    {
        'slug': 'road-trip-escocia',
        'cover': 'img/covers/escocia.svg',
        'meta_title': 'Road trip por Escocia: ruta, consejos y presupuesto | PokeTrip',
        'meta_description': (
            'Ruta de coche por Escocia: Edimburgo, Glen Coe, Isle of Skye y costa '
            'norte. Consejos de conducción y presupuesto. Itinerario gratis.'
        ),
        'h1': 'Road trip por Escocia: la ruta de 8–10 días que no se olvida',
        'kicker': 'Guía de destino · Reino Unido',
        'destination': 'Edimburgo, Reino Unido',
        'intro': [
            'Pocos road trips en Europa tienen la densidad paisajística de '
            'Escocia: en 500 km pasas de la capital medieval a lochs glaciales, '
            'montañas con niebla y la costa norte de fiordos. Se conduce despacio, '
            'llueve de sorpresa y se compensa con whiskys y vistas que parecen '
            'pintadas.',
            'Esta guía te deja montar la vuelta clásica Edimburgo–Highlands–Skye–'
            'costa norte con paradas reales, consejos de carretera y presupuesto '
            'de combustible y alojamiento.',
        ],
        'sections': [
            {
                'heading': 'Cuándo ir (y cuándo no)',
                'paras': [
                    'Mayo–septiembre: días largos y colores vivos. Junio–agosto '
                    'traen los midges (los temidos mosquitos escoceses): con '
                    'viento del mar casi no se notan. Octubre cierra algunas '
                    'guesthouses y los días se acortan; el invierno es solo para '
                    'aventureros (y para cazar auroras si subes al norte).',
                ],
            },
            {
                'heading': 'La ruta clásica',
                'paras': [
                    'En sentido antihorario, para dejar lo mejor al final:',
                ],
                'bullets': [
                    'Edimburgo: castillo, Royal Mile y Arthur’s Seat; dos días '
                    'perfectos para empezar.',
                    'Stirling y las Highlands occidentales: noche junto al Loch '
                    'Lomond y primeras vistas de las montañas.',
                    'Glen Coe y Fort William: el valle más cinematográfico de '
                    'Escocia y los pies del Ben Nevis.',
                    'Isle of Skye: mínimo 3 noches (Fairy Pools, Old Man of '
                    'Storr, Dunvegan). Reserva alojamiento con antelación.',
                    'Costa norte: castillo de Dunrobin, dunas de Morvich y el '
                    'far de Durness, con tramos de carril único y miradores.',
                    'Regreso por Perthshire con parada en Scone Palace y el '
                    'Loch Tay, o por la costa este si te sobra un día.',
                ],
            },
            {
                'heading': 'Conducir por Escocia',
                'paras': [
                    'Se conduce por la izquierda y las carreteras son estrechas: '
                    'en tramos de carril único (single track) usa los passing '
                    'places sin ego. En las Highlands el combustible escasea: '
                    'mantén el tanque por encima de la mitad. El peaje del Forth '
                    'Bridge se paga al cruzar. Y en los Glen el GPS pierde '
                    'señal: lleva mapa offline.',
                ],
            },
            {
                'heading': 'Presupuesto orientativo',
                'paras': [],
                'budget_rows': [
                    ('Coche compacto o 4x4 (por día)', '45–80 €'),
                    ('Combustible (total de la ruta)', '120–180 €'),
                    ('Alojamiento B&B o guesthouse (por noche)', '55–110 €'),
                    ('Comida (supermercado y una cena fuera)', '25–40 €'),
                ],
                'budget_note': (
                    'Para 9 días en pareja, 1.400–1.900 € en total es un rango '
                    'realista con guesthouses decentes y cenas ocasionales.'
                ),
            },
            {
                'heading': 'Qué comer y beber',
                'paras': [
                    'Pescado y marisco de loch, langostinos de la costa oeste, '
                    'cordero highland, haggis al menos una vez (con neeps and '
                    'tatties, sin bromas) y un whisky de Islay de trago. En '
                    'pueblos pequeños, el menú de mediodía del hotel es la comida '
                    'más rica y barata del día.',
                ],
            },
        ],
        'faq': [
            ('¿Cuántos días necesito para la vuelta a Escocia?',
             '8–10 días para hacer la ruta con calma. Con 5–6 días, limítate a '
             'las Highlands occidentales y Skye, sin costa norte.'),
            ('¿Se conduce por la izquierda?',
             'Sí. Practica en un aparcamiento vacío el primer día; los roundabout '
             'son la única dificultad real.'),
            ('¿Cuándo evitar la Isle of Skye?',
             'Nunca por el clima (llueve igual que en toda Escocia). Evita '
             'finales de julio y agosto por los midges y la alta temporada.'),
        ],
        'related': ('que-ver-en-berlin', 'alpes-suizos-que-ver'),
        'example_trip_slug': None,
    },
    {
        'slug': 'alpes-suizos-que-ver',
        'cover': 'img/covers/alpes.svg',
        'meta_title': 'Alpes suizos: qué ver, rutas y presupuesto | PokeTrip',
        'meta_description': (
            'Qué ver en los Alpes suizos: Matterhorn, Jungfrau, Interlaken y '
            'trens panorámicos. Cuánto cuesta de verdad. Itinerario gratis.'
        ),
        'h1': 'Alpes suizos: la guía para ver cumbres sin vaciar la cuenta',
        'kicker': 'Guía de destino · Suiza',
        'destination': 'Ginebra, Suiza',
        'intro': [
            'Los Alpes suizos son la montaña más famosa del mundo y también una '
            'de las cosas más caras por día. La buena noticia: con planificación '
            '(trens panorámicos bien elegidos, una o dos cumbres caras y pueblos '
            'como base) se disfruta sin quemar el presupuesto. La mala: sin '
            'planificar, un solo día de telecabinas puede costar más que una '
            'semana entera de hotel.',
            'Aquí tienes las cumbres que valen la pena, las rutas de senderismo '
            'por temporada y el truco de los passes para que trenes y '
            'funiculares dejen de doler.',
        ],
        'sections': [
            {
                'heading': 'Cuándo ir',
                'paras': [
                    'Junio–septiembre para el senderismo de alta montaña (los '
                    'refugios abren a finales de junio). Diciembre–marzo para '
                    'esquí. Mayo y octubre son temporada de transición: más '
                    'baratos, menos servicios y la meteorología manda.',
                ],
            },
            {
                'heading': 'Qué ver (por zonas)',
                'paras': [
                    'La Suiza alpina se organiza por valles y pueblos base:',
                ],
                'bullets': [
                    'Zermatt y el Matterhorn: el pico más fotogénico del mundo; '
                    'pueblo libre de coches y el tren del Gornergrat para la vista '
                    'clásica.',
                    'Jungfraujoch: la «cima del techo de Europa» a 3.454 m; cara '
                    'pero inesquecible, con el glaciar Aletsch incluido.',
                    'Interlaken y los lagos Thun y Brienz: base para Grindelwald '
                    'First, Mürren y Harder Kulm.',
                    'Lauterbrunnen: el valle de las 72 cascadas; los Miradores de '
                    'Trümmelbach, con las cascadas por dentro, son de otro '
                    'planeta.',
                    'Glacier Express o Bernina Express: trayectos panorámicos '
                    'patrimonio de la humanidad; reserva asientos con semanas.',
                    'Montreux y el Lago Lemán: la Riviera suiza, el castillo de '
                    'Chillon y la estatua de Freddie Mercury junto al lakefront.',
                ],
            },
            {
                'heading': 'Transporte: el pass que sí compensa',
                'paras': [
                    'El Swiss Travel Pass cubre trenes, barcos y muchos '
                    'funiculares (con descuento en cumbres como Jungfraujoch o '
                    'Gornergrat). Compensa a partir de 3–4 días con trayectos '
                    'largos; para quedarse en un solo valle, los billetes '
                    'locales suelen salir mejor. La Half Fare Card (50 % en todo) '
                    'es la opción intermedia si viajas a varias regiones.',
                ],
            },
            {
                'heading': 'Presupuesto orientativo por día',
                'paras': [],
                'budget_rows': [
                    ('Alojamiento (hostal u hotel 3 estrellas)', '70–160 €'),
                    ('Comida (Mercado Coop/Migros y una cena fuera)', '30–60 €'),
                    ('Trenes y funiculares', '20–70 €'),
                    ('Actividades (senderismo gratis, trineos, balnearios)', '0–40 €'),
                ],
                'budget_note': (
                    'Rango realista: 150–250 € al día. El truco: comprar comida '
                    'en Coop y Migros (menús de 12–16 €) y elegir solo una o dos '
                    'cumbres caras en todo el viaje.'
                ),
            },
            {
                'heading': 'Senderismo y meteorología',
                'paras': [
                    'En altura, la meteorología manda: revisa MeteoSwiss la noche '
                    'anterior y sube temprano (las tardes traen tormentas). Los '
                    'senderos numerados del mapa suizo son impecables y hay '
                    'paneles de tiempos a cada cruce. Botas de montaña, bastones '
                    'y capas: incluso en julio, el Aletsch está cerca de 0 °C.',
                ],
            },
        ],
        'faq': [
            ('¿Cuánto dinero necesito para un viaje a Suiza?',
             '150–250 € al día por persona en perfil medio. Recortando '
             'alojamiento y comiendo de supermercado se baja a 110–150 €.'),
            ('¿El Swiss Travel Pass compensa?',
             'Compensa con 3 o más días de trenes largos y funiculares incluidos. '
             'Para un solo valle, mejor billetes sueltos o la Half Fare Card.'),
            ('¿Cuál es el mejor mes para el senderismo de alta montaña?',
             'Julio y septiembre: nevada mínima, refugios abiertos y tormentas '
             'menos frecuentes que en junio.'),
        ],
        'related': ('road-trip-escocia', 'que-hacer-en-tokio'),
        'example_trip_slug': None,
    },
    {
        'slug': 'guia-malasia-tailandia',
        'cover': 'img/covers/tailandia.svg',
        'meta_title': 'Ruta Malasia y Tailandia: guía de 2-3 semanas | PokeTrip',
        'meta_description': (
            'Mochilero por Malasia y Tailandia: Kuala Lumpur, islas, Bangkok y '
            'presupuesto real. Itinerario de ejemplo gratis en PokeTrip.'
        ),
        'h1': 'Malasia y Tailandia en ruta: la guía de 2–3 semanas que sí funciona',
        'kicker': 'Guía de destino · Sudeste Asiático',
        'destination': 'Bangkok, Tailandia',
        'intro': [
            'Pocos corredores en el mundo dan tanto por dinero: en dos semanas '
            'pasas de rascacielos futuristas (Kuala Lumpur) a islas de arena '
            'blanca y de la calima de Bangkok con templos de oro y comida de '
            'calle de 1–2 €. Es el clásico del mochilero que se renueva cada año '
            'por algo: aquí todo es más barato, más cálido y más intenso.',
            'Te dejamos la ruta probada de 15–19 días, cuándo ir a cada costa '
            '(las monzones no coinciden) y cuánto cuesta de verdad.',
        ],
        'sections': [
            {
                'heading': 'Cuándo ir (las monzones no coinciden)',
                'paras': [
                    'Tailandia oriental (Bangkok, islas del golfo, Ko Samui): '
                    'noviembre–agosto es temporada seca. La costa andamanina '
                    '(Krabi al oeste) va de mayo a octubre. Malasia occidental '
                    '(KL, Penang, Langkawi): noviembre–agosto; la costa este '
                    '(Perhentian, Redang) cierra de noviembre a febrero por el '
                    'monzón. Regla de oro: mira el mapa de monzones antes de '
                    'comprar islas.',
                ],
            },
            {
                'heading': 'La ruta de 15–19 días',
                'paras': [
                    'En sentido norte→sur (o al revés, igual de válido):',
                ],
                'bullets': [
                    'Kuala Lumpur: las Petronas, Batu Caves y el food court de '
                    'Jalan Alor; dos días con transporte LRT.',
                    'Cameron Highlands o Penang: té en plantación, o street art y '
                    'comida peranakan; en bus o vuelo corto.',
                    'Perhentian Islands (si viajas de noviembre a agosto): '
                    'snorkel de casa y bungalows sobre el agua; 3 noches.',
                    'Kota Bharu como tránsito a Tailandia (bus o ferry).',
                    'Islas del golfo (Ko Lanta o Ko Samui, según temporada): '
                    '4–5 noches de playa y parques (los Similan abren de '
                    'noviembre a abril).',
                    'Bangkok: Grand Palace, Wat Pho, mercados flotantes y comida '
                    'de calle; tres días finales con masaje y rooftop.',
                ],
            },
            {
                'heading': 'Transporte y apps',
                'paras': [
                    'AirAsia y Thai Vietjet mueven el corredor por 20–60 € por '
                    'trayecto (ojo: el equipaje de cabina se paga aparte). Buses '
                    'nocturnos en clase 2.ª para ahorro extremo. Dentro de '
                    'ciudad, Grab (el Uber local) evita discusiones de taxi; en '
                    'KL el LRT es rapidísimo y barato. En islas, alquiler de '
                    'scooter solo con casco y con experiencia real.',
                ],
            },
            {
                'heading': 'Presupuesto orientativo por día',
                'paras': [],
                'budget_rows': [
                    ('Alojamiento (hostal o bungalow)', '10–35 €'),
                    ('Comida (comida de calle y mercados)', '6–15 €'),
                    ('Transporte interno y buses', '5–20 €'),
                    ('Entradas, snorkel y masajes', '5–25 €'),
                ],
                'budget_note': (
                    'Mochilero: 25–45 € al día. Comfort: 60–90 €. Los vuelos '
                    'internacionales al corredor suelen ser la mayor parte del '
                    'gasto total.'
                ),
            },
            {
                'heading': 'Comida de calle sin miedo',
                'paras': [
                    'La regla de oro: el puesto con más rotación de gente local '
                    'es el más fresco. Pad thai, som tam, biryani halal, roti '
                    'canai y helado de durian (si te atreves). En Malasia hay '
                    'enorme comida india y halal; en Tailandia, pescado y '
                    'marisco. Agua embotellada siempre y hielo solo de '
                    'restaurante.',
                ],
            },
        ],
        'faq': [
            ('¿Cuántos días necesito para Malasia y Tailandia?',
             '15–19 días para la ruta clásica con islas. Con 10 días, elige una '
             'costa de cada país y evita saltos.'),
            ('¿Es seguro viajar solo (especialmente mujeres)?',
             'Es una de las regiones más turísticas y seguras de Asia; el cuidado '
             'habitual (bebidas, taxis de noche, objetos de valor) es todo lo que '
             'requiere.'),
            ('¿Hace falta visado?',
             'Con pasaporte español y la mayoría de pasaportes UE: exención de '
             '30–60 días en ambos países con billete de salida. Comprueba las '
             'normas 3 meses antes por posibles cambios.'),
        ],
        'related': ('que-hacer-en-tokio', 'que-ver-en-lisboa'),
        'example_trip_slug': None,
    },
)

GUIDES_BY_SLUG = {guide['slug']: guide for guide in GUIDES}


def get_guide(slug):
    """Devuelve la guía por slug o None."""
    return GUIDES_BY_SLUG.get(slug)