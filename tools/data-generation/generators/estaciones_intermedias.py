import random
from .base import BaseGenerator


class EstacionesIntermediasGenerator(BaseGenerator):
    """Generator for ESTACIONES_INTERMEDIAS table"""

    def generate_record(self, estacion_id, ruta_id, **kwargs):
        """
        Generate a single estacion-intermedia record matching the ESTACIONES_INTERMEDIAS schema:
        - estacion_id: INTEGER (PK, FK to ESTACIONES)
        - ruta_id: INTEGER (PK, FK to RUTAS)

        Args:
            estacion_id: ID of the intermediate station
            ruta_id: ID of the route
        """
        return {
            'estacion_id': estacion_id,
            'ruta_id': ruta_id
        }

    def generate_batch(self, count=None, **kwargs):
        """Generate multiple estacion-intermedia records"""
        if count is None:
            count = 100  # Default count

        intermedias = []
        for _ in range(count):
            intermedia = self.generate_record(**kwargs)
            intermedias.append(intermedia)

        return intermedias

    def generate_for_rutas(self, ruta_ids, estacion_ids, rutas_data=None):
        """
        Generate intermediate stations for a list of routes

        Args:
            ruta_ids: List of route IDs
            estacion_ids: List of available station IDs
            rutas_data: Optional dict mapping ruta_id -> route data (with origen/destino)

        Returns:
            List of estacion-intermedia records
        """
        intermedias = []
        max_intermedias_per_ruta = self.config.get('max_intermediate_stations', 5)

        for ruta_id in ruta_ids:
            # Get route's origin and destination if available
            estacion_origen_id = None
            estacion_destino_id = None
            if rutas_data and ruta_id in rutas_data:
                estacion_origen_id = rutas_data[ruta_id].get('estacion_origen_id')
                estacion_destino_id = rutas_data[ruta_id].get('estacion_destino_id')

            # Determine how many intermediate stations for this route
            # Not all routes have intermediate stations
            if random.random() > 0.6:  # 60% of routes have intermediate stations
                num_intermedias = random.randint(1, max_intermedias_per_ruta)
            else:
                num_intermedias = 0

            # Filter out origin and destination from possible intermediate stations
            available_stations = estacion_ids.copy()
            if estacion_origen_id in available_stations:
                available_stations.remove(estacion_origen_id)
            if estacion_destino_id in available_stations:
                available_stations.remove(estacion_destino_id)

            if len(available_stations) < num_intermedias:
                num_intermedias = len(available_stations)

            # Select random intermediate stations
            if num_intermedias > 0:
                selected_stations = random.sample(available_stations, num_intermedias)

                for estacion_id in selected_stations:
                    intermedia = self.generate_record(
                        estacion_id=estacion_id,
                        ruta_id=ruta_id
                    )
                    intermedias.append(intermedia)

        return intermedias

    def validate_record(self, record):
        """Validate that a record meets the schema constraints"""
        required_fields = ['estacion_id', 'ruta_id']

        # Check all required fields are present
        for field in required_fields:
            if field not in record:
                return False, f"Missing field: {field}"

        return True, "Valid"