import random
from .base import BaseGenerator


class RutasGenerator(BaseGenerator):
    """Generator for RUTAS table"""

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

    def generate_from_estaciones(self, estacion_ids, count=None):
        """
        Generate routes from a list of station IDs

        Args:
            estacion_ids: List of station IDs
            count: Number of routes to generate (default from config)

        Returns:
            List of ruta records
        """
        if count is None:
            count = self.config.get('routes_count', 50)

        if len(estacion_ids) < 2:
            return []  # Need at least 2 stations to create routes

        rutas = []
        created_routes = set()  # Track unique routes

        attempts = 0
        max_attempts = count * 10  # Avoid infinite loop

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