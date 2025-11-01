"""
Tests for all data generators

Run with: python -m pytest tests/test_generators.py -v
Or: python scripts/run_tests.py
"""

import sys
import os
from datetime import datetime, date

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from generators import (
    UsuariosGenerator,
    TarjetasGenerator,
    EstacionesGenerator,
    PuntosRecargaGenerator,
    TarjetasSubsidiosGenerator,
    RutasGenerator,
    EstacionesIntermediasGenerator,
    RecargasGenerator,
    ViajesGenerator
)


class TestUsuariosGenerator:
    """Tests for UsuariosGenerator"""

    def setup_method(self):
        """Setup test fixtures"""
        self.generator = UsuariosGenerator()

    def test_generate_record(self):
        """Test single record generation"""
        user = self.generator.generate_record()

        # Check all required fields exist
        required_fields = [
            'nombre', 'apellido', 'numero_contacto', 'correo_electronico',
            'genero', 'fecha_nacimiento', 'direccion_residencia',
            'numero_cedula', 'ciudad_nacimiento', 'departamento_nacimiento',
            'fecha_registro', 'estado', 'acepta_terminos'
        ]
        for field in required_fields:
            assert field in user, f"Missing field: {field}"

        # Check field types
        assert isinstance(user['nombre'], str)
        assert isinstance(user['apellido'], str)
        assert isinstance(user['numero_contacto'], str)
        assert isinstance(user['correo_electronico'], str)
        assert isinstance(user['genero'], str)
        assert isinstance(user['fecha_nacimiento'], date)
        assert isinstance(user['fecha_registro'], date)

        # Check field values
        assert user['genero'] in ['M', 'F']
        assert user['acepta_terminos'] in ['S', 'N']
        assert '@' in user['correo_electronico']
        assert len(user['numero_cedula']) == 8

    def test_validate_record(self):
        """Test record validation"""
        user = self.generator.generate_record()
        is_valid, message = self.generator.validate_record(user)
        assert is_valid, f"Validation failed: {message}"

    def test_generate_batch(self):
        """Test batch generation"""
        users = self.generator.generate_batch(10)
        assert len(users) == 10
        for user in users:
            is_valid, _ = self.generator.validate_record(user)
            assert is_valid


class TestTarjetasGenerator:
    """Tests for TarjetasGenerator"""

    def setup_method(self):
        """Setup test fixtures"""
        self.generator = TarjetasGenerator()

    def test_generate_record(self):
        """Test single record generation"""
        tarjeta = self.generator.generate_record(usuario_id=1)

        # Check all required fields
        required_fields = ['usuario_id', 'fecha_adquisicion', 'estado', 'fecha_actualizacion']
        for field in required_fields:
            assert field in tarjeta, f"Missing field: {field}"

        assert tarjeta['usuario_id'] == 1
        assert isinstance(tarjeta['fecha_adquisicion'], date)
        assert isinstance(tarjeta['fecha_actualizacion'], date)

    def test_validate_record(self):
        """Test record validation"""
        tarjeta = self.generator.generate_record(usuario_id=1)
        is_valid, message = self.generator.validate_record(tarjeta)
        assert is_valid, f"Validation failed: {message}"

    def test_generate_for_users(self):
        """Test generation for multiple users"""
        user_ids = [1, 2, 3, 4, 5]
        tarjetas = self.generator.generate_for_users(user_ids)

        assert len(tarjetas) >= 5  # At least 1 card per user
        assert len(tarjetas) <= 15  # At most 3 cards per user

        # Check all tarjetas belong to the user list
        for tarjeta in tarjetas:
            assert tarjeta['usuario_id'] in user_ids


class TestEstacionesGenerator:
    """Tests for EstacionesGenerator"""

    def setup_method(self):
        """Setup test fixtures"""
        self.generator = EstacionesGenerator()

    def test_generate_record(self):
        """Test single record generation"""
        estacion = self.generator.generate_record(localidad_id=1, localidad_nombre="Usaquén")

        required_fields = ['nombre', 'direccion', 'localidad_id', 'latitud', 'longitud']
        for field in required_fields:
            assert field in estacion, f"Missing field: {field}"

        assert estacion['localidad_id'] == 1
        assert 'Usaquén' in estacion['nombre']
        assert isinstance(estacion['latitud'], float)
        assert isinstance(estacion['longitud'], float)

    def test_validate_record(self):
        """Test record validation"""
        estacion = self.generator.generate_record(localidad_id=1)
        is_valid, message = self.generator.validate_record(estacion)
        assert is_valid, f"Validation failed: {message}"

    def test_coordinate_ranges(self):
        """Test that coordinates are within Bogotá"""
        estacion = self.generator.generate_record(localidad_id=1)
        assert 3.5 <= estacion['latitud'] <= 5.5
        assert -75.5 <= estacion['longitud'] <= -73.5


