import random
from .base import BaseGenerator
from config.settings import STATION_PREFIXES, STATION_SUFFIXES, COORDINATE_RANGES


class EstacionesGenerator(BaseGenerator):
    """Generator for ESTACIONES table"""

    def generate_record(self, localidad_id, localidad_nombre=None, **kwargs):
        """
        Generate a single estacion record matching the ESTACIONES schema:
        - estacion_id: SERIAL (auto-generated)
        - nombre: VARCHAR(100)
        - direccion: VARCHAR(255)
        - localidad_id: INTEGER (FK to LOCALIDADES)
        - latitud: FLOAT
        - longitud: FLOAT

        Args:
            localidad_id: ID of the locality where this station is located
            localidad_nombre: Optional name of the locality (for station naming)
        """
        # Generate station name
        prefix = random.choice(STATION_PREFIXES)
        suffix = random.choice(STATION_SUFFIXES)

        if localidad_nombre:
            # e.g., "Portal Usaquén", "Estación Kennedy Norte"
            nombre = f"{prefix} {localidad_nombre} {suffix}" if random.random() > 0.5 else f"{prefix} {localidad_nombre}"
        else:
            # Generic name
            nombre = f"{prefix} {suffix}"

        # Trim to max length
        nombre = nombre[:100]

        # Generate coordinates (Bogotá area)
        coord_range = COORDINATE_RANGES['default']
        latitud = random.uniform(coord_range['lat_min'], coord_range['lat_max'])
        longitud = random.uniform(coord_range['lon_min'], coord_range['lon_max'])

        return {
            'nombre': nombre,
            'direccion': self.random_address(),
            'localidad_id': localidad_id,
            'latitud': round(latitud, 6),
            'longitud': round(longitud, 6)
        }

    def generate_batch(self, count=None, **kwargs):
        """Generate multiple estacion records"""
        if count is None:
            count = 60  # Default count

        estaciones = []
        for _ in range(count):
            estacion = self.generate_record(**kwargs)
            estaciones.append(estacion)

        return estaciones

    def generate_for_localidades(self, localidad_ids, localidades_data=None):
        """
        Generate stations for a list of localities

        Args:
            localidad_ids: List of locality IDs
            localidades_data: Optional dict mapping localidad_id -> locality data (with nombre)

        Returns:
            List of estacion records
        """
        estaciones = []

        for localidad_id in localidad_ids:
            # Determine how many stations in this locality
            num_stations = self.config.get('stations_per_location', 3)

            # Get locality name if available
            localidad_nombre = None
            if localidades_data and localidad_id in localidades_data:
                localidad_nombre = localidades_data[localidad_id].get('nombre')

            # Generate stations for this locality
            for _ in range(num_stations):
                estacion = self.generate_record(
                    localidad_id=localidad_id,
                    localidad_nombre=localidad_nombre
                )
                estaciones.append(estacion)

        return estaciones

    def validate_record(self, record):
        """Validate that a record meets the schema constraints"""
        required_fields = ['nombre', 'direccion', 'localidad_id', 'latitud', 'longitud']

        # Check all required fields are present
        for field in required_fields:
            if field not in record:
                return False, f"Missing field: {field}"

        # Check field lengths
        if len(record['nombre']) > 100:
            return False, "nombre too long"
        if len(record['direccion']) > 255:
            return False, "direccion too long"

        # Check coordinate ranges (Bogotá approximate bounds)
        if not (3.5 <= record['latitud'] <= 5.5):
            return False, f"Invalid latitud: {record['latitud']}"
        if not (-75.5 <= record['longitud'] <= -73.5):
            return False, f"Invalid longitud: {record['longitud']}"

        return True, "Valid"