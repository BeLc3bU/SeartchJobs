# src/matching/profile.py
"""
Definición de perfiles, competencias, exclusiones y criterios de filtrado.
Configurado para el perfil de Rosa:
- 100% Teletrabajo / Desde casa (España).
- Formación reglada: Bachillerato / Educación secundaria / FP afín.
- Horario: Tiempo parcial por la tarde (vespertino) o fines de semana.
- Áreas: Atención al cliente (chat/email/ticketing), Grabación de datos (Data Entry),
  Auxiliar administrativa / Gestión documental, Ecommerce / Pedidos y Moderación de contenidos.
- Exclusiones estrictas: Ventas comerciales, llamadas frías, comisiones, autónomo/freelance,
  jornada completa (40h), turnos exclusivos de mañana y puestos presenciales.
"""

import re

LOCALIDADES_LOCALES = ["albacete", "hellin", "hellín", "chinchilla", "la gineta"]

TECH_KEYWORDS = {
    "atencion_soporte": [
        "atencion al cliente", "atención al cliente", "soporte al usuario", "soporte a usuarios",
        "helpdesk", "ticketing", "zendesk", "freshdesk", "chat", "email", "correo",
        "resolucion de incidencias", "resolución de incidencias", "postventa", "post-venta",
        "atencion al usuario", "atención al usuario", "recepcion de llamadas", "recepción de llamadas",
        "atencion telefonica", "atención telefónica", "crm", "soporte", "atencion a clientes",
        "atención a clientes", "servicio al cliente", "atencion de consultas", "atención de consultas",
        "atencion online", "atención online", "soporte web", "soporte tecnico basico",
        "soporte técnico básico", "agente de soporte"
    ],
    "data_entry_grabacion": [
        "data entry", "grabacion de datos", "grabación de datos", "grabador de datos",
        "grabadora de datos", "digitador", "digitadora", "transcriptor", "transcriptora",
        "transcripcion", "transcripción", "procesamiento de datos", "entrada de datos",
        "mecanografia", "mecanografía", "tratamiento de datos", "digitalizacion", "digitalización",
        "registro de datos", "verificacion de datos", "verificación de datos", "carga de datos"
    ],
    "administracion_gestion": [
        "auxiliar administrativo", "auxiliar administrativa", "administrativo", "administrativa",
        "gestion documental", "gestión documental", "facturacion", "facturación", "albaranes",
        "archivo", "tramitacion", "tramitación", "backoffice", "back office", "excel",
        "google sheets", "word", "ofimatica", "ofimática", "gestion de pedidos",
        "gestión de pedidos", "recepcion documental", "recepción documental", "hojas de calculo",
        "hojas de cálculo", "google workspace", "office 365"
    ],
    "ecommerce_marketplaces": [
        "ecommerce", "e-commerce", "tienda online", "marketplace", "marketplaces", "amazon",
        "shopify", "pedidos", "atencion postventa", "atención postventa", "devoluciones",
        "incidencias de envio", "incidencias de envío", "envios", "envíos", "seguimiento de pedidos",
        "catalogo online", "catálogo online"
    ],
    "moderacion_calidad": [
        "moderacion", "moderación", "moderador", "moderadora", "moderador de contenido",
        "moderacion de contenidos", "moderación de contenidos", "control de calidad",
        "revision de datos", "revisión de datos", "validacion de datos", "validación de datos",
        "etiquetado de datos", "calidad de datos", "revision de textos", "revisión de textos",
        "revisión de contenidos", "revision de contenidos", "filtro de contenidos"
    ]
}

EXCLUDED_PROFESSIONS = [
    # Medicina / Salud / Odontología
    r'\bortodonc\w*', r'\bdent\w*', r'\bodont[oó]log\w*', r'\bm[eé]dic\w*', r'\benferm\w*',
    r'\bveterinar\w*', r'\bfarmac[eé]ut\w*', r'\bfisioterap\w*', r'\bpsic[oó]log\w*',
    # Legal / Abogacía
    r'\babogad\w*', r'\bletrad\w*', r'\bjur[ií]dic\w*',
    # Hostelería / Turismo físico
    r'\bviajes?\b', r'\bhotel\w*', r'\bhosteler\w*', r'\bcamarer\w*', r'\bcocin\w*',
    r'\bcrupier\b', r'\bcasino\b', r'\binmobiliar\w*',
    # Construcción / Obra
    r'\bobra civil\b', r'\bjefe de obra\b', r'\bjefa de obra\b',
    # Ventas comerciales, captación agresiva, llamadas frías y comisiones puras
    r'\bcomercial\b', r'\bventas?\b', r'\baccount manager\b', r'\bvendedor\w*',
    r'\bteleoperador\w*\s+comercial\w*', r'\bemisi[oó]n\s+de\s+llamadas?\b',
    r'\bventa\s+telef[oó]nica\b', r'\bcaptaci[oó]n\b', r'\bprospecci[oó]n\b',
    r'\bcomisiones?\b', r'\ba\s+comisi[oó]n\b', r'\bpuerta\s+fr[íi]a\b',
    r'\bllamada\s+fr[íi]a\b', r'\bconcertador\w*\b', r'\bconcertaci[oó]n\s+de\s+visitas\b',
    r'\bventa\s+activa\b', r'\bvender\b',
    # Contrato mercantil / Autónomos / Freelance
    r'\baut[oó]nom\w*', r'\bfreelance\b', r'\bmercantil\b', r'\bcontrato\s+mercantil\b',
    r'\br[eé]gimen\s+especial\s+de\s+trabajadores\s+aut[oó]nomos\b', r'\breta\b'
]