class TestPuntosRecargaGenerator:
    """Tests for PuntosRecargaGenerator"""

    def setup_method(self):
        """Setup test fixtures"""
        self.generator = PuntosRecargaGenerator()

    def test_generate_record(self):
        """Test single record generation"""
        punto = self.generator.generate_record(localidad_id=1)

        required_fields = ['direccion', 'latitud', 'longitud', 'tipo', 'estado', 'localidad_id']
        for field in required_fields:
            assert field in punto, f"Missing field: {field}"

        assert punto['tipo'] in ['físico', 'virtual']
        assert punto['estado'] in ['activo', 'inactivo']

    def test_validate_record(self):
        """Test record validation"""
        punto = self.generator.generate_record(localidad_id=1)
        is_valid, message = self.generator.validate_record(punto)
        assert is_valid, f"Validation failed: {message}"

    def test_generate_for_localidades(self):
        """Test generation for multiple localities"""
        localidad_ids = [1, 2, 3]
        puntos = self.generator.generate_for_localidades(localidad_ids)

        # Should generate 5 points per locality (default config)
        assert len(puntos) == 15


class TestTarjetasSubsidiosGenerator:
    """Tests for TarjetasSubsidiosGenerator"""

    def setup_method(self):
        """Setup test fixtures"""
        self.generator = TarjetasSubsidiosGenerator()

    def test_generate_record(self):
        """Test single record generation"""
        asignacion = self.generator.generate_record(tarjeta_id=1, subsidio_id=1)

        required_fields = ['tarjeta_id', 'subsidio_id', 'fecha_asignacion', 'fecha_expiracion', 'observaciones']
        for field in required_fields:
            assert field in asignacion, f"Missing field: {field}"

        assert asignacion['fecha_expiracion'] >= asignacion['fecha_asignacion']

    def test_validate_record(self):
        """Test record validation"""
        asignacion = self.generator.generate_record(tarjeta_id=1, subsidio_id=1)
        is_valid, message = self.generator.validate_record(asignacion)
        assert is_valid, f"Validation failed: {message}"


class TestRutasGenerator:
    """Tests for RutasGenerator"""

    def setup_method(self):
        """Setup test fixtures"""
        self.generator = RutasGenerator()

    def test_generate_record(self):
        """Test single record generation"""
        ruta = self.generator.generate_record(estacion_origen_id=1, estacion_destino_id=2)

        assert ruta['estacion_origen_id'] == 1
        assert ruta['estacion_destino_id'] == 2

    def test_validate_record(self):
        """Test record validation"""
        ruta = self.generator.generate_record(estacion_origen_id=1, estacion_destino_id=2)
        is_valid, message = self.generator.validate_record(ruta)
        assert is_valid, f"Validation failed: {message}"

    def test_origen_different_from_destino(self):
        """Test that origin and destination are different"""
        estacion_ids = [1, 2, 3, 4, 5]
        rutas = self.generator.generate_from_estaciones(estacion_ids, count=10)

        for ruta in rutas:
            assert ruta['estacion_origen_id'] != ruta['estacion_destino_id']

    def test_no_duplicate_routes(self):
        """Test that routes are unique"""
        estacion_ids = list(range(1, 21))  # 20 stations
        rutas = self.generator.generate_from_estaciones(estacion_ids, count=30)

        route_pairs = [(r['estacion_origen_id'], r['estacion_destino_id']) for r in rutas]
        assert len(route_pairs) == len(set(route_pairs)), "Found duplicate routes"


