"""
Clasifica un congreso en las líneas prioritarias ULima a partir de su campo de temáticas.

Cada temática se busca palabra por palabra en DESCRIPTORES, el vocabulario de cada sublínea.
Una temática puede tocar varias sublíneas ("ia en salud" → 3.3 y 6.1). Una temática que no
aparece en el vocabulario no cuenta y se informa al generar los datos: es preferible una
temática sin clasificar, que se ve y se corrige, a una línea equivocada que nadie nota.

Para ampliar el vocabulario basta agregar frases a DESCRIPTORES, sin preocuparse por tildes,
mayúsculas, plurales, género ni conectores: "Gestión de los Riesgos" y "gestión del riesgo" son
la misma frase. Si una frase está contenida en otra más larga, gana la larga ("gestión del riesgo
de desastres" es 8.4, no 2.4). Las palabras sueltas deben ser inequívocas; una palabra genérica
("gestión", "seguridad", "sistemas") solo se incluye dentro de una frase.
"""
import re
import unicodedata
from collections import Counter

from taxonomia_ulima import SUBLINEAS, validar_codigos

DESCRIPTORES = {
    # 1 Gobernanza, integridad, justicia y seguridad
    "1.1": ["gestión pública", "administración pública", "sector público", "servicios públicos",
            "políticas públicas", "evaluación de políticas", "análisis de políticas", "calidad regulatoria",
            "mejora regulatoria", "modernización del estado", "reforma del estado", "gobierno digital",
            "gobierno electrónico", "e-government", "gobierno abierto", "gobierno basado en datos",
            "voto electrónico", "democracia", "participación ciudadana", "gobernanza pública",
            "instituciones públicas", "descentralización", "gobiernos locales", "gobiernos regionales",
            "gestión municipal", "aplicaciones en gobierno", "ciencia política"],
    "1.2": ["integridad pública", "integridad institucional", "ética pública", "anticorrupción", "corrupción",
            "control gubernamental", "control interno", "fiscalización", "auditoría gubernamental",
            "auditoría pública", "rendición de cuentas", "transparencia", "contrataciones públicas",
            "contratación pública", "compras públicas", "conflicto de intereses", "contraloría", "probidad",
            "acceso a la información pública"],
    "1.3": ["justicia digital", "justicia accesible", "justicia restaurativa", "acceso a la justicia",
            "administración de justicia", "sistema de justicia", "sistema judicial", "poder judicial",
            "derecho procesal", "derecho penal", "derecho constitucional", "derecho administrativo",
            "derecho civil", "derecho laboral", "derecho internacional", "derecho digital",
            "derecho y tecnología", "derechos humanos", "propiedad intelectual", "legaltech", "tribunales",
            "jurisprudencia", "arbitraje", "resolución de conflictos", "ciencias jurídicas", "marco legal",
            "marco jurídico", "aspectos legales", "aspectos jurídicos"],
    "1.4": ["seguridad ciudadana", "seguridad pública", "seguridad nacional", "crimen organizado",
            "delincuencia", "delitos", "delitos informáticos", "criminología", "criminalidad", "cibercrimen",
            "ciberdelito", "ciberdelincuencia", "crímenes digitales", "crimen digital", "fraude", "terrorismo",
            "narcotráfico", "extorsión", "trata de personas", "lavado de activos", "lavado de dinero",
            "forense digital", "forensia digital", "informática forense", "análisis forense",
            "inteligencia criminal", "inteligencia estratégica", "inteligencia policial", "policía",
            "defensa nacional", "sistema penitenciario", "prevención del delito", "criminal", "crimebots"],

    # 2 Economía, finanzas, mercados y regulación
    "2.1": ["política económica", "política fiscal", "política monetaria", "política tributaria",
            "tributación", "impuestos", "sistema tributario", "derecho tributario", "formalización",
            "informalidad", "economía informal", "macroeconomía", "microeconomía", "econometría",
            "crecimiento económico", "desarrollo económico", "gasto público", "finanzas públicas",
            "presupuesto público", "deuda pública", "mercado laboral", "economía", "ciencias económicas",
            "empleabilidad", "empleo formal", "empleo juvenil", "generación de empleo"],
    "2.2": ["comercio exterior", "comercio internacional", "negocios internacionales",
            "cadenas globales de valor", "cadenas de valor", "exportaciones", "importaciones", "aduanas",
            "tratados de libre comercio", "acuerdos comerciales", "globalización", "mercados internacionales",
            "internacionalización de empresas", "internacionalización empresarial", "integración económica",
            "mercados"],
    "2.3": ["financiamiento", "financiación", "finanzas", "financiero", "inclusión financiera",
            "educación financiera", "intermediación financiera", "mercado de capitales", "fintech",
            "tecnología financiera", "microfinanzas", "microcrédito", "crédito", "inversión", "criptomonedas",
            "activos digitales", "pagos digitales", "remesas", "pensiones", "capital de riesgo",
            "contabilidad", "auditoría financiera", "valoración de empresas", "banca digital", "banca móvil",
            "bancario", "mercados financieros", "monedas digitales", "bancos centrales"],
    "2.4": ["gestión de riesgos", "análisis de riesgos", "evaluación de riesgos", "riesgo financiero",
            "riesgo de crédito", "riesgo operacional", "regulación financiera", "regulación económica",
            "protección al consumidor", "derechos del consumidor", "defensa del consumidor",
            "libre competencia", "competencia económica", "cumplimiento normativo", "compliance",
            "supervisión financiera", "organismos reguladores", "regulación de mercados",
            "regulación bancaria", "regulación sectorial", "regulación de servicios públicos",
            "regulación y competencia", "regulación de la competencia", "marcos regulatorios",
            "cumplimiento regulatorio"],

    # 3 Transformación digital, datos e inteligencia tecnológica
    "3.1": ["inclusión digital", "brecha digital", "alfabetización digital", "alfabetización mediática",
            "cultura digital", "ciudadanía digital", "competencias digitales", "sociedad digital",
            "ética digital", "accesibilidad", "acceso universal", "tecnología asistiva",
            "tecnologías de apoyo", "hci", "interacción humano computador", "interacción persona máquina",
            "interfaces", "interfaces cerebro computador", "bci", "diseño de interacción",
            "experiencia de usuario", "ux", "ui", "usabilidad", "diseño centrado en el usuario",
            "diseño centrado en el humano", "investigación de usuarios", "design thinking",
            "diseño de servicios", "realidad virtual", "realidad aumentada", "realidad mixta",
            "realidad extendida", "metaverso", "vr", "ar", "mr", "xr", "avatares", "humanos virtuales",
            "personajes virtuales", "videojuegos", "juegos", "jugadores", "gamificación", "ludificación",
            "esports", "e-sports", "entretenimiento digital", "animación", "concept art", "motion graphics",
            "modelado 2d", "modelado 3d", "rendering", "gráficos por computadora", "diseño visual",
            "diseño gráfico", "diseño sonoro", "narrativa visual", "narrativa digital", "storytelling",
            "transmedia", "arte digital", "multimedia", "medios digitales", "comunicación",
            "comunicación digital", "procesos comunicativos", "redes sociales", "periodismo",
            "libertad de expresión", "persuasión digital", "relaciones públicas", "humanidades digitales",
            "contenido digital", "creación de contenido", "análisis de contenido", "análisis del discurso",
            "audiencias", "opinión pública", "desinformación", "noticias falsas",
            "interacción persona computador", "interacción humano máquina", "interacción hombre máquina",
            "interacción humano robot", "interacción persona tecnología", "análisis social",
            "análisis de redes", "comunicaciones corporativas"],
    "3.2": ["plataformas digitales", "plataformas y herramientas de km", "interoperabilidad", "integrabilidad",
            "datos abiertos", "open data", "gobierno de datos", "gobernanza de datos", "gestión de datos",
            "gestión de la información", "calidad de datos", "bases de datos", "big data", "datos masivos",
            "almacenamiento de datos", "integración de datos", "sistemas de información",
            "tecnologías de información", "tecnologías de información y comunicación", "tic",
            "transformación digital", "infraestructura tecnológica", "infraestructura digital",
            "computación en la nube", "nube", "cloud computing", "edge computing", "computación en el borde",
            "computación ubicua", "sistemas pervasivos", "ingeniería de software", "software",
            "repositorios de código", "minería y análisis de repositorios de código", "evolución de sistemas",
            "ciencias de la computación", "teoría de la computación", "computación", "cómputo", "informática",
            "sistemas distribuidos", "microservicios", "devops", "aplicaciones web", "aplicaciones móviles",
            "web semántica", "servicios web", "internet de las cosas", "iot", "blockchain",
            "cadena de bloques", "contratos inteligentes", "ecosistemas digitales", "economía de plataformas",
            "economía digital", "sistemas empresariales", "erp",
            "gestión de la información y del conocimiento", "infraestructura de datos",
            "infraestructura de ti", "minería de repositorios", "minería de software", "cloud",
            "smart contracts", "servicios basados en datos", "tecnologías de información y comunicaciones"],
    "3.3": ["inteligencia artificial", "ia", "ai", "aprendizaje automático", "aprendizaje de máquina",
            "machine learning", "aprendizaje profundo", "deep learning", "aprendizaje por refuerzo",
            "redes neuronales", "lenguaje natural", "procesamiento del lenguaje natural",
            "análisis de lenguaje", "nlp", "visión por computadora", "visión por computador",
            "visión computacional", "visión artificial", "reconocimiento de patrones",
            "reconocimiento de imágenes", "reconocimiento de emociones", "procesamiento de imágenes",
            "análisis de imágenes", "modelos generativos", "modelos de lenguaje", "llm", "chatbots", "bots",
            "agentes inteligentes", "agentes artificiales", "agentes conversacionales",
            "modelado basado en agentes", "sistemas multiagente", "sistemas multi agente",
            "sistemas inteligentes", "sistemas de tutorías inteligentes", "sistemas expertos",
            "sistemas basados en conocimiento", "sistemas de apoyo a la decisión", "sistemas de recomendación",
            "representación del conocimiento", "razonamiento automático", "demostración de teoremas",
            "lógica difusa", "sistemas difusos", "sistemas neuro difusos", "soft computing",
            "computación suave", "inteligencia computacional", "computación evolutiva", "algoritmos genéticos",
            "algoritmos", "minería de datos", "ciencia de datos", "analítica de datos",
            "analítica de big data", "analítica de conocimiento", "análisis de datos", "mlops",
            "reproducibilidad de modelos", "robustez de modelos", "robótica", "robots", "sistemas autónomos",
            "vehículos autónomos", "conducción autónoma", "entornos inteligentes",
            "organizaciones inteligentes", "inteligencia ambiental", "sistemas neuromórficos", "xai", "hcai",
            "regulación de la ia", "regulación de la inteligencia artificial", "aprendizaje federado",
            "aprendizaje supervisado", "aprendizaje no supervisado", "aprendizaje semisupervisado",
            "aprendizaje por transferencia", "aprendizaje de representaciones", "aprendizaje estadístico",
            "redes bayesianas", "minería de textos", "minería de procesos", "minería de opiniones",
            "analítica predictiva", "analítica avanzada", "analítica web", "analítica de negocios", "drones",
            "sistemas de soporte a la decisión", "inteligencia de decisiones", "analítica de operaciones"],
    "3.4": ["ciberseguridad", "seguridad informática", "seguridad de la información", "seguridad digital",
            "seguridad en línea", "seguridad de redes", "seguridad ciberfísica", "privacidad",
            "protección de datos", "datos personales", "anonimato", "criptografía", "cifrado",
            "identidad digital", "confianza digital", "detección de intrusos", "detección de amenazas",
            "malware", "ransomware", "phishing", "infraestructuras críticas", "computación cuántica",
            "tecnologías cuánticas", "5g", "6g", "telecomunicaciones", "redes de comunicación",
            "redes de computadores", "redes inalámbricas", "comunicaciones inalámbricas",
            "radiocomunicaciones", "redes móviles", "sistemas embebidos", "electrónica", "microelectrónica",
            "nanoelectrónica", "ingeniería electrónica", "circuitos", "semiconductores", "vlsi", "ulsi",
            "fpga", "hardware", "sensores", "sensado", "mems", "antenas", "microondas",
            "procesamiento de señales", "tolerancia a fallas", "seguridad de software", "seguridad en la nube",
            "seguridad de sistemas", "seguridad de aplicaciones", "ciberataques", "ataques informáticos",
            "ciberamenazas", "análisis de vulnerabilidades", "gestión de vulnerabilidades", "autenticación",
            "control de acceso", "botnets", "comunicaciones", "redes de comunicaciones",
            "protocolos de comunicación", "seguridad en ia", "seguridad en iot", "seguridad impulsada por ia",
            "seguridad como servicio", "secaas", "gestión de identidades", "confidencialidad", "ataques",
            "ingeniería social", "detección de vulnerabilidades", "rf", "radiofrecuencia", "rfics", "mmics",
            "mimo", "beamforming", "electromagnético", "metamateriales", "multiplexores", "amplificadores",
            "dispositivos sintonizables", "componentes pasivos", "arreglos de fase", "señales",
            "integridad de señal", "integridad de potencia", "interconexiones de alta velocidad"],

    # 4 Gestión, innovación y competitividad empresarial
    "4.1": ["administración", "gestión empresarial", "empresa", "empresarial", "negocios", "management",
            "gerencia", "gestión estratégica", "planificación estratégica", "estrategia empresarial",
            "formulación de estrategias", "implementación estratégica", "organizacional", "organizaciones",
            "gestión del conocimiento", "gestión de la información y del conocimiento",
            "creación de conocimiento", "conocimiento tácito", "compartición del conocimiento",
            "transferencia de conocimiento", "gestor de conocimiento", "capital intelectual", "km", "kms",
            "comunidades de práctica", "liderazgo", "gestión del cambio", "recursos humanos", "talento humano",
            "gestión de personas", "gestión del talento", "gestión de equipos", "equipos multiculturales",
            "dinámicas de equipo", "motivación y compromiso", "gestión intercultural", "trabajo remoto",
            "dirección de proyectos", "gestión de proyectos", "ciclo de vida de proyectos",
            "ingeniería de proyectos", "gobierno corporativo", "gobernanza corporativa",
            "responsabilidad social", "ética empresarial", "aprendizaje organizacional",
            "dirección y gestión de proyectos", "dirección e ingeniería de proyectos",
            "resiliencia organizacional"],
    "4.2": ["productividad", "innovación", "gestión de la innovación", "gestión de la tecnología",
            "gestión tecnológica", "transferencia tecnológica", "transferencia de tecnología",
            "investigación y desarrollo", "automatización", "sistemas automatizados", "actuadores",
            "sistemas de control", "teoría de control", "control de procesos", "control automático",
            "control adaptativo", "control robusto", "control óptimo", "control lineal", "control no lineal",
            "control estocástico", "control distribuido", "control tolerante a fallas", "control aeroespacial",
            "control con humano en el bucle", "arquitecturas de control", "sistemas ciberfísicos",
            "sistemas de eventos discretos", "identificación de sistemas", "detección de fallas",
            "diagnóstico de fallas", "mantenimiento predictivo", "manufactura", "impresión 3d", "industria",
            "ingeniería industrial", "ingeniería de producción", "ingeniería de producto",
            "ingeniería de procesos", "gestión de la producción", "sistemas de producción",
            "diseño industrial", "diseño de producto", "mecatrónica", "ingeniería mecánica", "electromecánica",
            "ingeniería química", "ingeniería de materiales", "materiales", "nanotecnología", "aeroespacial",
            "aeronáutica", "gemelos digitales", "optimización de procesos", "mejora de procesos",
            "mejora continua", "lean", "six sigma", "investigación de operaciones", "investigación operativa",
            "optimización combinatoria", "ecosistemas de innovación", "desempeño organizacional",
            "fabricación", "prototipos", "prototipado", "pruebas de concepto", "validación tecnológica"],
    "4.3": ["emprendimiento", "emprendedores", "startups", "mipyme", "mype", "pymes",
            "pequeñas y medianas empresas", "pequeñas empresas", "microempresas", "modelos de negocio",
            "innovación empresarial", "incubadoras", "aceleradoras", "escalamiento", "articulación productiva",
            "clústeres", "encadenamientos productivos", "ecosistema emprendedor", "universidad empresa"],
    "4.4": ["marketing", "mercadotecnia", "publicidad", "comportamiento del consumidor", "consumidor",
            "neuromarketing", "branding", "gestión de marca", "calidad de servicio", "gestión de la calidad",
            "calidad total", "control de calidad", "satisfacción del cliente", "experiencia del cliente",
            "fidelización", "crm", "ventas", "comercio electrónico", "e-commerce", "competitividad",
            "ventaja competitiva", "retail", "estudios de mercado", "investigación de mercados"],
    "4.5": ["cadenas de suministro", "supply chain", "cadena de abastecimiento", "abastecimiento",
            "gestión de operaciones", "infraestructura productiva", "parques industriales",
            "plantas industriales", "gestión de inventarios", "planificación de la producción", "trazabilidad",
            "trazabilidad de carbono", "analítica de operaciones"],

    # 5 Educación, desarrollo humano e inclusión social
    "5.1": ["desigualdad", "inclusión", "inclusión social", "integración social", "exclusión social",
            "vulnerabilidad social", "poblaciones vulnerables", "grupos vulnerables", "grupos marginados",
            "pobreza", "migrantes", "refugiados", "género", "mujeres", "violencia de género", "diversidad",
            "equidad", "discapacidad", "justicia social", "cohesión social", "pueblos indígenas",
            "interculturalidad", "ética y sociedad", "sociedad 6.0", "sociología", "antropología",
            "ciencias sociales", "desarrollo social", "políticas sociales", "innovación social",
            "trabajo social", "ingeniería humanitaria", "migración internacional", "migración forzada",
            "migración humana", "migratorio", "movilidad humana", "bienestar social"],
    "5.2": ["educación", "educativo", "formación profesional", "formación docente", "formación universitaria",
            "formación por competencias", "desarrollo de competencias", "competencias profesionales",
            "habilidades blandas", "desarrollo del talento", "reclutamiento y retención", "currículo",
            "currículum", "acreditación", "evaluación del aprendizaje", "enseñanza", "docencia", "docentes",
            "pedagogía", "pedagógico", "didáctica", "estudiantes", "cursos", "aprendizaje en línea",
            "aprendizaje a distancia", "aprendizaje activo", "e-learning", "edtech", "mooc", "tutoría",
            "sistemas de tutorías inteligentes", "laboratorios remotos", "laboratorios virtuales",
            "analítica de aprendizaje", "aprendizaje basado en proyectos", "aprendizaje basado en retos",
            "aprendizaje basado en problemas", "entornos de aprendizaje", "entornos inmersivos de aprendizaje",
            "evaluación auténtica", "evaluación formativa", "programas académicos", "integridad académica",
            "habilidades profesionales", "resultados de aprendizaje"],
    "5.3": ["desarrollo humano", "curso de vida", "aprendizaje", "convivencia", "infancia", "niñez", "niños",
            "adolescencia", "adolescentes", "juventud", "jóvenes", "personas mayores", "adultos mayores",
            "envejecimiento", "familia", "crianza", "acoso escolar", "creatividad"],
    "5.4": ["neurociencia", "cognición", "metacognición", "ciencias cognitivas", "cognitivo",
            "arquitecturas cognitivas", "percepción", "razonamiento", "toma de decisiones", "emociones",
            "autoconciencia", "introspección", "teoría de la mente", "cerebro", "neuronal", "neuroingeniería",
            "interfaces cerebro computador", "bci", "comportamiento humano", "conducta", "psicología",
            "psicometría", "economía del comportamiento", "economía conductual", "memoria episódica",
            "memoria autobiográfica", "memoria de trabajo", "reconsolidación de memoria",
            "aprendizaje y memoria", "regulación emocional"],

    # 6 Salud integral, bienestar e innovación sanitaria
    "6.1": ["salud", "salud pública", "salud ambiental", "innovación en salud", "prevención de enfermedades",
            "diagnóstico", "diagnóstico médico", "vigilancia epidemiológica", "vigilancia sanitaria",
            "epidemiología", "enfermedades", "medicina", "biomedicina", "biomédico", "ingeniería biomédica",
            "sistemas médicos", "aplicaciones médicas", "dispositivos médicos", "imágenes médicas",
            "imagenología", "bioseñales", "ensayos clínicos", "oncología", "cáncer", "diabetes", "vacunas",
            "farmacología", "farmacia", "enfermería", "odontología", "bioinformática", "quimioinformática",
            "rehabilitación", "terapéutico", "biofeedback", "sanitario", "one health"],
    "6.2": ["salud mental", "bienestar", "bienestar psicosocial", "calidad de vida", "psicosocial",
            "depresión", "ansiedad", "estrés", "psicoterapia", "psicología clínica", "psiquiatría", "suicidio",
            "adicciones", "resiliencia psicológica"],
    "6.3": ["salud digital", "telemedicina", "telesalud", "e-health", "m-health", "informática médica",
            "informática en salud", "informática biomédica", "sistemas de información en salud",
            "historia clínica", "interoperabilidad clínica", "seguridad del paciente", "gestión hospitalaria",
            "gestión sanitaria", "gestión en salud", "servicios de salud", "servicios sanitarios",
            "sistemas de salud", "acceso a la salud", "economía de la salud", "políticas de salud",
            "hospitales", "atención primaria", "atención sanitaria", "health informatics"],

    # 7 Territorio, ciudades, infraestructura y movilidad sostenible
    "7.1": ["territorio", "ordenamiento territorial", "planificación territorial", "desarrollo territorial",
            "desarrollo regional", "ingeniería civil", "urbanismo", "planificación urbana",
            "desarrollo urbano", "ciudades", "smart cities", "movilidad urbana", "movilidad sostenible",
            "movilidad inteligente", "movilidad eléctrica", "transporte",
            "sistemas inteligentes de transporte", "vehículos autónomos", "conducción autónoma",
            "vehículos eléctricos", "vivienda", "espacio público", "arquitectura sostenible", "edificación",
            "edificios", "bim", "geotecnia", "obras públicas", "carreteras",
            "sistemas de información geográfica", "ciudades resilientes", "infraestructura vial",
            "infraestructura urbana", "infraestructura de transporte", "infraestructura pública",
            "infraestructura sostenible", "infraestructura resiliente", "infraestructura verde",
            "construcción sostenible", "industria de la construcción", "sector construcción",
            "gestión de la construcción", "materiales de construcción", "ingeniería de la construcción",
            "construcción y arquitectura", "gestión de obras", "uso del suelo", "mecánica de suelos",
            "innovación urbana"],
    "7.2": ["logística", "logística inversa", "centros de distribución", "gestión de distribución",
            "distribución física", "última milla", "transporte de carga", "transporte de mercancías",
            "puertos"],
    "7.3": ["turismo", "turístico", "turismo sostenible", "ecoturismo", "hospitalidad", "hotelería",
            "patrimonio cultural", "gastronomía"],

    # 8 Ambiente, recursos naturales, energía y cambio climático
    "8.1": ["biodiversidad", "agrobiodiversidad", "conservación", "calidad ambiental", "contaminación",
            "contaminantes", "calidad del aire", "calidad del suelo", "ambiental", "medio ambiente",
            "ecología", "ecosistemas", "recursos naturales", "áreas protegidas", "flora", "fauna", "bosques",
            "deforestación", "vida silvestre", "restauración ecológica", "remediación", "microplásticos",
            "teledetección", "oceanografía", "ciencias marinas", "diversidad biológica"],
    "8.2": ["agua", "aguas residuales", "recursos hídricos", "cuencas", "saneamiento", "tratamiento de aguas",
            "hidrología", "seguridad hídrica", "riego", "estrés hídrico"],
    "8.3": ["energía", "energético", "energías renovables", "energías limpias", "transición energética",
            "sistemas eléctricos", "sistemas de potencia", "sistema eléctrico de potencia",
            "electrónica de potencia", "máquinas eléctricas", "redes eléctricas", "redes inteligentes",
            "microrredes", "microredes", "generación distribuida", "lado de la demanda",
            "medición inteligente", "hvdc", "control de voltaje", "fiabilidad de la red",
            "ingeniería eléctrica", "minería", "minero", "hidrocarburos", "petróleo", "gas natural",
            "hidrógeno", "descarbonización", "producción sostenible", "intensificación sostenible",
            "sistemas productivos sostenibles", "producción más limpia", "vehículos eléctricos",
            "regulación de voltaje", "tecnologías verdes", "energía verde"],
    "8.4": ["economía circular", "reciclaje", "residuos", "cambio climático", "climático",
            "adaptación climática", "ciudades resilientes", "gestión del riesgo de desastres",
            "riesgo de desastres", "desastres", "riesgos naturales", "sismos", "terremotos", "inundaciones",
            "emisiones", "huella de carbono", "gases de efecto invernadero", "sostenibilidad",
            "sustentabilidad", "desarrollo sostenible", "ods", "sdgs", "secuestro de carbono",
            "captura de carbono", "neutralidad de carbono", "bajo carbono", "trazabilidad de carbono", "esg",
            "ingeniería sostenible", "resiliencia climática", "resiliencia ante desastres",
            "resiliencia urbana", "resiliencia ambiental", "resiliencia comunitaria",
            "resiliencia territorial"],

    # 9 Agroindustria, alimentación y bioeconomía
    "9.1": ["bioeconomía", "biotecnología", "ingeniería genética", "edición genética", "genética", "genómica",
            "bioprocesos", "biomateriales", "bioprospección", "biología", "biología sintética", "bioquímica",
            "biocombustibles", "microbioma", "microbiología", "fermentación", "biorrefinería", "bioplásticos"],
    "9.2": ["agricultura", "agrícola", "agrario", "agroindustria", "agropecuario", "agronomía", "agtech",
            "agroalimentario", "agroecología", "agrobiodiversidad", "desarrollo rural", "productividad rural",
            "rural", "cultivos", "diversidad de cultivos", "hortícola", "frutícola", "plagas", "suelos",
            "salud del suelo", "fertilizantes", "nutrientes", "poscosecha", "cosecha", "riego", "ganadería",
            "pecuario", "animal", "salud animal", "bienestar animal", "enfermedades animales",
            "alimento animal", "acuicultura", "pesca", "pesquero", "forestal", "pequeños productores",
            "conocimientos tradicionales", "semillas"],
    "9.3": ["nutrición", "nutricional", "seguridad alimentaria", "soberanía alimentaria",
            "sistemas alimentarios", "entornos alimentarios", "alimentos", "alimentación", "alimentario",
            "inocuidad", "dieta", "dietético", "obesidad", "desnutrición", "anemia", "hambre",
            "industria alimentaria", "conservación de alimentos"],
}

