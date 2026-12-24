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
        'related': ('guia-malasia-tailandia', 'cuanto-cuesta-nueva-york'),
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
        'related': ('que-ver-en-granada', 'que-ver-en-marrakech'),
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
        'related': ('road-trip-escocia', 'que-ver-en-amsterdam', 'que-hacer-en-praga'),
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
        'related': ('que-ver-en-berlin', 'alpes-suizos-que-ver', 'que-ver-en-londres'),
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
        'related': ('road-trip-escocia', 'que-ver-en-paris'),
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
        'related': ('que-hacer-en-tokio', 'que-ver-en-marrakech'),
        'example_trip_slug': None,
    },
    {
        'slug': 'que-ver-en-paris',
        'cover': 'img/covers/paris.svg',
        'meta_title': 'Qué ver en París en 3 días: guía por barrios | PokeTrip',
        'meta_description': (
            'París en 3 días: Louvre con reserva, Montmartre, la Sena y barrios '
            'sin colas. Qué ver, transporte y presupuesto real. Itinerario gratis.'
        ),
        'h1': 'Qué ver en París en 3 días: el Louvre, los barrios y la Sena',
        'kicker': 'Guía de destino · Francia',
        'destination': 'París, Francia',
        'intro': [
            'París impresiona por volumen y se disfruta por barrios: museos '
            'clase mundial, cafés de esquina, orillas del Sena para pasear y '
            'tejados de zinc desde cualquier balcón. Tres días bien repartidos '
            'dan para ver lo esencial sin correr: un museo por día, una orilla '
            'del río por tarde y mucho callejeo entre barrio y barrio.',
            'Esta guía es el plan que le harías a un amigo: qué museos '
            'priorizar (y cuál se salta), en qué orden ver los barrios, cómo '
            'moverte con el metro y cuánto gastar de verdad al día.',
        ],
        'sections': [
            {
                'heading': 'Cuándo viajar',
                'paras': [
                    'Abril–junio y septiembre–octubre: clima agradable y '
                    'terrazas activas. Julio y agosto traen multitudes y calor '
                    'que sube por el asfalto, pero días de luz hasta las 22 h. '
                    'Diciembre huele a mercados navideños y las rebajas de enero '
                    'y julio recompensan a quien compra con paciencia.',
                ],
            },
            {
                'heading': 'Qué ver (y en qué orden)',
                'paras': [
                    'París funciona por barrios conectados por el Sena y el '
                    'metro. Agrupa un museo y un barrio por día:',
                ],
                'bullets': [
                    'Louvre: la pirámide y las alas por separado (Denon, '
                    'Richelieu); reserva franja horaria y no intentes verlo '
                    'todo: tres horas y una ala elegida es la victoria.',
                    'Torre Eiffel: la foto clásica se saca desde el Trocadéro '
                    'al atardecer; subir a la cima se reserva con meses y la '
                    'planta segunda con cola suele bastar.',
                    'Montmartre: Sacré-Cœur, Place du Tertre y callejones a '
                    'primera hora; se baja a pie por la rue des Abbesses.',
                    'Le Marais: la mejor tarde del barrio: falafel de la rue '
                    'des Rosiers, Museo Picasso y tiendas hasta tarde.',
                    'Orsay: el museo más cómodo de París (impresionistas en una '
                    'antigua estación); media mañana basta.',
                    'Orillas del Sena: librerías de los bouquinistes, barco al '
                    'atardecer y picnic en el Champ de Mars con vista a la torre.',
                    'Versalles (excursión): el Galerie des Glaces paga el '
                    'tren en RER C; reserva el palacio y come en el pueblo.',
                ],
            },
            {
                'heading': 'Cómo moverte',
                'paras': [
                    'El metro es denso, rapidísimo y llega a todo: el pase '
                    'Navigo semanal (válido de lunes a domingo, unos 30 €) sale '
                    'más barato que los billetes sencillos si te quedas tres '
                    'días o más. El centro casi se cruza a pie por la orilla del '
                    'río. Y con la cartera delante en las líneas más turísticas: '
                    'los carteristas trabajan en grupo y en fila.',
                ],
            },
            {
                'heading': 'Presupuesto orientativo por día',
                'paras': [],
                'budget_rows': [
                    ('Alojamiento (hostal u hotel 3 estrellas)', '80–170 €'),
                    ('Comida (bistró, crepería y mercado)', '30–60 €'),
                    ('Metro (pase semanal prorrateado)', '5–7 €'),
                    ('Entradas y museos', '15–30 €'),
                ],
                'budget_note': (
                    'Con 130–220 € al día viajas cómodo. El menú del mediodía '
                    '(entrante, plato y café) ronda los 16–24 € y es la comida '
                    'más rica y barata del día; la carafe d’eau (agua '
                    'gratuita) es obligatoria por ley en todos los restaurantes.'
                ),
            },
            {
                'heading': 'Consejos parisienses',
                'paras': [
                    'Reserva online todo museo con franja horaria (Louvre, '
                    'Orsay, Versalles, torre Eiffel): sin reserva pierdes horas '
                    'en fila. Muchos museos públicos son gratis el primer '
                    'domingo de mes (y para menores de 26 de la UE), pero luego '
                    'espera cola larga. Para cenar como local busca bistrot de '
                    'esquina con carta escrita a mano: los sitios con menú '
                    'turístico en cinco idiomas se evitan.',
                ],
            },
        ],
        'faq': [
            ('¿Cuántos días necesito para París?',
             'Tres días dan para lo esencial (Louvre, Eiffel, Montmartre, '
             'Marais y una orilla del Sena). Con 4–5 añade Versalles y Orsay '
             'con calma.'),
            ('¿Louvre u Orsay, cuál primero?',
             'Orsay es más pequeño y se recorre en dos horas: hazlo primero '
             'para coger ritmo. El Louvre exige plan por alas y una mañana '
             'completa.'),
            ('¿París es cara?',
             'El alojamiento y las cenas en zona turística son la factura. '
             'Comiendo de menú del mediodía y panaderías se come de maravilla '
             'con 25–35 € al día.'),
        ],
        'related': ('que-hacer-en-roma', 'que-ver-en-londres'),
        'example_trip_slug': None,
    },
    {
        'slug': 'que-hacer-en-roma',
        'cover': 'img/covers/roma.svg',
        'meta_title': 'Qué hacer en Roma: monumentos y comida | PokeTrip',
        'meta_description': (
            'Roma en 3–4 días: Coliseo con reserva, Vaticano, trattorias de '
            'barrio y agua gratis. Qué ver, moverte y presupuesto. Itinerario.'
        ),
        'h1': 'Qué hacer en Roma: Coliseo, Vaticano y trattorias sin trampas',
        'kicker': 'Guía de destino · Italia',
        'destination': 'Roma, Italia',
        'intro': [
            'Roma es un museo al aire libre donde cada esquina tiene dos mil '
            'años de historia encima y una trattoria debajo. El viaje se '
            'disfruta aceptando una regla: no se ve todo; se elige bien y se '
            'come bien entre medias. Los monumentos se entran con reserva y '
            'las mejores tardes ocurren sin billete.',
            'Te dejamos el plan de 3–4 días: qué monumentos merecen entrada '
            '(y cuáles se ven desde la calle), dónde comer donde comen locales '
            'y cuánto cuesta de verdad.',
        ],
        'sections': [
            {
                'heading': 'Cuándo viajar',
                'paras': [
                    'Marzo–mayo y octubre son los meses perfectos: temperatura '
                    'agradable y luz de postal. Julio y agosto pican (35–38 °C) '
                    'y la ciudad se vacía de romanos que pueden irse a la '
                    'costa. Diciembre es suave y barato. En agosto, evita el '
                    'mediodía en el Coliseo: el asfalto no perdona.',
                ],
            },
            {
                'heading': 'Qué ver (y en qué orden)',
                'paras': [
                    'Roma se agrupa por zonas: una al día con comida larga de '
                    'por medio:',
                ],
                'bullets': [
                    'Coliseo, Foro Romano y Palatino: entrada combinada única; '
                    'reserva online y entra a la primera hora del día.',
                    'Vaticano: museos y Capilla Sixtina a primera hora '
                    '(reserva obligatoria en temporada); la basílica de San '
                    'Pedro se entra gratis y la cúpula (ascensor y después '
                    'escalones) paga el esfuerzo.',
                    'Panteón: entrada pequeña de unos 5 €; visítalo fuera de '
                    'mediodía para evitar el calor humano.',
                    'Piazza Navona y las plazas barrocas: la tarde se vive en '
                    'las fuentes, los helados y las terrazas, no dentro de '
                    'ningún museo.',
                    'Trastevere: al otro lado del Tíber están la cena y el '
                    'aperitivo romanos: callejones, hiedra y trattorias de '
                    'barrio con carta de verdad.',
                    'Castel Sant’Angelo y su puente al atardecer (las '
                    'estatuas y el río dan la vuelta clásica).',
                    'Galería Borghese: escultura y reservas obligatorias; dos '
                    'horas bastan y el parque de al lado es gratis.',
                    'Excursión a Tivoli: la Villa d’Este, con sus fuentes en '
                    'cascada, se ve en medio día en tren o bus.',
                ],
            },
            {
                'heading': 'Cómo moverte',
                'paras': [
                    'El metro solo tiene tres líneas pero cubre lo esencial; el '
                    'centro histórico se hace a pie (con respeto por los '
                    'adoquines y por los scooters). El billete metropolitano '
                    'por tiempo (unos 2 €) vale para bus y tranvía durante '
                    '100 minutos. Y el agua potable sale gratis de los nasoni '
                    '(fuentes de calle) por toda la ciudad: lleva botella y '
                    'rellena.',
                ],
            },
            {
                'heading': 'Presupuesto orientativo por día',
                'paras': [],
                'budget_rows': [
                    ('Alojamiento (hostal u hotel 3 estrellas)', '70–160 €'),
                    ('Comida (pizzaria, trattoria y menú)', '25–50 €'),
                    ('Transporte (billetes por tiempo)', '4–6 €'),
                    ('Entradas (Coliseo, Vaticano, Borghese)', '20–35 €'),
                ],
                'budget_note': (
                    'Con 120–200 € al día comes y entras sin penar. La pasta en '
                    'trattoria familiar ronda los 10–14 € y el supplì frito de '
                    '3–4 € salva cualquier hambre de callejón. Huye de los '
                    'menús con foto frente a los monumentos: misma pasta, '
                    'precio doble.'
                ),
            },
            {
                'heading': 'Consejos romanos',
                'paras': [
                    'El coperto (2–4 € por persona por el cubierto con pan) es '
                    'costumbre, no trampa. El café se bebe y se paga de pie en '
                    'el bar al precio de bar (alrededor de 1 €); sentado en '
                    'terraza se multiplica. La propina no es obligatoria: si te '
                    'trataron bien, redondea. Y reserva la cena en las '
                    'trattorias a las que vaya gente con acento local.',
                ],
            },
        ],
        'faq': [
            ('¿Cuántos días necesito para Roma?',
             'Tres días para el centro histórico (Coliseo, Vaticano, '
             'Trastevere) y cuatro si añades Tivoli o el barrio Prati con '
             'calma.'),
            ('¿Hace falta reserva para el Coliseo y el Vaticano?',
             'Sí, en ambos: las franjas horarias se agotan días antes en '
             'temporada alta. Reserva online y entra a la primera hora.'),
            ('¿Qué se ve gratis en Roma?',
             'Mucho: las plazas barrocas (Navona, Campo de Marzio), el '
             'exterior del Panteón, los barrios (Trastevere, Monti) y las '
             'fuentes de agua gratuita. La mitad de la magia es callejera.'),
        ],
        'related': ('que-ver-en-paris', 'que-hacer-en-estambul'),
        'example_trip_slug': None,
    },
    {
        'slug': 'cuanto-cuesta-nueva-york',
        'cover': 'img/covers/nueva-york.svg',
        'meta_title': 'Cuánto dinero llevar a Nueva York | PokeTrip',
        'meta_description': (
            'Cuánto cuesta Nueva York de verdad: hotel, comida, metro y '
            'entradas. Presupuesto por día, dónde ahorrar y qué se ve gratis. '
            'Itinerario gratis.'
        ),
        'h1': 'Cuánto dinero llevar a Nueva York: el presupuesto real por día',
        'kicker': 'Guía de destino · Estados Unidos',
        'destination': 'Nueva York, EE. UU.',
        'intro': [
            'Nueva York es la ciudad más cara de Estados Unidos y también la '
            'más generosa: el parque más famoso del mundo, puentes para cruzar '
            'a pie, barrios con identidad y comida de todo el planeta a todos '
            'los precios. El viaje sale bien si sabes en qué se va el dinero '
            'y dónde se ahorra sin perder la magia.',
            'Aquí tienes el desglose honesto: hotel, comida, metro y entradas '
            'con rangos reales, dónde ahorrar (y dónde no merece la pena) y '
            'cuánto de la ciudad se ve gratis.',
        ],
        'sections': [
            {
                'heading': 'Cuándo viajar',
                'paras': [
                    'Abril–junio y septiembre–noviembre dan el mejor equilibrio '
                    'de clima y tarifas. Enero y febrero son los meses más '
                    'baratos: frío seco, calles más vacías y museos sin '
                    'multitud. Diciembre se paga en hotel pero regala los '
                    'escaparates y el árbol de Rockefeller: la ciudad más '
                    'bonita del año.',
                ],
            },
            {
                'heading': 'En qué se va el dinero',
                'paras': [],
                'budget_rows': [
                    ('Alojamiento (3 estrellas en Manhattan; fuera baja 30 %)',
                     '180–300 €'),
                    ('Comida (diner, slice y restaurante medio)', '35–70 €'),
                    ('Metro (contactless con tope semanal)', '5–7 €'),
                    ('Entradas (museos, Broadway y miradores)', '20–60 €'),
                ],
                'budget_note': (
                    'Perfil medio: 250–400 € al día por persona. Recortando '
                    '(alojamiento en Long Island City o Brooklyn, slice de '
                    '3–4 $, picnic en Central Park) se baja a 150–220 € sin '
                    'dejar de ver la ciudad: lo caro es dormir, no vivir.'
                ),
            },
            {
                'heading': 'Qué se ve gratis (y muchísimo)',
                'paras': [
                    'La mitad grande de Nueva York no tiene precio:',
                ],
                'bullets': [
                    'Central Park, la High Line y el puente de Brooklyn: cruza '
                    'a pie desde DUMBO al atardecer y tienes la foto del año.',
                    'Ferry de Staten Island: la Estatua de la Libertad gratis '
                    'desde el agua; es el único crucero del puerto que vale la '
                    'pena y cuesta unos 3 $.',
                    'Times Square, Quinta Avenida y los escaparates de '
                    'diciembre: publicidad como arte urbano gratuito.',
                    'Los barrios: DUMBO, Williamsburg, el Harlem del jazz y '
                    'Chinatown no piden entrada y llenan la agenda.',
                ],
            },
            {
                'heading': 'Cómo moverte',
                'paras': [
                    'El metro funciona 24 horas y se paga con contactless '
                    '(tarjeta o móvil) con tope de tarifas semanales: no hace '
                    'falta pase especial. Desde JFK al centro, el AirTrain más '
                    'metro ronda los 10 $. Caminar entre barrios es la mejor '
                    'manera de conocer la ciudad: las distancias parecen '
                    'cortas pero el ritmo neoyorquino es alto.',
                ],
            },
            {
                'heading': 'Consejos que ahorran',
                'paras': [
                    'La propina (15–20 %) se suma al final de la cuenta: '
                    'inclúyela mentalmente en cada comida antes de pedir. '
                    'Reserva miradores y Broadway con antelación: las entradas '
                    'de último día en la taquilla TK existen pero son lotería. '
                    'Y asume el impuesto hotelero (más de un 11 %): la tarifa '
                    'que ves online no es la que pagas al llegar.',
                ],
            },
        ],
        'faq': [
            ('¿Cuánto dinero llevar a Nueva York?',
             '250–400 € al día en perfil medio con hotel en Manhattan. Bajando '
             'a 150–220 € (alojamiento fuera y comida de calle) se disfruta '
             'igual: gran parte de la ciudad es gratis.'),
            ('¿Merece la pena Broadway?',
             'Sí, y se puede abaratar: la taquilla TK del día y las apps '
             'de última hora mueven entradas a 40–70 $. Compra solo en taquilla '
             'oficial o webs reconocidas.'),
            ('¿Se ve la Estatua de la Libertad sin pagar?',
             'Sí: el ferry de Staten Island pasa junto a la isla y la estatua '
             'se ve de cerca y gratis. Ir a la isla lleva horas de cola y '
             'barco: hazlo solo si quieres subir a la corona.'),
        ],
        'related': ('que-hacer-en-tokio', 'que-ver-en-paris'),
        'example_trip_slug': None,
    },
    {
        'slug': 'que-ver-en-marrakech',
        'cover': 'img/covers/marrakech.svg',
        'meta_title': 'Qué ver en Marrakech: zocos y palacios | PokeTrip',
        'meta_description': (
            'Marrakech en 3 días: medina, Jemaa el-Fna, palacios y Atlas. '
            'Cómo regatear, qué reservar y presupuesto real. Itinerario gratis.'
        ),
        'h1': 'Qué ver en Marrakech: medina, zocos y palacios sin perderse',
        'kicker': 'Guía de destino · Marruecos',
        'destination': 'Marrakech, Marruecos',
        'intro': [
            'Marrakech es un asalto amable a los sentidos: el rojo de la '
            'medina al atardecer, el llamamiento a oración sobre los '
            'minaretes, el humo de las parrillas en Jemaa el-Fna y laberintos '
            'de zocos donde perderse es parte del plan. Es intensa, cálida y '
            'sorprendentemente asequible para lo que ofrece.',
            'Esta guía te deja preparar 3 días perfectos: qué ver y reservar, '
            'cómo moverte entre zocos sin acabar en una tienda trampa, cuándo '
            'regatear (y cuánto) y cuánto cuesta de verdad.',
        ],
        'sections': [
            {
                'heading': 'Cuándo viajar',
                'paras': [
                    'Marzo–mayo y octubre–noviembre: clima agradable y luz '
                    'recta sobre las palmeras. Julio y agosto superan los 40 °C '
                    '(la ciudad se vacía al mediodía). En Ramadan los ritmos '
                    'cambian: se come en privado de día y la noche se vuelve '
                    'más intensa; consulta las fechas antes de reservar si te '
                    'afecta.',
                ],
            },
            {
                'heading': 'Qué ver y hacer',
                'paras': [
                    'Marrakech se recorre a pie y por barrios sensoriales:',
                ],
                'bullets': [
                    'Jemaa el-Fna al atardecer: cuentacuentos, músicos y '
                    'puestos de comida; elige los puestos con más rotación de '
                    'gente local y come de pie.',
                    'Zocos de la medina: cuero, especias, lámparas y tapices; '
                    'regatea en todo y pierde 30 minutos a propósito: es el '
                    'plan.',
                    'Palacio de la Bahia y madraza Ben Youssef: los dos '
                    'ejemplos de artesanía marroquí; visita la madraza '
                    'temprano para disfrutarla en silencio.',
                    'Jardín Majorelle y Museo Yves Saint Laurent: entrada con '
                    'reserva online; el azul del jardín es la foto obligatoria.',
                    'Tumbas Saadianas: monumento pequeño y elegante con '
                    'mármoles andaluces del siglo XVII.',
                    'Koutoubia y sus jardines: el minarete que marca la ciudad '
                    'se ve mejor desde los jardines al atardecer.',
                    'Excursión al Valle de Ourika o al Atlas con Aït Ben '
                    'Haddou: un día fuera de la ciudad con montañas y ksour.',
                ],
            },
            {
                'heading': 'Cómo moverte',
                'paras': [
                    'La medina se hace a pie (el GPS se rinde entre zocos: '
                    'pregunta a los locales, suelen acompañarte un tramo). Los '
                    'petits taxis (beige) cubren trayectos cortos por la '
                    'ciudad: pacta el precio antes de subir (20–30 MAD es lo '
                    'habitual). La calèche (coche de caballo) da la vuelta a '
                    'las murallas al atardecer. Para excursiones al Atlas, '
                    'traslado concertado en el riad o taxi grande.',
                ],
            },
            {
                'heading': 'Presupuesto orientativo por día',
                'paras': [],
                'budget_rows': [
                    ('Alojamiento (riad en la medina)', '30–90 €'),
                    ('Comida (puestos de la plaza y menú del riad)', '10–25 €'),
                    ('Taxis, calèche y traslados', '5–15 €'),
                    ('Entradas, hammam y guías', '10–25 €'),
                ],
                'budget_note': (
                    'Con 55–130 € al día vives en un riad con encanto y comes '
                    'de maravilla. Para regatear: empieza por la mitad del '
                    'precio que piden y cierra con té por medio; si el '
                    'vendedor se enfada, lávate las manos: ocho de cada diez '
                    'veces te llaman de vuelta.'
                ),
            },
            {
                'heading': 'Consejos locales',
                'paras': [
                    'Vístete con hombros y rodillas cubiertas, sobre todo '
                    'fuera de las zonas turísticas. El viernes es día de '
                    'cuscús y muchos locales cierran al mediodía. El henna de '
                    'la plaza no es gratis: pacta el precio antes de que te lo '
                    'apliquen. Lleva efectivo pequeño para propinas y hammams '
                    'y, para los monumentos (Bahia, Tumbas Saadianas), un guía '
                    'habilitado de medio día (20–30 €) merecerá la pena.',
                ],
            },
        ],
        'faq': [
            ('¿Cuántos días necesito para Marrakech?',
             'Tres días para la medina y los monumentos, más uno si combinas '
             'con el Atlas o escapes a Essaouira (la costa, a 3 horas).'),
            ('¿Marrakech es segura?',
             'Sí, con el cuidado habitual de ciudad grande: hurtos en '
             'multitudes y vendedores "amables" que luego cobran. El riesgo '
             'real es perderse en los zocos de noche: con la linterna del '
             'móvil basta.'),
            ('¿Hace falta guía?',
             'Para orientarte en la medina no: perderse es la experiencia. '
             'Para los monumentos, un guía habilitado enriquece la visita y '
             'cuesta 20–30 € medio día.'),
        ],
        'related': ('que-ver-en-granada', 'que-ver-en-lisboa'),
        'example_trip_slug': None,
    },
    {
        'slug': 'que-ver-en-amsterdam',
        'cover': 'img/covers/amsterdam.svg',
        'meta_title': 'Qué ver en Ámsterdam en 2 días | PokeTrip',
        'meta_description': (
            'Ámsterdam en 2–3 días: Rijksmuseum, Van Gogh, Anne Frank y '
            'canales. Bici, transporte y presupuesto real. Itinerario gratis.'
        ),
        'h1': 'Qué ver en Ámsterdam en 2 días: canales, museos y barrios con calma',
        'kicker': 'Guía de destino · Países Bajos',
        'destination': 'Ámsterdam, Países Bajos',
        'intro': [
            'Ámsterdam se mide en canales: un anillo del siglo XVII declarado '
            'Patrimonio de la Humanidad, casas estrechas con frontones '
            'inclinados al cielo y una ciudad que funciona en bici y a base de '
            'cafés. Es compacta, plana y tiene museos de clase mundial en '
            'veinte minutos de trayecto.',
            'Te dejamos el plan de 2–3 días: qué museos reservar (y con cuánta '
            'antelación), cómo moverte en bici sin que te la roben y cuánto '
            'dinero llevar.',
        ],
        'sections': [
            {
                'heading': 'Cuándo viajar',
                'paras': [
                    'Mediados de marzo a mayo es la temporada de tulipanes: los '
                    'campos de Keukenhof y la ciudad explotan de color (y de '
                    'precio). Junio–agosto trae días largos y multitudes; '
                    'septiembre–octubre es tranquilo y húmedo. El invierno da '
                    'días cortos pero canales helados (si hace frío de '
                    'verdad) y mucha menos gente.',
                ],
            },
            {
                'heading': 'Qué ver (y en qué orden)',
                'paras': [
                    'Ámsterdam se reserva: los tres grandes museos agotan '
                    'entradas días antes en temporada alta:',
                ],
                'bullets': [
                    'Rijksmuseum: la Ronda de Noche y ocho mil obras del '
                    'genio neerlandés; reserva franja horaria y ve a primera '
                    'hora.',
                    'Van Gogh Museum: la mayor colección del pintor y las '
                    'cartas con su hermano Theo; también con reserva.',
                    'Casa de Ana Frank: la anexión secreta en directo; las '
                    'entradas salen seis semanas antes y vuelan en minutos: '
                    'pon alarma.',
                    'Anillo de canales: UNESCO en barco (una hora de vuelta) o '
                    'en bici por los Herengracht y Keizersgracht.',
                    'Jordaan y de Negen Straatjes: el mejor barrio para '
                    'callejear: boutiques, brown cafés y terrazas junto al '
                    'agua.',
                    'Vondelpark: el salón verde de la ciudad para picnic o '
                    'barca de pedal en estanque.',
                    'Excursión: Zaanse Schans (molinos y queso) o Haarlem '
                    '(Frans Hals y playa a 15 minutos en tren).',
                ],
            },
            {
                'heading': 'Cómo moverte',
                'paras': [
                    'La bici es la ciudad: alquila (12–15 € al día), frena y '
                    'atalla siempre al portabicicletas (nunca a señales) y '
                    'vigila los raíles del tranvía. El centro se cubre a pie y '
                    'en tranvía; de Schiphol a Centraal hay tren cada pocos '
                    'minutos (15 minutos de trayecto). Con OVpay basta la '
                    'tarjeta contactless en bus, tranvía y metro: no hace '
                    'falta pase en papel.',
                ],
            },
            {
                'heading': 'Presupuesto orientativo por día',
                'paras': [],
                'budget_rows': [
                    ('Alojamiento (hotel boutique o guesthouse)', '90–180 €'),
                    ('Comida (mercado, snack y restaurante)', '25–50 €'),
                    ('Bici, tranvía y trenes', '8–15 €'),
                    ('Museos (entradas individuales)', '25–50 €'),
                ],
                'budget_note': (
                    'Con 150–250 € al día viajas cómodo. El mercado Albert Cuyp '
                    '(De Pijp) da comida de calle de todo el mundo por 5–8 €: '
                    'falafel, salsa surinamesa y arenque con cebada.'
                ),
            },
            {
                'heading': 'Consejos locales',
                'paras': [
                    'Los coffee shops son regulados: compra donde te sientas '
                    'cómodo y no los confundas con smart shops, que venden '
                    'otras cosas. El I amsterdam City Pass empaqueta museos y '
                    'crucero y amortiza a partir de tres atracciones. Y con '
                    'respeto: el barrio rojo es un barrio, no un parque '
                    'temático: sin fotos a las personas de las ventanas.',
                ],
            },
        ],
        'faq': [
            ('¿Cuántos días necesito para Ámsterdam?',
             'Dos días para el anillo de canales y los grandes museos; tres '
             'si añades Zaanse Schans o Haarlem con calma.'),
            ('¿Rijksmuseum o Van Gogh Museum?',
             'Ambos y en días distintos: el Rijksmuseum es historia neerlandesa '
             'y el Van Gogh es el hombre y sus cartas. Reserva los dos con '
             'semanas de antelación.'),
            ('¿Ámsterdam es cara?',
             'El alojamiento es la factura: es de las capitales más caras del '
             'noroeste europeo. Comida y transporte se controlan con mercados '
             'y contactless.'),
        ],
        'related': ('que-ver-en-londres', 'que-ver-en-berlin'),
        'example_trip_slug': None,
    },
    {
        'slug': 'que-hacer-en-praga',
        'cover': 'img/covers/praga.svg',
        'meta_title': 'Qué hacer en Praga: castillo y cervezas | PokeTrip',
        'meta_description': (
            'Praga en 3 días: Castillo, Puente de Carlov, cerveza barata y más '
            'allá del centro. Presupuesto real y consejos sin trampas. '
            'Itinerario gratis.'
        ),
        'h1': 'Qué hacer en Praga: castillo, cervezas y la ciudad de las cien torres',
        'kicker': 'Guía de destino · Chequia',
        'destination': 'Praga, Chequia',
        'intro': [
            'Praga es de las pocas capitales europeas que sobrevivió a las dos '
            'guerras mundiales intacta: gótico y barro apilados sobre un río '
            'cruzado por dieciséis estatuas, con un castillo enorme en la '
            'colina y una cultura cervecera más barata que el agua. Es el '
            'city break clásico que nunca falla.',
            'Te dejamos el plan de 3 días: qué ver más allá de la plaza '
            'postaleada, cuándo cruzar el Puente de Carlov (al alba o a '
            'medianoche) y cuánto cuesta de verdad.',
        ],
        'sections': [
            {
                'heading': 'Cuándo viajar',
                'paras': [
                    'Mayo–septiembre para días largos y jardines en flor. '
                    'Diciembre trae uno de los mejores mercados navideños de '
                    'Europa (Plaza de la Ciudad Vieja y Plaza Old Town). '
                    'Julio y agosto llenan los rincones más fotogénicos; '
                    'primavera y otoño son baratos, húmedos y bonitos.',
                ],
            },
            {
                'heading': 'Qué ver (y en qué orden)',
                'paras': [
                    'Praga se camina subiendo y bajando; agrupa por zonas:',
                ],
                'bullets': [
                    'Castillo de Praga: el mayor complejo de castillos del '
                    'mundo; los jardines se pasean gratis, la basílica de '
                    'San Jorge y el Callejón de Oro llevan entrada '
                    'combinada: ve a la apertura.',
                    'Puente de Carlov: cruízalo a las 7 de la mañana o a '
                    'medianoche y tendrás el puente (casi) para ti; las '
                    'estatuas y el río al amanecer son la foto del viaje.',
                    'Plaza de la Ciudad Vieja y el reloj astronómico: la '
                    'procesión de los apóstoles a cada hora atrae gentío; '
                    'mejor sube a la torre y visita la iglesia vecina.',
                    'Josefov: el barrio judío con el cementerio más antiguo '
                    'conservado de Europa; visita conmovedora y bien '
                    'señalizada.',
                    'Vyšehrad: el "segundo castillo" con las mejores vistas '
                    'del río y muchísima menos gente: el plan local.',
                    'Letná: jardines de cerveza con vista panorámica de la '
                    'ciudad; el atardecer aquí es gratis y mejor que cualquier '
                    'torre.',
                    'Excursión a Kutná Hora: la capilla de los huesos '
                    '(San Juan de Nepomuk) y la catedral gótica, a una hora '
                    'en tren.',
                ],
            },
            {
                'heading': 'Cómo moverte',
                'paras': [
                    'El metro es rapidísimo, limpio y barato: los billetes de '
                    '30 y 90 minutos cuestan poco más de 1 €. El tranvía 22 '
                    'hace de tour de la ciudad entero. El centro histórico es '
                    'plano y se camina; el sube al castillo: calzado cómodo y '
                    'respeto por las cuestas empedradas.',
                ],
            },
            {
                'heading': 'Presupuesto orientativo por día',
                'paras': [],
                'budget_rows': [
                    ('Alojamiento (hotel 3 estrellas o apartamento)', '45–100 €'),
                    ('Comida (con cerveza incluida)', '20–40 €'),
                    ('Transporte (billetes por tiempo)', '3–6 €'),
                    ('Entradas y torres', '10–20 €'),
                ],
                'budget_note': (
                    'Con 80–150 € al día comes y bebes como local. Una pinta '
                    'de cerveza checa empieza en 1,5 € y el menú de mediodía '
                    '(sopa y plato) ronda los 8–12 €.'
                ),
            },
            {
                'heading': 'Consejos locales',
                'paras': [
                    'Paga en coronas checas (CZK), no en euros: los cambios '
                    'de la zona turística dan tipos terribles (o ninguno). Huye '
                    'de los restaurantes con camareros que te sacan del menú y '
                    'carteles con foto: aléjate cinco minutos y los precios '
                    'bajan a la mitad. '
                    'Propina del 10 % si el servicio fue correcto. El agua del '
                    'grifo es segura.',
                ],
            },
        ],
        'faq': [
            ('¿Cuántos días necesito para Praga?',
             'Tres para lo esencial (castillo, puente, Josefov y Letná) y '
             'cuatro si añades Kutná Hora con calma.'),
            ('¿Praga es barata?',
             'Respecto a Europa occidental, sí: es de las capitales con mejor '
             'relación calidad-precio. La plaza más fotogénica tiene precios '
             'inflados: camina cinco minutos y llegas a la Praga real.'),
            ('¿Se habla inglés?',
             'Sí, en todo lo turístico y hostelero. Cinco palabras en checo '
             '(dobrý den, děkuji) ganan sonrisas en todas partes.'),
        ],
        'related': ('que-ver-en-berlin', 'que-hacer-en-roma'),
        'example_trip_slug': None,
    },
    {
        'slug': 'que-ver-en-londres',
        'cover': 'img/covers/londres.svg',
        'meta_title': 'Qué ver en Londres: gratis y de pago | PokeTrip',
        'meta_description': (
            'Londres en 3–4 días: museos gratis, mercados, parques y qué '
            'merece la pena pagar. Transporte y presupuesto real. Itinerario.'
        ),
        'h1': 'Qué ver en Londres: lo gratis que sorprende y lo que vale la pena pagar',
        'kicker': 'Guía de destino · Reino Unido',
        'destination': 'Londres, Reino Unido',
        'intro': [
            'Londres es una ciudad cara con un truco único: sus mejores '
            'tesoros son gratis. El British Museum, la National Gallery, la '
            'Tate Modern: colecciones de clase mundial sin pagar entrada. La '
            'clave está en saber por qué se paga (la Torre, la Abbey, un '
            'musical del West End) y qué se ve sin coste.',
            'Te dejamos el plan de 3–4 días: la lista gratuita que llena '
            'tardes enteras, lo que merece la pena pagar, cómo moverte con '
            'contactless y cuánto llevar.',
        ],
        'sections': [
            {
                'heading': 'Cuándo viajar',
                'paras': [
                    'Mayo–septiembre para días largos (en junio oscurece a las '
                    '21:30). Octubre da luz dorada en los parques; el invierno '
                    'es oscuro pero enciende luces y mercados navideños. Abril '
                    'es temporada media: más barato y clima aguantable.',
                ],
            },
            {
                'heading': 'Lo gratis que llena la agenda',
                'paras': [
                    'No hace falta entrada para:',
                ],
                'bullets': [
                    'British Museum (la piedra de Roseta), National Gallery '
                    '(los girasoles) y Tate Modern: colecciones permanentes '
                    'gratuitas.',
                    'Sky Garden: las mejores vistas gratis de la ciudad; '
                    'reserva con semanas (gratuito pero agotado).',
                    'South Bank a pie de Westminster a Tower Bridge: arte '
                    'urbano, la London Eye de fondo y la mejor tarde del '
                    'río.',
                    'Parques: Hyde, Regent’s Park y Green Park: los pulmones '
                    'de la ciudad, gratis e impecables.',
                    'Mercados: Borough (paraíso foodie), Portobello Road '
                    '(antigüedades y color) y Camden (punk y souvenirs).',
                    'Cambio de guardia en Buckingham: gratis a diario en '
                    'verano; llega una hora antes para conseguir sitio.',
                ],
            },
            {
                'heading': 'Lo que merece la pena pagar',
                'paras': [
                    'No todo es gratis, y esto es lo que sí compensa:',
                ],
                'bullets': [
                    'Torre de Londres: las joyas de la corona y los '
                    'Yeoman Warders; historia y drama en la misma entrada.',
                    'Westminster Abbey: coronaciones desde 1066 y el rincón '
                    'de los poetas.',
                    'West End: el mejor teatro musical del mundo; las '
                    'entradas del día en la taquilla TK de Leicester Square '
                    'o en las apps oficiales.',
                    'Greenwich: el meridiano primario, el Cutty Sark y las '
                    'mejores vistas de la ciudad cruzando el Támesis en '
                    'barcaza.',
                ],
            },
            {
                'heading': 'Cómo moverte',
                'paras': [
                    'El Underground es el metro más antiguo del mundo y sigue '
                    'siendo de los mejores: paga con contactless (tarjeta o '
                    'móvil) al mismo precio que el Oyster y con tope semanal. '
                    'El bus es más barato en trayectos cortos y muestra la '
                    'ciudad por la ventana. Bicis públicas de '
                    'alquiler para trayectos cortos del centro.',
                ],
            },
            {
                'heading': 'Presupuesto orientativo por día',
                'paras': [],
                'budget_rows': [
                    ('Alojamiento (3 estrellas o habitación privada)', '90–180 €'),
                    ('Comida (mercados, pie & mash y takeaway)', '25–50 €'),
                    ('Transporte (zonas 1-2, contactless)', '8–15 €'),
                    ('Entradas (las que valen la pena)', '15–40 €'),
                ],
                'budget_note': (
                    'Con 140–230 € al día se ve Londres bien. Un sándwich del '
                    'Marks & Spencer (unos 5 £) salva cualquier tarde y las '
                    'raciones de Borough Market están para compartir.'
                ),
            },
            {
                'heading': 'Consejos locales',
                'paras': [
                    'El agua del grifo es gratis en restaurantes (pide '
                    'tap water). Casi todos los museos son gratuitos, pero las '
                    'exposiciones temporales se pagan. Reserva Hamilton y el '
                    'Sky Garden con meses. Y lleva siempre una chaqueta '
                    'ligera: el clima cambia cuatro veces al día, literal.',
                ],
            },
        ],
        'faq': [
            ('¿Cuántos días necesito para Londres?',
             'Tres para el centro gratuito y un monumento de pago; cuatro si '
             'añades Greenwich o un musical del West End con calma.'),
            ('¿Londres o París para un primer city break?',
             'Depende: Londres regala más museos gratis, más espacio y se '
             'habla inglés; París es más compacta, romántica y se come mejor '
             'por menos. Ambas son primeras opciones excelentes.'),
            ('¿Oyster o contactless?',
             'Las tarifas son idénticas: usa contactless (tarjeta o móvil) y '
             'olvídate del papeleo. El tope semanal aplica igual.'),
        ],
        'related': ('que-ver-en-paris', 'road-trip-escocia', 'que-ver-en-amsterdam'),
        'example_trip_slug': None,
    },
    {
        'slug': 'que-ver-en-granada',
        'cover': 'img/covers/granada.svg',
        'meta_title': 'Qué ver en Granada: Alhambra y tapas | PokeTrip',
        'meta_description': (
            'Granada en 2–3 días: Alhambra con entrada reservada, Albaicín al '
            'atardecer, Sacromonte y tapas gratis. Presupuesto y consejos.'
        ),
        'h1': 'Qué ver en Granada: la Alhambra, el Albaicín y el tapeo sin fallo',
        'kicker': 'Guía de destino · España',
        'destination': 'Granada, España',
        'intro': [
            'Pocas ciudades españolas concentran tanto en tan poco: la '
            'Alhambra (el último reino nazarí, Patrimonio de la Humanidad), el '
            'Albaicín (el barrio morisco con la mejor puesta de sol de '
            'España), el flamenco de cuevas del Sacromonte y una tradición de '
            'tapeo que se extingue: aquí, cada bebida trae su tapa gratis.',
            'Te dejamos el plan de 2–3 días: cómo reservar la Alhambra (el '
            'único error imperdonable es no hacerlo), cuándo subir a los '
            'miradores y dónde tapear como local.',
        ],
        'sections': [
            {
                'heading': 'Cuándo viajar',
                'paras': [
                    'Marzo–mayo y septiembre–noviembre: temperatura perfecta '
                    'para caminar entre Alhambra y Albaicín. Agosto es '
                    'caluroso (35 °C) pero las noches viven; el invierno es '
                    'suave y la Sierra Nevada, a un paso, suma nieve si te '
                    'apetece un día de esquí.',
                ],
            },
            {
                'heading': 'Qué ver (y en qué orden)',
                'paras': [
                    'Granada es pequeña y con cuestas; agrúpala por zonas y '
                    'guárdate fuerzas para la Alhambra:',
                ],
                'bullets': [
                    'Alhambra: palacios Nazaríes (entrada con franja horaria '
                    'estricta), Generalife y alcazaba con entrada combinada; '
                    'reserva de 1–2 meses para findes y verano.',
                    'Mirador de San Miguel y San Nicolás: la puesta de sol '
                    'con la Alhambra contra la Sierra Nevada es la foto del '
                    'viaje y es gratis.',
                    'Albaicín: el barrio morisco de callejas blancas; '
                    'piérdete a propósito y termina en alguna terraza del '
                    'camino.',
                    'Sacromonte: el barrio de las cuevas y los espectáculos '
                    'auténticos de flamenco zambra; reserva con antelación '
                    'en las peñas.',
                    'Real Capilla: donde yacen los Reyes Católicos, junto a '
                    'la Catedral renacentista.',
                ],
            },
            {
                'heading': 'Cómo moverte',
                'paras': [
                    'El centro es llano y se camina; el Albaicín se sube: '
                    'calzado con suela (la calzada empedrada resbala). La '
                    'guagua C30 sube del centro a la Alhambra por unos '
                    'pocos euros y el taxi es barato para volver si las '
                    'piernas ya han dado mucho.',
                ],
            },
            {
                'heading': 'Presupuesto orientativo por día',
                'paras': [],
                'budget_rows': [
                    ('Alojamiento (hotel centro o casa rural)', '50–110 €'),
                    ('Comida (tapeo y menú del día)', '20–40 €'),
                    ('Transporte (guaguas y taxis)', '3–8 €'),
                    ('Alhambra (entrada combinada)', '15–20 €'),
                ],
                'budget_note': (
                    'Con 90–160 € al día se viaja de sobra. Las tapas son '
                    'gratis con la bebida (la última capital con esta '
                    'tradición) y el menú del mediodía ronda los 12–15 € con '
                    'bebido incluido.'
                ),
            },
            {
                'heading': 'Consejos locales',
                'paras': [
                    'La Alhambra sin entrada Nazarí reservada es el único '
                    'error imperdonable del viaje: se agota con semanas de '
                    'antelación. La tapa viene con la bebida, no como plato: '
                    'pide y el sistema de tapeo las va trayendo. Las cocinas '
                    'cierran de 16 a 21 h: come temprano o tapea de noche. Y '
                    'de vuelta del Albaicín, baja por calle iluminada o '
                    'coge taxi: las callejas son oscuras.',
                ],
            },
        ],
        'faq': [
            ('¿Cuántos días necesito para Granada?',
             'Dos para la Alhambra y el Albaicín; tres si añades Sacromonte, '
             'la Real Capilla y una escapada a la Sierra Nevada o al '
             'Alpujarras.'),
            ('¿Cuándo hay que reservar la Alhambra?',
             'De 1–2 meses para findes, verano y Semana Santa; entre semana '
             'en temporada baja a veces hay para la misma semana. Sin '
             'franja Nazarí, mejor no ir.'),
            ('¿Dónde tapear sin caer en trampas?',
             'En el barrio Realejo (calle Pavaneras y entorno) y calles '
             'donde veas mesa de locales; evita la plaza más fotogénica con '
             'fotos de paella: el tapeo granadino es de barrita, no de arroz '
             'de playa.'),
        ],
        'related': ('que-ver-en-lisboa', 'que-ver-en-marrakech'),
        'example_trip_slug': None,
    },
    {
        'slug': 'que-hacer-en-estambul',
        'cover': 'img/covers/estambul.svg',
        'meta_title': 'Qué hacer en Estambul: mezquitas y Bósforo | PokeTrip',
        'meta_description': (
            'Estambul en 3 días: Santa Sofía, Gran Bazar, Bósforo en ferry y '
            'barrio asiático. Qué ver, transporte y presupuesto real. '
            'Itinerario gratis.'
        ),
        'h1': 'Qué hacer en Estambul: dos continentes, mil historias',
        'kicker': 'Guía de destino · Turquía',
        'destination': 'Estambul, Turquía',
        'intro': [
            'Estambul es la única ciudad que parte en dos continentes: capas '
            'romanas, bizantinas y otomanas apiladas, el llamamiento a '
            'oración rebotando en mil minaretes, ferris cruzando el Bósforo '
            'cada media hora y la mejor comida de Oriente Medio a precio de '
            'calle.',
            'Te dejamos el plan de 3 días: qué monumentos entrar (y cuáles se '
            'ven desde fuera), cómo cruzar al barrio asiático en ferry (el '
            'mejor crucero de la ciudad) y cuánto llevar.',
        ],
        'sections': [
            {
                'heading': 'Cuándo viajar',
                'paras': [
                    'Abril–junio y septiembre–noviembre: temperatura '
                    'agradable y luz suave sobre las cúpulas. Julio–agosto es '
                    'caluroso y concurrido (el Bósforo al atardecer es '
                    'tráfico); el invierno es gris, barato y auténtico: menos '
                    'turistas y el mismo llamamiento a oración.',
                ],
            },
            {
                'heading': 'Qué ver (y en qué orden)',
                'paras': [
                    'Estambul se visita por zonas separadas por el Cuerno de '
                    'Oro y el Bósforo:',
                ],
                'bullets': [
                    'Santa Sofía: mil años de historia entre iglesia y '
                    'mezquita; la entrada de visitante se paga y se visita '
                    'solo fuera de las horas de rezo (cinco al día, cerca '
                    'de una hora).',
                    'Mezquita Azul: frente a Santa Sofía; mismas reglas: sin '
                    'entrada en hora de rezo y pañuelo para cubrirse el '
                    'cabello (se prestan).',
                    'Palacio de Topkapı: la residencia de los sultanes con '
                    'el harén (entrada aparte que compensa) y fachada al '
                    'Bósforo; ve temprano.',
                    'Gran Bazar: cuatro mil tiendas y sesenta calles; entra '
                    'a perder, regatea en todo (empieza al 60 % del precio '
                    'que piden) y sal sin comprar: la experiencia es la '
                    'visita.',
                    'Cisterna Basílica: el palacio subterráneo con cabezas '
                    'de Medusa; la parada fresca y extraña de cualquier '
                    'tarde de calor.',
                    'Bósforo en ferry urbano: el crucero más barato del '
                    'mundo: las líneas que unen Eminönü con Kadıköy cruzan '
                    'el estrecho entre palacios y gaviotas por precio de '
                    'tranvía.',
                    'Galata, Karaköy y Kadıköy: cafés de azoteas en Galata '
                    '(la torre es cara y hace cola), café de especialidad en '
                    'Karaköy y el Estambul local de mercados y brunch en el '
                    'barrio asiático.',
                ],
            },
            {
                'heading': 'Cómo moverte',
                'paras': [
                    'Todo se paga con la Istanbulkart: toca al subir en '
                    'metro, tranvía, ferry y bus (los trayectos cuestan '
                    'centavos de euro). El Bósforo se cruza en ferry, no en '
                    'taxi: el tráfico es legendario y el ferry es la vista. '
                    'Las cuestas son famosas: calzado con suela y paciencia '
                    'para las escaleras.',
                ],
            },
            {
                'heading': 'Presupuesto orientativo por día',
                'paras': [],
                'budget_rows': [
                    ('Alojamiento (boutique en Sultanahmet o Karaköy)', '40–100 €'),
                    ('Comida (lokanta, pide y dulces)', '12–30 €'),
                    ('Transporte (Istanbulkart)', '2–5 €'),
                    ('Entradas (Santa Sofía, Topkapı, Cisterna)', '15–35 €'),
                ],
                'budget_note': (
                    'Con 60–130 € al día se vive de sobra. Las lokantas '
                    '(restaurantes caseros con charolas de meze) son donde '
                    'comen los locales: 8–15 € por comida completa.'
                ),
            },
            {
                'heading': 'Consejos locales',
                'paras': [
                    'Las horas de rezo cierran las mezquitas (y algunos '
                    'monumentos) cerca de una hora: planifica las visitas '
                    'en torno a ellas. El '
                    'viernes es otro día: la ciudad se pausa y muchas tiendas '
                    'cierran por la tarde. Regatea en el bazar, no en tiendas '
                    'de precio fijo. Los '
                    'vendedores "amables" que te invitan a un bar por "una '
                    'cerveza" son el timo clásico: la cuenta llega con '
                    'sorpresa. Lleva efectivo pequeño.',
                ],
            },
        ],
        'faq': [
            ('¿Cuántos días necesito para Estambul?',
             'Tres para la península histórica y el Bósforo; cuatro si '
             'añades Kadıköy y el barrio asiático con calma.'),
            ('¿Estambul es segura?',
             'Sí, con el cuidado habitual de ciudad grande: el riesgo real '
             'son los timos (no la violencia). Vigila a los '
             'vendedores de bars "amables", a los cambios sin tipo '
             'escrito y a los taxis sin taxímetro (usa apps tipo BiTaksi).'),
            ('¿Hace falta reservar algo?',
             'Las entradas de Santa Sofía, Topkapı y la Cisterna se compran '
             'en el sitio. Lo único que conviene reservar con antelación es '
             'el alojamiento en temporada alta.'),
        ],
        'related': ('que-hacer-en-roma', 'que-ver-en-marrakech'),
        'example_trip_slug': None,
    },
)

GUIDES_BY_SLUG = {guide['slug']: guide for guide in GUIDES}


def get_guide(slug):
    """Devuelve la guía por slug o None."""
    return GUIDES_BY_SLUG.get(slug)