class TestEstacionesIntermediasGenerator:
    """Tests for EstacionesIntermediasGenerator"""

    def setup_method(self):
        """Setup test fixtures"""
        self.generator = EstacionesIntermediasGenerator()

    def test_generate_record(self):
        """Test single record generation"""
        intermedia = self.generator.generate_record(estacion_id=3, ruta_id=1)

        assert intermedia['estacion_id'] == 3
        assert intermedia['ruta_id'] == 1

    def test_validate_record(self):
        """Test record validation"""
        intermedia = self.generator.generate_record(estacion_id=3, ruta_id=1)
        is_valid, message = self.generator.validate_record(intermedia)
        assert is_valid, f"Validation failed: {message}"


class TestRecargasGenerator:
    """Tests for RecargasGenerator"""

    def setup_method(self):
        """Setup test fixtures"""
        self.generator = RecargasGenerator()

    def test_generate_record(self):
        """Test single record generation"""
        recarga = self.generator.generate_record(
            tarjeta_id=1,
            punto_recarga_id=1,
            metodo_pago_id=1
        )

        required_fields = ['fecha_hora', 'monto', 'estado', 'metodo_pago_id', 'punto_recarga_id', 'tarjeta_id']
        for field in required_fields:
            assert field in recarga, f"Missing field: {field}"

        assert isinstance(recarga['fecha_hora'], datetime)
        assert recarga['estado'] in ['pendiente', 'completada', 'fallida']
        assert recarga['monto'] >= 5000
        assert recarga['monto'] <= 50000

    def test_validate_record(self):
        """Test record validation"""
        recarga = self.generator.generate_record(
            tarjeta_id=1,
            punto_recarga_id=1,
            metodo_pago_id=1
        )
        is_valid, message = self.generator.validate_record(recarga)
        assert is_valid, f"Validation failed: {message}"


class TestViajesGenerator:
    """Tests for ViajesGenerator"""

    def setup_method(self):
        """Setup test fixtures"""
        self.generator = ViajesGenerator()

    def test_generate_record(self):
        """Test single record generation"""
        viaje = self.generator.generate_record(
            tarjeta_id=1,
            estacion_id=1,
            tarifa_id=1
        )

        required_fields = ['estacion_abordaje_id', 'fecha', 'tarifa_id', 'tarjeta_id']
        for field in required_fields:
            assert field in viaje, f"Missing field: {field}"

        assert isinstance(viaje['fecha'], date)

    def test_validate_record(self):
        """Test record validation"""
        viaje = self.generator.generate_record(
            tarjeta_id=1,
            estacion_id=1,
            tarifa_id=1
        )
        is_valid, message = self.generator.validate_record(viaje)
        assert is_valid, f"Validation failed: {message}"


# Integration tests
class TestIntegration:
    """Integration tests for generator workflows"""

    def test_full_workflow(self):
        """Test complete data generation workflow"""
        # 1. Generate users
        usuarios_gen = UsuariosGenerator()
        usuarios = usuarios_gen.generate_batch(10)
        assert len(usuarios) == 10

        # 2. Generate cards for users
        user_ids = list(range(1, 11))
        tarjetas_gen = TarjetasGenerator()
        tarjetas = tarjetas_gen.generate_for_users(user_ids)
        assert len(tarjetas) >= 10

        # 3. Generate stations
        localidad_ids = list(range(1, 6))
        estaciones_gen = EstacionesGenerator()
        estaciones = estaciones_gen.generate_for_localidades(localidad_ids)
        assert len(estaciones) > 0

        # 4. Generate routes
        estacion_ids = list(range(1, len(estaciones) + 1))
        rutas_gen = RutasGenerator()
        rutas = rutas_gen.generate_from_estaciones(estacion_ids, count=10)
        assert len(rutas) <= 10

        print(f"✅ Generated: {len(usuarios)} users, {len(tarjetas)} cards, {len(estaciones)} stations, {len(rutas)} routes")

    def test_data_consistency(self):
        """Test that generated data maintains consistency"""
        # Generate a card with user's registration date
        from datetime import timedelta
        today = datetime.now().date()
        fecha_registro = today - timedelta(days=365)  # 1 year ago
        tarjetas_gen = TarjetasGenerator()

        tarjeta = tarjetas_gen.generate_record(
            usuario_id=1,
            fecha_registro_usuario=fecha_registro
        )

        # Card acquisition should be on or after user registration
        assert tarjeta['fecha_adquisicion'] >= fecha_registro
        assert tarjeta['fecha_adquisicion'] <= today