validar_codigos('DESCRIPTORES', DESCRIPTORES)

MIN_PRESENCIA = 0.08  # una línea debe reunir al menos este % de las temáticas reconocidas
LISTA_LARGA = 10      # con más temáticas que esto, una sola no basta para asignar una línea

CONECTORES = {'a', 'al', 'como', 'con', 'de', 'del', 'desde', 'el', 'en', 'entre', 'hacia', 'la', 'las', 'lo',
              'los', 'para', 'por', 'que', 'sobre', 'su', 'sus', 'un', 'una', 'unas', 'uno', 'unos'}


def _raiz(palabra):
    """Quita plural y género: 'médicas', 'médico' → 'medico'; 'redes' → 'red'; 'interfaces' → 'interfaz'."""
    if palabra == 'comunicaciones':  # en plural son telecomunicaciones (3.4); en singular, la disciplina (3.1)
        return palabra
    if len(palabra) >= 4 and palabra.endswith('s'):
        if palabra.endswith('ces'):
            palabra = palabra[:-3] + 'z'
        elif re.search(r'[dlnryj]es$', palabra):
            palabra = palabra[:-2]
        else:
            palabra = palabra[:-1]
    palabra = re.sub(r'([dts]or)a$', r'\1', palabra)  # computadora → computador
    if len(palabra) >= 4 and palabra.endswith('a'):
        palabra = palabra[:-1] + 'o'
    return palabra


