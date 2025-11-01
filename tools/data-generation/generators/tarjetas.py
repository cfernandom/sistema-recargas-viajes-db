from datetime import datetime, timedelta
import random
from .base import BaseGenerator
from config.settings import CARD_STATES


class TarjetasGenerator(BaseGenerator):
    """Generator for TARJETAS table"""

    def generate_record(self, usuario_id, fecha_registro_usuario=None, **kwargs):
        """
        Generate a single tarjeta record matching the TARJETAS schema:
        - tarjeta_id: SERIAL (auto-generated)
        - usuario_id: INTEGER (FK to USUARIOS)
        - fecha_adquisicion: DATE
        - estado: VARCHAR(50)
        - fecha_actualizacion: DATE

        Args:
            usuario_id: ID of the user who owns this card
            fecha_registro_usuario: User's registration date (to ensure card is acquired after)
        """
        today = datetime.now().date()

        # Set minimum acquisition date
        if fecha_registro_usuario:
            # Card acquired between user registration and today
            min_date = fecha_registro_usuario
        else:
            # Default: acquired in last 2 years
            min_date = today - timedelta(days=self.config['data_period_years'] * 365)

        # Generate acquisition date
        fecha_adquisicion = self.random_date_between(min_date, today)

        # Update date is between acquisition and today
        fecha_actualizacion = self.random_date_between(fecha_adquisicion, today)

        return {
            'usuario_id': usuario_id,
            'fecha_adquisicion': fecha_adquisicion,
            'estado': random.choice(CARD_STATES),
            'fecha_actualizacion': fecha_actualizacion
        }

    def generate_batch(self, count=None, **kwargs):
        """
        Generate multiple tarjeta records

        Args:
            count: Number of records to generate
            **kwargs: Additional arguments (not used in basic generation)
        """
        if count is None:
            count = 100  # Default count

        tarjetas = []
        for _ in range(count):
            tarjeta = self.generate_record(**kwargs)
            tarjetas.append(tarjeta)

        return tarjetas

    def generate_for_users(self, user_ids, users_data=None):
        """
        Generate cards for a list of users

        Args:
            user_ids: List of user IDs
            users_data: Optional dict mapping user_id -> user data (with fecha_registro)

        Returns:
            List of tarjeta records
        """
        tarjetas = []

        for user_id in user_ids:
            # Determine how many cards this user gets
            num_cards = random.randint(
                self.config['min_cards_per_user'],
                self.config['max_cards_per_user']
            )

            # Get user's registration date if available
            fecha_registro = None
            if users_data and user_id in users_data:
                fecha_registro = users_data[user_id].get('fecha_registro')

            # Generate cards for this user
            for _ in range(num_cards):
                tarjeta = self.generate_record(
                    usuario_id=user_id,
                    fecha_registro_usuario=fecha_registro
                )
                tarjetas.append(tarjeta)

        return tarjetas

    def validate_record(self, record):
        """Validate that a record meets the schema constraints"""
        required_fields = ['usuario_id', 'fecha_adquisicion', 'estado', 'fecha_actualizacion']

        # Check all required fields are present
        for field in required_fields:
            if field not in record:
                return False, f"Missing field: {field}"

        # Check valid estado
        if record['estado'] not in CARD_STATES:
            return False, f"Invalid estado: {record['estado']}"

        # Check date logic
        if record['fecha_actualizacion'] < record['fecha_adquisicion']:
            return False, "fecha_actualizacion must be >= fecha_adquisicion"

        return True, "Valid"