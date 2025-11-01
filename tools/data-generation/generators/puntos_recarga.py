import random
from .base import BaseGenerator
from config.settings import RECHARGE_POINT_TYPES, RECHARGE_POINT_STATES, COORDINATE_RANGES


class PuntosRecargaGenerator(BaseGenerator):
    """Generator for PUNTOS_RECARGA table"""

    def generate_record(self, localidad_id, **kwargs):
        """
        Generate a single punto de recarga record matching the PUNTOS_RECARGA schema:
        - punto_recarga_id: SERIAL (auto-generated)
        - direccion: VARCHAR(255)
        - latitud: DECIMAL(9,6)
        - longitud: DECIMAL(9,6)
        - tipo: VARCHAR(50)
        - estado: VARCHAR(50)
        - localidad_id: INTEGER (FK to LOCALIDADES)

        Args:
            localidad_id: ID of the locality where this recharge point is located
        """
        # Generate coordinates (Bogotá area)
        coord_range = COORDINATE_RANGES['default']
        latitud = random.uniform(coord_range['lat_min'], coord_range['lat_max'])
        longitud = random.uniform(coord_range['lon_min'], coord_range['lon_max'])

        # Most recharge points are active and physical
        tipo = random.choices(
            RECHARGE_POINT_TYPES,
            weights=[0.8, 0.2],  # 80% físico, 20% virtual
            k=1
        )[0]

        estado = random.choices(
            RECHARGE_POINT_STATES,
            weights=[0.95, 0.05],  # 95% activo, 5% inactivo
            k=1
        )[0]

        return {
            'direccion': self.random_address(),
            'latitud': round(latitud, 6),
            'longitud': round(longitud, 6),
            'tipo': tipo,
            'estado': estado,
            'localidad_id': localidad_id
        }

    def generate_batch(self, count=None, **kwargs):
        """Generate multiple punto de recarga records"""
        if count is None:
            count = 100  # Default count

        puntos = []
        for _ in range(count):
            punto = self.generate_record(**kwargs)
            puntos.append(punto)

        return puntos

    def generate_for_localidades(self, localidad_ids):
        """
        Generate recharge points for a list of localities

        Args:
            localidad_ids: List of locality IDs

        Returns:
            List of punto de recarga records
        """
        puntos = []

        for localidad_id in localidad_ids:
            # Determine how many recharge points in this locality
            num_puntos = self.config.get('recharge_points_per_location', 5)

            # Generate recharge points for this locality
            for _ in range(num_puntos):
                punto = self.generate_record(localidad_id=localidad_id)
                puntos.append(punto)

        return puntos

    def validate_record(self, record):
        """Validate that a record meets the schema constraints"""
        required_fields = ['direccion', 'latitud', 'longitud', 'tipo', 'estado', 'localidad_id']

        # Check all required fields are present
        for field in required_fields:
            if field not in record:
                return False, f"Missing field: {field}"

        # Check field lengths
        if len(record['direccion']) > 255:
            return False, "direccion too long"
        if len(record['tipo']) > 50:
            return False, "tipo too long"
        if len(record['estado']) > 50:
            return False, "estado too long"

        # Check valid values
        if record['tipo'] not in RECHARGE_POINT_TYPES:
            return False, f"Invalid tipo: {record['tipo']}"
        if record['estado'] not in RECHARGE_POINT_STATES:
            return False, f"Invalid estado: {record['estado']}"

        # Check coordinate ranges (Bogotá approximate bounds)
        if not (3.5 <= record['latitud'] <= 5.5):
            return False, f"Invalid latitud: {record['latitud']}"
        if not (-75.5 <= record['longitud'] <= -73.5):
            return False, f"Invalid longitud: {record['longitud']}"

        return True, "Valid"