def normalizar(texto):
    """'Gestión de los Riesgos (ERM)' → ['gestion', 'riesgo', '|', 'erm', '|']. '|' y 'y' cortan las frases."""
    texto = unicodedata.normalize('NFD', str(texto).lower())
    texto = ''.join(c for c in texto if unicodedata.category(c) != 'Mn')
    texto = re.sub(r'[‐-―]', '-', texto)
    texto = re.sub(r'\b([em])-(?=[a-z])', r'\1', texto)  # e-learning, m-health
    palabras = []
    for p in re.findall(r'[a-z0-9]+(?:\.[0-9]+)*|[,;:()/.&]', texto):
        if p in CONECTORES:
            continue
        if p in ('y', 'e', 'o', 'u'):
            palabras.append('y')
        elif p in ',;:()/.&':
            palabras.append('|')
        else:
            palabras.append(_raiz(p))
    return palabras


LEXICO = {}
for _codigo, _frases in DESCRIPTORES.items():
    for _frase in _frases:
        LEXICO.setdefault(tuple(normalizar(_frase)), set()).add(_codigo)
MAX_PALABRAS = max(len(frase) for frase in LEXICO)


def sublineas_de_tema(tema):
    """Códigos de las sublíneas que menciona una temática. Gana siempre la frase más larga."""
    palabras = normalizar(tema)
    codigos = set()
    i = 0
    while i < len(palabras):
        for n in range(min(MAX_PALABRAS, len(palabras) - i), 0, -1):
            encontrados = LEXICO.get(tuple(palabras[i:i + n]))
            if encontrados:
                codigos |= encontrados
                i += n
                break
        else:
            i += 1
    return codigos


