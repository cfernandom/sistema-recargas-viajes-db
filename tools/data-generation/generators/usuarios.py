from datetime import datetime, timedelta
import random
from .base import BaseGenerator
from config.settings import (
    USER_STATES, GENDERS, ACCEPT_TERMS,
    COLOMBIAN_CITIES, COLOMBIAN_DEPARTMENTS
)


class UsuariosGenerator(BaseGenerator):
    """Generator for USUARIOS table"""

    def generate_record(self, **kwargs):
        """
        Generate a single user record matching the USUARIOS schema:
        - usuario_id: SERIAL (auto-generated)
        - nombre: VARCHAR(100)
        - apellido: VARCHAR(100)
        - numero_contacto: VARCHAR(20)
        - correo_electronico: VARCHAR(100)
        - genero: CHAR(1)
        - fecha_nacimiento: DATE
        - direccion_residencia: VARCHAR(255)
        - numero_cedula: VARCHAR(50)
        - ciudad_nacimiento: VARCHAR(100)
        - departamento_nacimiento: VARCHAR(100)
        - fecha_registro: DATE
        - estado: VARCHAR(50)
        - acepta_terminos: CHAR(1)
        """
        # Generate basic personal info
        gender = random.choice(GENDERS)
        first_name = self.fake.first_name_male() if gender == 'M' else self.fake.first_name_female()
        last_name = self.fake.last_name()

        # Generate birth date (between min_age and max_age)
        today = datetime.now().date()
        min_birth_date = today - timedelta(days=self.config['max_age'] * 365)
        max_birth_date = today - timedelta(days=self.config['min_age'] * 365)
        birth_date = self.random_date_between(min_birth_date, max_birth_date)

        # Generate registration date (between birth date + 16 years and today)
        min_registration = birth_date + timedelta(days=16 * 365)
        registration_date = self.random_date_between(min_registration, today)

        # Colombian location data
        birth_city = random.choice(COLOMBIAN_CITIES)
        birth_department = random.choice(COLOMBIAN_DEPARTMENTS)

        return {
            'nombre': first_name,
            'apellido': last_name,
            'numero_contacto': self.random_phone_number(),
            'correo_electronico': self.random_email(first_name, last_name),
            'genero': gender,
            'fecha_nacimiento': birth_date,
            'direccion_residencia': self.random_address(),
            'numero_cedula': self.random_cedula(),
            'ciudad_nacimiento': birth_city,
            'departamento_nacimiento': birth_department,
            'fecha_registro': registration_date,
            'estado': random.choice(USER_STATES),
            'acepta_terminos': random.choice(ACCEPT_TERMS)
        }

    def generate_batch(self, count=None, **kwargs):
        """Generate multiple user records"""
        if count is None:
            count = self.config['users_count']

        users = []
        for _ in range(count):
            user = self.generate_record(**kwargs)
            users.append(user)

        return users

    def generate_batch_with_ids(self, count=None, start_id=1, **kwargs):
        """Generate batch with explicit IDs for testing"""
        users = self.generate_batch(count, **kwargs)
        for i, user in enumerate(users):
            user['usuario_id'] = start_id + i
        return users

    def validate_record(self, record):
        """Validate that a record meets the schema constraints"""
        required_fields = [
            'nombre', 'apellido', 'numero_contacto', 'correo_electronico',
            'genero', 'fecha_nacimiento', 'direccion_residencia',
            'numero_cedula', 'ciudad_nacimiento', 'departamento_nacimiento',
            'fecha_registro', 'estado', 'acepta_terminos'
        ]

        # Check all required fields are present
        for field in required_fields:
            if field not in record:
                return False, f"Missing field: {field}"

        # Check field lengths
        if len(record['nombre']) > 100:
            return False, "nombre too long"
        if len(record['apellido']) > 100:
            return False, "apellido too long"
        if len(record['numero_contacto']) > 20:
            return False, "numero_contacto too long"
        if len(record['correo_electronico']) > 100:
            return False, "correo_electronico too long"
        if len(record['genero']) != 1:
            return False, "genero must be 1 character"
        if len(record['direccion_residencia']) > 255:
            return False, "direccion_residencia too long"
        if len(record['numero_cedula']) > 50:
            return False, "numero_cedula too long"
        if len(record['ciudad_nacimiento']) > 100:
            return False, "ciudad_nacimiento too long"
        if len(record['departamento_nacimiento']) > 100:
            return False, "departamento_nacimiento too long"
        if len(record['estado']) > 50:
            return False, "estado too long"
        if len(record['acepta_terminos']) != 1:
            return False, "acepta_terminos must be 1 character"

        # Check valid values
        if record['genero'] not in GENDERS:
            return False, f"Invalid genero: {record['genero']}"
        if record['estado'] not in USER_STATES:
            return False, f"Invalid estado: {record['estado']}"
        if record['acepta_terminos'] not in ACCEPT_TERMS:
            return False, f"Invalid acepta_terminos: {record['acepta_terminos']}"

        return True, "Valid"