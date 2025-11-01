from datetime import datetime, timedelta
import random
from .base import BaseGenerator


class TarjetasSubsidiosGenerator(BaseGenerator):
    """Generator for TARJETAS_SUBSIDIOS table"""

    def generate_record(self, tarjeta_id, subsidio_id, fecha_adquisicion_tarjeta=None, **kwargs):
        """
        Generate a single tarjeta-subsidio assignment matching the TARJETAS_SUBSIDIOS schema:
        - tarjeta_subsidio_id: SERIAL (auto-generated)
        - tarjeta_id: INTEGER (FK to TARJETAS)
        - subsidio_id: INTEGER (FK to SUBSIDIOS)
        - fecha_asignacion: DATE
        - fecha_expiracion: DATE
        - observaciones: VARCHAR(255)

        Args:
            tarjeta_id: ID of the card receiving the subsidy
            subsidio_id: ID of the subsidy being assigned
            fecha_adquisicion_tarjeta: Date when card was acquired (to ensure subsidy is after)
        """
        today = datetime.now().date()

        # Set minimum assignment date
        if fecha_adquisicion_tarjeta:
            min_date = fecha_adquisicion_tarjeta
        else:
            # Default: assigned in last year
            min_date = today - timedelta(days=365)

        # Generate assignment date
        fecha_asignacion = self.random_date_between(min_date, today)

        # Subsidy expires 1 year after assignment (typical)
        fecha_expiracion = fecha_asignacion + timedelta(days=365)

        # Optional observations
        observaciones_opciones = [
            'Subsidio asignado correctamente',
            'Documentación verificada',
            'Renovación automática',
            'Asignación manual',
            ''  # Some records have no observations
        ]
        observaciones = random.choice(observaciones_opciones)

        return {
            'tarjeta_id': tarjeta_id,
            'subsidio_id': subsidio_id,
            'fecha_asignacion': fecha_asignacion,
            'fecha_expiracion': fecha_expiracion,
            'observaciones': observaciones
        }

    def generate_batch(self, count=None, **kwargs):
        """Generate multiple tarjeta-subsidio assignments"""
        if count is None:
            count = 100  # Default count

        asignaciones = []
        for _ in range(count):
            asignacion = self.generate_record(**kwargs)
            asignaciones.append(asignacion)

        return asignaciones

    def generate_for_tarjetas(self, tarjeta_ids, subsidio_ids, tarjetas_data=None):
        """
        Generate subsidy assignments for a list of cards

        Args:
            tarjeta_ids: List of card IDs
            subsidio_ids: List of available subsidy IDs
            tarjetas_data: Optional dict mapping tarjeta_id -> tarjeta data (with fecha_adquisicion)

        Returns:
            List of tarjeta-subsidio assignment records
        """
        asignaciones = []
        probability = self.config.get('subsidy_assignment_probability', 0.3)

        for tarjeta_id in tarjeta_ids:
            # Only some cards get subsidies
            if random.random() > probability:
                continue

            # Get card's acquisition date if available
            fecha_adquisicion = None
            if tarjetas_data and tarjeta_id in tarjetas_data:
                fecha_adquisicion = tarjetas_data[tarjeta_id].get('fecha_adquisicion')

            # Assign 1 subsidy per card (cards rarely have multiple subsidies)
            subsidio_id = random.choice(subsidio_ids)

            asignacion = self.generate_record(
                tarjeta_id=tarjeta_id,
                subsidio_id=subsidio_id,
                fecha_adquisicion_tarjeta=fecha_adquisicion
            )
            asignaciones.append(asignacion)

        return asignaciones

    def validate_record(self, record):
        """Validate that a record meets the schema constraints"""
        required_fields = ['tarjeta_id', 'subsidio_id', 'fecha_asignacion', 'fecha_expiracion', 'observaciones']

        # Check all required fields are present
        for field in required_fields:
            if field not in record:
                return False, f"Missing field: {field}"

        # Check field lengths
        if len(record['observaciones']) > 255:
            return False, "observaciones too long"

        # Check date logic
        if record['fecha_expiracion'] < record['fecha_asignacion']:
            return False, "fecha_expiracion must be >= fecha_asignacion"

        return True, "Valid"