EXCLUDED_DEGREE_TITLES = [
    r'\bingeniero\b', r'\bingeniera\b', r'\bingenier[íi]a\b',
    r'\barquitecto\b', r'\barquitecta\b',
    r'\bcivil\b', r'\bclimat\w*', r'\bambiental\b', r'\bqu[íi]mic\w*',
    r'\bagr[oó]nom\w*', r'\bagr[ií]col\w*', r'\bge[oó]log\w*',
    r'\blicenciad\w*', r'\blicenciatura\b'
]

FP_ACCEPTED_KEYWORDS = [
    'bachiller', 'bachillerato', 'educación secundaria', 'educacion secundaria', 'eso',
    'secundaria', 'enseñanza secundaria', 'ensenanza secundaria',
    'grado medio', 'grado superior', 'ciclo formativo', 'fp ii', 'fp 2', 'fp i', 'fp 1', 'fp',
    'formación profesional', 'formacion profesional', 'técnico', 'tecnico',
    'sin estudios', 'sin experiencia requerida', 'no se requiere titulacion',
    'no se requiere titulación', 'no requerida', 'no requeridos', 'o experiencia equivalente'
]

MANDATORY_DEGREE_KEYWORDS = [
    r'titulaci[oó]n universitaria\b',
    r'grado universitario\b',
    r'carrera universitaria\b',
    r'licenciatura\b',
    r'estudios universitarios imprescindibles\b',
    r'm[aá]ster universitario\b',
    r'imprescindible grado\b',
    r'imprescindible ingenier[íi]a\b',
    r'imprescindible carrera\b'
]

TARGET_TITLE_KEYWORDS = [
    # Atención al cliente / Soporte / Chat / Helpdesk
    r'atenci[oó]n', r'soporte', r'helpdesk', r'chat', r'email', r'correo',
    r'ticketing', r'postventa', r'post-venta', r'agente', r'teleoperador\w*',
    r'servicio al cliente', r'asistente', r'consultas',
    # Data Entry / Grabación de datos / Digitalización
    r'data entry', r'grabaci[oó]n\s+de\s+datos', r'grabador\w*', r'digitador\w*',
    r'transcriptor\w*', r'entrada\s+de\s+datos', r'digitalizaci[oó]n',
    # Administración / Gestión documental / Backoffice
    r'auxiliar\s+administrativ\w*', r'administrativ\w*', r'gesti[oó]n\s+documental',
    r'backoffice', r'back\s+office', r'tramitaci[oó]n', r'facturaci[oó]n', r'archivo',
    r'recepci[oó]n', r'ofim[aá]tica',
    # Ecommerce / Pedidos / Marketplaces
    r'ecommerce', r'e-commerce', r'tienda online', r'pedidos', r'devoluciones',
    # Moderación de contenidos / Control de calidad
    r'moderaci[oó]n', r'moderador\w*', r'control de calidad', r'calidad de datos',
    r'revisi[oó]n de contenidos', r'revisi[oó]n de datos'
]

VERIFICAR_KEYWORDS = [
    ("ingles", "Verificar si la oferta exige nivel de inglés alto para operativa diaria"),
    ("inglés", "Verificar si la oferta exige nivel de inglés alto para operativa diaria"),
    ("b2", "Verificar exigencia de certificación formal de inglés nivel B2"),
    ("c1", "Verificar exigencia de certificación formal de inglés nivel C1"),
    ("salesforce", "Verificar si requiere experiencia previa en CRM Salesforce"),
    ("sap", "Verificar requisito de experiencia previa en ERP SAP")
]
