from datetime import datetime, timedelta
import random
from .base import BaseGenerator
from config.settings import RECHARGE_STATES


class RecargasGenerator(BaseGenerator):
    """Generator for RECARGAS table"""

    def generate_record(
        self,
        tarjeta_id,
        punto_recarga_id,
        metodo_pago_id,
        fecha_adquisicion_tarjeta=None,
        **kwargs
    ):
        """
        Generate a single recarga record matching the RECARGAS schema:
        - recarga_id: SERIAL (auto-generated)
        - fecha_hora: TIMESTAMP
        - monto: FLOAT
        - estado: VARCHAR(50)
        - metodo_pago_id: INTEGER (FK to METODOS_PAGO)
        - punto_recarga_id: INTEGER (FK to PUNTOS_RECARGA)
        - tarjeta_id: INTEGER (FK to TARJETAS)

        Args:
            tarjeta_id: ID of the card being recharged
            punto_recarga_id: ID of the recharge point
            metodo_pago_id: ID of the payment method
            fecha_adquisicion_tarjeta: Date when card was acquired
        """
        today = datetime.now()

        # Set minimum recharge date
        if fecha_adquisicion_tarjeta:
            min_date = datetime.combine(fecha_adquisicion_tarjeta, datetime.min.time())
        else:
            # Default: recharged in last 2 years
            min_date = today - timedelta(days=self.config['data_period_years'] * 365)

        # Generate recharge timestamp
        days_diff = (today - min_date).days
        random_days = random.randint(0, max(1, days_diff))

        # 98% of recharges during business hours (7 AM - 7 PM), 2% outside
        if random.random() < 0.98:
            # Business hours: 7 AM to 7 PM
            hour = random.randint(7, 18)
        else:
            # Outside business hours
            # Early morning (6-7 AM) or evening (7-10 PM)
            if random.random() < 0.5:
                hour = 6  # Early morning
            else:
                hour = random.randint(19, 22)  # Evening

        fecha_hora = min_date + timedelta(
            days=random_days,
            hours=hour,
            minutes=random.randint(0, 59),
            seconds=random.randint(0, 59)
        )

        # Generate recharge amount
        min_monto = self.config['min_recharge_amount']
        max_monto = self.config['max_recharge_amount']

        # Common recharge amounts (10000, 20000, 30000, 50000)
        common_amounts = [10000, 20000, 30000, 50000]
        if random.random() > 0.3:  # 70% are common amounts
            monto = float(random.choice(common_amounts))
        else:
            monto = float(random.randint(min_monto, max_monto))

        # Most recharges are completed successfully
        estado = random.choices(
            RECHARGE_STATES,
            weights=[0.02, 0.95, 0.03],  # 2% pendiente, 95% completada, 3% fallida
            k=1
        )[0]

        return {
            'fecha_hora': fecha_hora,
            'monto': monto,
            'estado': estado,
            'metodo_pago_id': metodo_pago_id,
            'punto_recarga_id': punto_recarga_id,
            'tarjeta_id': tarjeta_id
        }

    def generate_batch(self, count=None, **kwargs):
        """Generate multiple recarga records"""
        if count is None:
            count = 500  # Default count

        recargas = []
        for _ in range(count):
            recarga = self.generate_record(**kwargs)
            recargas.append(recarga)

        return recargas

    def generate_for_tarjetas(
        self,
        tarjeta_ids,
        punto_recarga_ids,
        metodo_pago_ids,
        tarjetas_data=None
    ):
        """
        Generate recharges for a list of cards

        Args:
            tarjeta_ids: List of card IDs
            punto_recarga_ids: List of recharge point IDs
            metodo_pago_ids: List of payment method IDs
            tarjetas_data: Optional dict mapping tarjeta_id -> tarjeta data

        Returns:
            List of recarga records
        """
        recargas = []
        max_recargas_per_tarjeta = self.config.get('max_recharges_per_card', 20)

        for tarjeta_id in tarjeta_ids:
            # Determine how many recharges for this card
            num_recargas = random.randint(1, max_recargas_per_tarjeta)

            # Get card's acquisition date if available
            fecha_adquisicion = None
            if tarjetas_data and tarjeta_id in tarjetas_data:
                fecha_adquisicion = tarjetas_data[tarjeta_id].get('fecha_adquisicion')

            # Generate recharges for this card
            for _ in range(num_recargas):
                recarga = self.generate_record(
                    tarjeta_id=tarjeta_id,
                    punto_recarga_id=random.choice(punto_recarga_ids),
                    metodo_pago_id=random.choice(metodo_pago_ids),
                    fecha_adquisicion_tarjeta=fecha_adquisicion
                )
                recargas.append(recarga)

        return recargas

    def validate_record(self, record):
        """Validate that a record meets the schema constraints"""
        required_fields = [
            'fecha_hora', 'monto', 'estado',
            'metodo_pago_id', 'punto_recarga_id', 'tarjeta_id'
        ]

        # Check all required fields are present
        for field in required_fields:
            if field not in record:
                return False, f"Missing field: {field}"

        # Check valid estado
        if record['estado'] not in RECHARGE_STATES:
            return False, f"Invalid estado: {record['estado']}"

        # Check amount range
        if not (self.config['min_recharge_amount'] <= record['monto'] <= self.config['max_recharge_amount']):
            return False, f"Invalid monto: {record['monto']}"

        return True, "Valid"