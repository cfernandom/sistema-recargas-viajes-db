# Data generation settings
GENERATION_CONFIG = {
    # Users table
    'users_count': 1000,
    'min_age': 16,  # Minimum age for users
    'max_age': 80,  # Maximum age for users

    # Cards table (TARJETAS)
    'min_cards_per_user': 1,
    'max_cards_per_user': 3,

    # Subsidies (SUBSIDIOS and TARJETAS_SUBSIDIOS)
    'subsidy_assignment_probability': 0.3,  # 30% of cards get subsidies
    'max_subsidies_per_card': 2,

    # Locations and infrastructure
    'locations_count': 20,  # LOCALIDADES
    'stations_per_location': 3,  # ESTACIONES per LOCALIDAD
    'recharge_points_per_location': 5,  # PUNTOS_RECARGA per LOCALIDAD

    # Routes and intermediate stations
    'routes_count': 50,  # RUTAS between stations
    'max_intermediate_stations': 5,  # ESTACIONES_INTERMEDIAS per route

    # Payment methods (METODOS_PAGO)
    'payment_methods_count': 4,  # Different payment methods

    # Financial data
    'tariff_count': 10,  # Different TARIFAS over time
    'base_tariff_value': 2500,  # Base tariff in Colombian pesos
    'max_recharge_amount': 50000,  # Maximum recharge amount
    'min_recharge_amount': 5000,   # Minimum recharge amount

    # Activity data
    'max_recharges_per_card': 30,
    'max_trips_per_card': 100,
    'data_period_years': 2,  # Generate data for the last 2 years
}

# User profile options (USUARIOS)
USER_STATES = ['activo', 'inactivo', 'suspendido', 'bloqueado']
GENDERS = ['M', 'F']
ACCEPT_TERMS = ['S', 'N']

# Card options (TARJETAS)
CARD_STATES = ['activa', 'inactiva', 'bloqueada', 'vencida']

# Subsidy options (SUBSIDIOS)
SUBSIDY_TYPES = ['estudiantil', 'adulto_mayor', 'discapacidad']
SUBSIDY_STATES = ['activo', 'inactivo']

# Payment methods (METODOS_PAGO) - using 'tipo' field from schema
PAYMENT_METHODS = [
    {'tipo': 'efectivo', 'descripcion': 'Pago en efectivo'},
    {'tipo': 'tarjeta_debito', 'descripcion': 'Tarjeta de débito'},
    {'tipo': 'tarjeta_credito', 'descripcion': 'Tarjeta de crédito'},
    {'tipo': 'transferencia', 'descripcion': 'Transferencia bancaria'}
]

# Recharge options (RECARGAS)
RECHARGE_STATES = ['pendiente', 'completada', 'fallida']

# Recharge point options (PUNTOS_RECARGA)
RECHARGE_POINT_TYPES = ['físico', 'virtual']
RECHARGE_POINT_STATES = ['activo', 'inactivo']

# Colombian cities and departments for realistic data
COLOMBIAN_CITIES = [
    'Bogotá D.C.', 'Medellín', 'Cali', 'Barranquilla', 'Cartagena',
    'Cúcuta', 'Bucaramanga', 'Ibagué', 'Pereira', 'Santa Marta',
    'Villavicencio', 'Bello', 'Pasto', 'Montería', 'Valledupar'
]

COLOMBIAN_DEPARTMENTS = [
    'Cundinamarca', 'Antioquia', 'Valle del Cauca', 'Atlántico', 'Bolívar',
    'Norte de Santander', 'Santander', 'Tolima', 'Risaralda', 'Magdalena',
    'Meta', 'Nariño', 'Córdoba', 'Cesar', 'Caldas'
]

# Station name patterns
STATION_PREFIXES = ['Estación', 'Terminal', 'Paradero', 'Portal']
STATION_SUFFIXES = ['Norte', 'Sur', 'Centro', 'Oriente', 'Occidente', 'Principal']

# Address patterns for Colombian cities
ADDRESS_PATTERNS = [
    'Calle {street} # {number1}-{number2}',
    'Carrera {street} # {number1}-{number2}',
    'Diagonal {street} # {number1}-{number2}',
    'Transversal {street} # {number1}-{number2}',
    'Avenida {street} # {number1}-{number2}'
]

# Subsidy data matching schema fields
SUBSIDY_DATA = {
    'estudiantil': {
        'descripcion': 'Descuento para estudiantes de instituciones educativas',
        'requisito_documentacion': 'Carné estudiantil vigente',
        'porcentaje_range': [50.0, 60.0]
    },
    'adulto_mayor': {
        'descripcion': 'Descuento para personas mayores de 60 años',
        'requisito_documentacion': 'Cédula de ciudadanía que acredite edad',
        'porcentaje_range': [40.0, 50.0]
    },
    'discapacidad': {
        'descripcion': 'Descuento para personas con discapacidad certificada',
        'requisito_documentacion': 'Certificado de discapacidad vigente',
        'porcentaje_range': [60.0, 80.0]
    }
}

# Colombian phone number patterns
PHONE_PATTERNS = [
    '3{area_code}{number}',  # Mobile numbers start with 3
    '60{city_code}{number}'  # Some landlines
]

# Colombian ID patterns (cédula)
CEDULA_MIN = 10000000
CEDULA_MAX = 99999999

# Coordinate ranges for Colombian cities (approximate)
COORDINATE_RANGES = {
    'default': {
        'lat_min': 4.0, 'lat_max': 5.0,
        'lon_min': -75.0, 'lon_max': -74.0
    }
}