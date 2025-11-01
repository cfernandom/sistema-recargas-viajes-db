from datetime import datetime, timedelta
import random
from .base import BaseGenerator


class ViajesGenerator(BaseGenerator):
    """Generator for VIAJES table"""

    def generate_record(
        self,
        tarjeta_id,
        estacion_id,
        tarifa_id,
        fecha_adquisicion_tarjeta=None,
        **kwargs
    ):
        """
        Generate a single viaje record matching the VIAJES schema:
        - viaje_id: SERIAL (auto-generated)
        - estacion_abordaje_id: INTEGER (FK to ESTACIONES)
        - fecha: DATE
        - tarifa_id: INTEGER (FK to TARIFAS)
        - tarjeta_id: INTEGER (FK to TARJETAS)

        Args:
            tarjeta_id: ID of the card used for the trip
            estacion_id: ID of the boarding station
            tarifa_id: ID of the tariff applicable
            fecha_adquisicion_tarjeta: Date when card was acquired
        """
        today = datetime.now().date()

        # Set minimum trip date
        if fecha_adquisicion_tarjeta:
            min_date = fecha_adquisicion_tarjeta
        else:
            # Default: trips in last 2 years
            min_date = today - timedelta(days=self.config['data_period_years'] * 365)

        # Generate trip date
        fecha = self.random_date_between(min_date, today)

        return {
            'estacion_abordaje_id': estacion_id,
            'fecha': fecha,
            'tarifa_id': tarifa_id,
            'tarjeta_id': tarjeta_id
        }

    def generate_batch(self, count=None, **kwargs):
        """Generate multiple viaje records"""
        if count is None:
            count = 1000  # Default count

        viajes = []
        for _ in range(count):
            viaje = self.generate_record(**kwargs)
            viajes.append(viaje)

        return viajes

    def generate_for_tarjetas(
        self,
        tarjeta_ids,
        estacion_ids,
        tarifa_ids,
        tarjetas_data=None,
        tarifas_data=None
    ):
        """
        Generate trips for a list of cards

        Args:
            tarjeta_ids: List of card IDs
            estacion_ids: List of station IDs
            tarifa_ids: List of tariff IDs
            tarjetas_data: Optional dict mapping tarjeta_id -> tarjeta data
            tarifas_data: Optional dict mapping tarifa_id -> tarifa data (with fecha)

        Returns:
            List of viaje records
        """
        viajes = []
        max_viajes_per_tarjeta = self.config.get('max_trips_per_card', 50)

        for tarjeta_id in tarjeta_ids:
            # Determine how many trips for this card
            # Some cards are used more than others
            num_viajes = random.randint(1, max_viajes_per_tarjeta)

            # Get card's acquisition date if available
            fecha_adquisicion = None
            if tarjetas_data and tarjeta_id in tarjetas_data:
                fecha_adquisicion = tarjetas_data[tarjeta_id].get('fecha_adquisicion')

            # Generate trips for this card
            for _ in range(num_viajes):
                # Pick random station
                estacion_id = random.choice(estacion_ids)

                # If we have tarifa data with dates, select appropriate tarifa
                # Otherwise just pick random
                if tarifas_data:
                    # This would require more complex logic to match date ranges
                    # For now, just pick random tarifa
                    tarifa_id = random.choice(tarifa_ids)
                else:
                    tarifa_id = random.choice(tarifa_ids)

                viaje = self.generate_record(
                    tarjeta_id=tarjeta_id,
                    estacion_id=estacion_id,
                    tarifa_id=tarifa_id,
                    fecha_adquisicion_tarjeta=fecha_adquisicion
                )
                viajes.append(viaje)

        return viajes

    def validate_record(self, record):
        """Validate that a record meets the schema constraints"""
        required_fields = [
            'estacion_abordaje_id', 'fecha', 'tarifa_id', 'tarjeta_id'
        ]

        # Check all required fields are present
        for field in required_fields:
            if field not in record:
                return False, f"Missing field: {field}"

        return True, "Valid"