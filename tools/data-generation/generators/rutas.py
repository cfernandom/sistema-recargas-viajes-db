import random
import math
from .base import BaseGenerator


class RutasGenerator(BaseGenerator):
    """Generator for RUTAS table"""

    def calculate_distance(self, lat1, lon1, lat2, lon2):
        """
        Calculate distance between two points using Haversine formula

        Args:
            lat1, lon1: Coordinates of first point
            lat2, lon2: Coordinates of second point

        Returns:
            Distance in kilometers
        """
        # Radius of Earth in kilometers
        R = 6371.0

        # Convert to radians
        lat1_rad = math.radians(float(lat1))
        lon1_rad = math.radians(float(lon1))
        lat2_rad = math.radians(float(lat2))
        lon2_rad = math.radians(float(lon2))

        # Haversine formula
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        distance = R * c

        return distance

    def generate_record(self, estacion_origen_id, estacion_destino_id, **kwargs):
        """
        Generate a single ruta record matching the RUTAS schema:
        - ruta_id: SERIAL (auto-generated)
        - estacion_origen_id: INTEGER (FK to ESTACIONES)
        - estacion_destino_id: INTEGER (FK to ESTACIONES)

        Args:
            estacion_origen_id: ID of the origin station
            estacion_destino_id: ID of the destination station
        """
        return {
            'estacion_origen_id': estacion_origen_id,
            'estacion_destino_id': estacion_destino_id
        }

    def generate_batch(self, count=None, **kwargs):
        """Generate multiple ruta records"""
        if count is None:
            count = 50  # Default count

        rutas = []
        for _ in range(count):
            ruta = self.generate_record(**kwargs)
            rutas.append(ruta)

        return rutas

    def generate_from_estaciones(self, estacion_ids, count=None, estaciones_data=None):
        """
        Generate routes from a list of station IDs

        Args:
            estacion_ids: List of station IDs
            count: Number of routes to generate (default from config)
            estaciones_data: Optional dict mapping estacion_id -> {'latitud': ..., 'longitud': ...}

        Returns:
            List of ruta records
        """
        if count is None:
            count = self.config.get('routes_count', 50)

        if len(estacion_ids) < 2:
            return []  # Need at least 2 stations to create routes

        rutas = []
        created_routes = set()  # Track unique routes
        max_distance_km = 50.0  # Maximum allowed distance between stations

        attempts = 0
        max_attempts = count * 20  # Increased attempts to account for distance validation

        while len(rutas) < count and attempts < max_attempts:
            attempts += 1

            # Pick two different stations
            origen_id = random.choice(estacion_ids)
            destino_id = random.choice(estacion_ids)

            # Ensure origin != destination
            if origen_id == destino_id:
                continue

            # Avoid duplicate routes (same origin-destination pair)
            route_key = (origen_id, destino_id)
            if route_key in created_routes:
                continue

            # Validate distance if coordinate data is available
            if estaciones_data and origen_id in estaciones_data and destino_id in estaciones_data:
                origen_coords = estaciones_data[origen_id]
                destino_coords = estaciones_data[destino_id]

                if origen_coords.get('latitud') and origen_coords.get('longitud') and \
                   destino_coords.get('latitud') and destino_coords.get('longitud'):

                    distance = self.calculate_distance(
                        origen_coords['latitud'], origen_coords['longitud'],
                        destino_coords['latitud'], destino_coords['longitud']
                    )

                    # Skip if distance exceeds maximum
                    if distance > max_distance_km:
                        continue

            # Create the route
            ruta = self.generate_record(
                estacion_origen_id=origen_id,
                estacion_destino_id=destino_id
            )
            rutas.append(ruta)
            created_routes.add(route_key)

        return rutas

    def validate_record(self, record):
        """Validate that a record meets the schema constraints"""
        required_fields = ['estacion_origen_id', 'estacion_destino_id']

        # Check all required fields are present
        for field in required_fields:
            if field not in record:
                return False, f"Missing field: {field}"

        # Check that origin != destination
        if record['estacion_origen_id'] == record['estacion_destino_id']:
            return False, "estacion_origen_id must be different from estacion_destino_id"

        return True, "Valid"