def split_tematicas(tematicas_raw):
    """Separa por ';' o saltos de línea; si queda un solo texto, también por comas."""
    partes = [t.strip() for t in re.split(r'[;\n]', str(tematicas_raw)) if t.strip()]
    if len(partes) == 1 and ',' in partes[0]:
        partes = [t.strip() for t in partes[0].split(',') if t.strip()]
    # Quita numeraciones del tipo "1. " y el cierre "entre otras."
    partes = [re.sub(r'^\d+[.)]\s*|\s*(y\s+)?entre otr[oa]s\.?$', '', t, flags=re.IGNORECASE) for t in partes]
    return [t.lower() for t in partes if t]


def clasificar_tematicas(tematicas_raw):
    """
    Devuelve (lineas, sublineas, sin_clasificar), con las líneas y sublíneas de más a menos temáticas.

    Una temática que toca varias líneas reparte su peso entre ellas, así "sostenibilidad y km" en un
    congreso de gestión del conocimiento no lo vuelve un congreso de ambiente. Una línea entra si
    reúne al menos MIN_PRESENCIA de las temáticas reconocidas (y más de una si la lista es larga),
    y con ella todas sus sublíneas mencionadas.
    """
    if not tematicas_raw:
        return [], [], []

    temas = split_tematicas(tematicas_raw)
    por_tema = [(tema, sublineas_de_tema(tema)) for tema in temas]
    reconocidos = [codigos for _, codigos in por_tema if codigos]
    sin_clasificar = [tema for tema, codigos in por_tema if not codigos]
    if not reconocidos:
        return [], [], sin_clasificar

    peso_linea, peso_sublinea = Counter(), Counter()
    for codigos in reconocidos:
        lineas = {codigo.split('.')[0] for codigo in codigos}
        for linea in lineas:
            peso_linea[linea] += 1 / len(lineas)
        for codigo in codigos:
            peso_sublinea[codigo] += 1 / len(codigos)

    minimo = max(MIN_PRESENCIA * len(reconocidos), 2 if len(temas) > LISTA_LARGA else 1)
    orden = list(SUBLINEAS)
    elegidas = [c for c in sorted(peso_sublinea, key=lambda c: (-peso_sublinea[c], orden.index(c)))
                if peso_linea[c.split('.')[0]] >= minimo]
    # Las líneas se ordenan por su peso total, no por el de su mejor sublínea
    lineas = sorted({c.split('.')[0] for c in elegidas}, key=lambda l: (-peso_linea[l], int(l)))
    nombre_linea = {c.split('.')[0]: SUBLINEAS[c][0] for c in elegidas}
    return [nombre_linea[l] for l in lineas], [SUBLINEAS[c][1] for c in elegidas], sin_clasificar
