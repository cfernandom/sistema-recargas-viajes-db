#!/usr/bin/env python3
"""
Master script for generating all data

This script generates data for all tables in the correct order,
respecting dependencies between tables.

Run: python scripts/generate_all.py --profile medium --database postgresql
"""

import sys
import os
import time
from datetime import datetime
from collections import defaultdict

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import click
except ImportError:
    print("Error: 'click' library not found. Install it with: pip install click")
    sys.exit(1)

from adapters import get_adapter, list_adapters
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
from utils.profiles import load_profile


class DataGenerationOrchestrator:
    """Orchestrates data generation for all tables"""

    def __init__(self, database_adapter, profile_config, verbose=False):
        """
        Initialize orchestrator

        Args:
            database_adapter: Database adapter instance
            profile_config: Profile configuration dict
            verbose: Show detailed output
        """
        self.db = database_adapter
        self.config = profile_config
        self.verbose = verbose
        self.stats = defaultdict(lambda: {'count': 0, 'duration': 0})
        self.generated_ids = {}  # Store generated IDs for dependent tables

    def log(self, message, level='info'):
        """Log message if verbose mode is enabled"""
        if self.verbose:
            prefix = {
                'info': '  ℹ️ ',
                'success': '  ✅',
                'error': '  ❌',
                'warning': '  ⚠️ '
            }.get(level, '  ')
            click.echo(f"{prefix} {message}")

    def generate_usuarios(self):
        """Step 1: Generate USUARIOS"""
        table_name = 'USUARIOS'
        click.echo(f"\n[1/9] Generating {table_name}...")

        config = self.config['tables'].get('usuarios', {})
        count = config.get('count', 1000)

        start_time = time.time()
        generator = UsuariosGenerator()
        usuarios = generator.generate_batch(count)

        # Insert and get IDs
        self.log(f"Inserting {len(usuarios)} users...")
        ids = self.db.insert_batch(table_name, usuarios, return_ids=True)
        self.generated_ids['usuario_ids'] = ids

        duration = time.time() - start_time
        self.stats[table_name]['count'] = len(usuarios)
        self.stats[table_name]['duration'] = duration

        click.echo(f"✅ {table_name}: {len(usuarios)} records in {duration:.2f}s")

    def generate_tarjetas(self):
        """Step 2: Generate TARJETAS (depends on USUARIOS)"""
        table_name = 'TARJETAS'
        click.echo(f"\n[2/9] Generating {table_name}...")

        if 'usuario_ids' not in self.generated_ids:
            click.echo("⚠️  Skipping TARJETAS: No usuarios generated")
            return

        start_time = time.time()

        # Fetch user registration dates from database
        self.log("Fetching user registration dates...")
        try:
            query = "SELECT usuario_id, fecha_registro FROM USUARIOS WHERE usuario_id IN (" + \
                    ",".join(str(uid) for uid in self.generated_ids['usuario_ids']) + ")"
            result = self.db.execute_raw(query)

            users_data = {}
            if result:
                for row in result:
                    if isinstance(row, tuple):
                        uid, fecha_reg = row
                    else:
                        uid = row.get('usuario_id')
                        fecha_reg = row.get('fecha_registro')
                    users_data[uid] = {'fecha_registro': fecha_reg}
            self.log(f"Fetched registration dates for {len(users_data)} users")
        except Exception as e:
            self.log(f"Warning: Could not fetch user dates: {e}", level='warning')
            users_data = None

        generator = TarjetasGenerator()
        tarjetas = generator.generate_for_users(self.generated_ids['usuario_ids'], users_data)

        self.log(f"Inserting {len(tarjetas)} cards...")
        ids = self.db.insert_batch(table_name, tarjetas, return_ids=True)
        self.generated_ids['tarjeta_ids'] = ids

        duration = time.time() - start_time
        self.stats[table_name]['count'] = len(tarjetas)
        self.stats[table_name]['duration'] = duration

        click.echo(f"✅ {table_name}: {len(tarjetas)} records in {duration:.2f}s")

    def generate_estaciones(self):
        """Step 3: Generate ESTACIONES (depends on LOCALIDADES)"""
        table_name = 'ESTACIONES'
        click.echo(f"\n[3/9] Generating {table_name}...")

        # Get existing localidad IDs from database
        self.log("Fetching LOCALIDADES from database...")
        try:
            # Query to get localidad IDs
            result = self.db.execute_raw("SELECT localidad_id FROM LOCALIDADES")
            if result:
                localidad_ids = [row[0] if isinstance(row, tuple) else row['localidad_id'] for row in result]
            else:
                localidad_ids = list(range(1, 21))  # Default: 20 localities
        except:
            localidad_ids = list(range(1, 21))  # Fallback

        start_time = time.time()
        generator = EstacionesGenerator()
        estaciones = generator.generate_for_localidades(localidad_ids)

        self.log(f"Inserting {len(estaciones)} stations...")
        ids = self.db.insert_batch(table_name, estaciones, return_ids=True)
        self.generated_ids['estacion_ids'] = ids

        duration = time.time() - start_time
        self.stats[table_name]['count'] = len(estaciones)
        self.stats[table_name]['duration'] = duration

        click.echo(f"✅ {table_name}: {len(estaciones)} records in {duration:.2f}s")

    def generate_puntos_recarga(self):
        """Step 4: Generate PUNTOS_RECARGA (depends on LOCALIDADES)"""
        table_name = 'PUNTOS_RECARGA'
        click.echo(f"\n[4/9] Generating {table_name}...")

        # Get existing localidad IDs
        self.log("Fetching LOCALIDADES from database...")
        try:
            result = self.db.execute_raw("SELECT localidad_id FROM LOCALIDADES")
            if result:
                localidad_ids = [row[0] if isinstance(row, tuple) else row['localidad_id'] for row in result]
            else:
                localidad_ids = list(range(1, 21))
        except:
            localidad_ids = list(range(1, 21))

        start_time = time.time()
        generator = PuntosRecargaGenerator()
        puntos = generator.generate_for_localidades(localidad_ids)

        self.log(f"Inserting {len(puntos)} recharge points...")
        ids = self.db.insert_batch(table_name, puntos, return_ids=True)
        self.generated_ids['punto_recarga_ids'] = ids

        duration = time.time() - start_time
        self.stats[table_name]['count'] = len(puntos)
        self.stats[table_name]['duration'] = duration

        click.echo(f"✅ {table_name}: {len(puntos)} records in {duration:.2f}s")

    def generate_tarjetas_subsidios(self):
        """Step 5: Generate TARJETAS_SUBSIDIOS (depends on TARJETAS + SUBSIDIOS)"""
        table_name = 'TARJETAS_SUBSIDIOS'
        click.echo(f"\n[5/9] Generating {table_name}...")

        if 'tarjeta_ids' not in self.generated_ids:
            click.echo("⚠️  Skipping TARJETAS_SUBSIDIOS: No tarjetas generated")
            return

        # Get existing subsidio IDs with their types
        self.log("Fetching SUBSIDIOS from database...")
        try:
            result = self.db.execute_raw("SELECT subsidio_id, tipo, descripcion FROM SUBSIDIOS")
            subsidios_info = {}
            if result:
                for row in result:
                    if isinstance(row, tuple):
                        sid, tipo, desc = row
                    else:
                        sid = row.get('subsidio_id')
                        tipo = row.get('tipo')
                        desc = row.get('descripcion')
                    subsidios_info[sid] = {'tipo': tipo, 'descripcion': desc}
            else:
                subsidios_info = {
                    1: {'tipo': 'estudiantil', 'descripcion': 'Descuento para estudiantes de instituciones educativas'},
                    2: {'tipo': 'adulto_mayor', 'descripcion': 'Descuento para personas mayores de 60 años'},
                    3: {'tipo': 'discapacidad', 'descripcion': 'Descuento para personas con discapacidad certificada'}
                }
        except:
            subsidios_info = {
                1: {'tipo': 'estudiantil', 'descripcion': 'Descuento para estudiantes de instituciones educativas'},
                2: {'tipo': 'adulto_mayor', 'descripcion': 'Descuento para personas mayores de 60 años'},
                3: {'tipo': 'discapacidad', 'descripcion': 'Descuento para personas con discapacidad certificada'}
            }

        # Fetch card data with user age
        self.log("Fetching card and user data...")
        try:
            query = """
                SELECT t.tarjeta_id, t.usuario_id, t.fecha_adquisicion, u.fecha_nacimiento
                FROM TARJETAS t
                JOIN USUARIOS u ON t.usuario_id = u.usuario_id
                WHERE t.tarjeta_id IN (""" + ",".join(str(tid) for tid in self.generated_ids['tarjeta_ids']) + ")"
            result = self.db.execute_raw(query)

            tarjetas_data = {}
            if result:
                for row in result:
                    if isinstance(row, tuple):
                        tid, uid, fecha_adq, fecha_nac = row
                    else:
                        tid = row.get('tarjeta_id')
                        uid = row.get('usuario_id')
                        fecha_adq = row.get('fecha_adquisicion')
                        fecha_nac = row.get('fecha_nacimiento')
                    tarjetas_data[tid] = {
                        'usuario_id': uid,
                        'fecha_adquisicion': fecha_adq,
                        'fecha_nacimiento': fecha_nac
                    }
            self.log(f"Fetched data for {len(tarjetas_data)} cards")
        except Exception as e:
            self.log(f"Warning: Could not fetch card/user data: {e}", level='warning')
            tarjetas_data = None

        start_time = time.time()
        generator = TarjetasSubsidiosGenerator()
        asignaciones = generator.generate_for_tarjetas(
            self.generated_ids['tarjeta_ids'],
            subsidios_info,
            tarjetas_data
        )

        self.log(f"Inserting {len(asignaciones)} subsidy assignments...")
        self.db.insert_batch(table_name, asignaciones, return_ids=False)

        duration = time.time() - start_time
        self.stats[table_name]['count'] = len(asignaciones)
        self.stats[table_name]['duration'] = duration

        click.echo(f"✅ {table_name}: {len(asignaciones)} records in {duration:.2f}s")

    def generate_rutas(self):
        """Step 6: Generate RUTAS (depends on ESTACIONES)"""
        table_name = 'RUTAS'
        click.echo(f"\n[6/9] Generating {table_name}...")

        if 'estacion_ids' not in self.generated_ids:
            click.echo("⚠️  Skipping RUTAS: No estaciones generated")
            return

        config = self.config['tables'].get('rutas', {})
        count = config.get('count', 50)

        # Fetch station coordinates from database
        self.log("Fetching station coordinates...")
        try:
            query = "SELECT estacion_id, latitud, longitud FROM ESTACIONES WHERE estacion_id IN (" + \
                    ",".join(str(eid) for eid in self.generated_ids['estacion_ids']) + ")"
            result = self.db.execute_raw(query)

            estaciones_data = {}
            if result:
                for row in result:
                    if isinstance(row, tuple):
                        eid, lat, lon = row
                    else:
                        eid = row.get('estacion_id')
                        lat = row.get('latitud')
                        lon = row.get('longitud')
                    estaciones_data[eid] = {'latitud': lat, 'longitud': lon}
            self.log(f"Fetched coordinates for {len(estaciones_data)} stations")
        except Exception as e:
            self.log(f"Warning: Could not fetch station coordinates: {e}", level='warning')
            estaciones_data = None

        start_time = time.time()
        generator = RutasGenerator()
        rutas = generator.generate_from_estaciones(
            self.generated_ids['estacion_ids'],
            count,
            estaciones_data
        )

        self.log(f"Inserting {len(rutas)} routes...")
        ids = self.db.insert_batch(table_name, rutas, return_ids=True)
        self.generated_ids['ruta_ids'] = ids

        duration = time.time() - start_time
        self.stats[table_name]['count'] = len(rutas)
        self.stats[table_name]['duration'] = duration

        click.echo(f"✅ {table_name}: {len(rutas)} records in {duration:.2f}s")

    def generate_estaciones_intermedias(self):
        """Step 7: Generate ESTACIONES_INTERMEDIAS (depends on RUTAS + ESTACIONES)"""
        table_name = 'ESTACIONES_INTERMEDIAS'
        click.echo(f"\n[7/9] Generating {table_name}...")

        if 'ruta_ids' not in self.generated_ids or 'estacion_ids' not in self.generated_ids:
            click.echo("⚠️  Skipping ESTACIONES_INTERMEDIAS: Missing rutas or estaciones")
            return

        start_time = time.time()
        generator = EstacionesIntermediasGenerator()
        intermedias = generator.generate_for_rutas(
            self.generated_ids['ruta_ids'],
            self.generated_ids['estacion_ids']
        )

        self.log(f"Inserting {len(intermedias)} intermediate stations...")
        self.db.insert_batch(table_name, intermedias, return_ids=False)

        duration = time.time() - start_time
        self.stats[table_name]['count'] = len(intermedias)
        self.stats[table_name]['duration'] = duration

        click.echo(f"✅ {table_name}: {len(intermedias)} records in {duration:.2f}s")

    def generate_recargas(self):
        """Step 8: Generate RECARGAS (depends on TARJETAS + PUNTOS_RECARGA + METODOS_PAGO)"""
        table_name = 'RECARGAS'
        click.echo(f"\n[8/9] Generating {table_name}...")

        if 'tarjeta_ids' not in self.generated_ids or 'punto_recarga_ids' not in self.generated_ids:
            click.echo("⚠️  Skipping RECARGAS: Missing tarjetas or puntos_recarga")
            return

        # Get existing metodo_pago IDs
        self.log("Fetching METODOS_PAGO from database...")
        try:
            result = self.db.execute_raw("SELECT metodo_pago_id FROM METODOS_PAGO")
            if result:
                metodo_pago_ids = [row[0] if isinstance(row, tuple) else row['metodo_pago_id'] for row in result]
            else:
                metodo_pago_ids = [1, 2, 3, 4]
        except:
            metodo_pago_ids = [1, 2, 3, 4]

        # Fetch card acquisition dates from database
        self.log("Fetching card acquisition dates...")
        try:
            query = "SELECT tarjeta_id, fecha_adquisicion FROM TARJETAS WHERE tarjeta_id IN (" + \
                    ",".join(str(tid) for tid in self.generated_ids['tarjeta_ids']) + ")"
            result = self.db.execute_raw(query)

            tarjetas_data = {}
            if result:
                for row in result:
                    if isinstance(row, tuple):
                        tid, fecha_adq = row
                    else:
                        tid = row.get('tarjeta_id')
                        fecha_adq = row.get('fecha_adquisicion')
                    tarjetas_data[tid] = {'fecha_adquisicion': fecha_adq}
            self.log(f"Fetched acquisition dates for {len(tarjetas_data)} cards")
        except Exception as e:
            self.log(f"Warning: Could not fetch card dates: {e}", level='warning')
            tarjetas_data = None

        start_time = time.time()
        generator = RecargasGenerator()
        recargas = generator.generate_for_tarjetas(
            self.generated_ids['tarjeta_ids'],
            self.generated_ids['punto_recarga_ids'],
            metodo_pago_ids,
            tarjetas_data
        )

        self.log(f"Inserting {len(recargas)} recharges...")
        self.db.insert_batch(table_name, recargas, return_ids=False)

        duration = time.time() - start_time
        self.stats[table_name]['count'] = len(recargas)
        self.stats[table_name]['duration'] = duration

        click.echo(f"✅ {table_name}: {len(recargas)} records in {duration:.2f}s")

    def generate_viajes(self):
        """Step 9: Generate VIAJES (depends on TARJETAS + ESTACIONES + TARIFAS)"""
        table_name = 'VIAJES'
        click.echo(f"\n[9/9] Generating {table_name}...")

        if 'tarjeta_ids' not in self.generated_ids or 'estacion_ids' not in self.generated_ids:
            click.echo("⚠️  Skipping VIAJES: Missing tarjetas or estaciones")
            return

        # Get existing tarifa IDs
        self.log("Fetching TARIFAS from database...")
        try:
            result = self.db.execute_raw("SELECT tarifa_id FROM TARIFAS")
            if result:
                tarifa_ids = [row[0] if isinstance(row, tuple) else row['tarifa_id'] for row in result]
            else:
                tarifa_ids = list(range(1, 11))
        except:
            tarifa_ids = list(range(1, 11))

        # Fetch card acquisition dates from database
        self.log("Fetching card acquisition dates...")
        try:
            query = "SELECT tarjeta_id, fecha_adquisicion FROM TARJETAS WHERE tarjeta_id IN (" + \
                    ",".join(str(tid) for tid in self.generated_ids['tarjeta_ids']) + ")"
            result = self.db.execute_raw(query)

            tarjetas_data = {}
            if result:
                for row in result:
                    if isinstance(row, tuple):
                        tid, fecha_adq = row
                    else:
                        tid = row.get('tarjeta_id')
                        fecha_adq = row.get('fecha_adquisicion')
                    tarjetas_data[tid] = {'fecha_adquisicion': fecha_adq}
            self.log(f"Fetched acquisition dates for {len(tarjetas_data)} cards")
        except Exception as e:
            self.log(f"Warning: Could not fetch card dates: {e}", level='warning')
            tarjetas_data = None

        start_time = time.time()
        generator = ViajesGenerator()
        viajes = generator.generate_for_tarjetas(
            self.generated_ids['tarjeta_ids'],
            self.generated_ids['estacion_ids'],
            tarifa_ids,
            tarjetas_data
        )

        self.log(f"Inserting {len(viajes)} trips...")
        self.db.insert_batch(table_name, viajes, return_ids=False)

        duration = time.time() - start_time
        self.stats[table_name]['count'] = len(viajes)
        self.stats[table_name]['duration'] = duration

        click.echo(f"✅ {table_name}: {len(viajes)} records in {duration:.2f}s")

    def run_all(self):
        """Execute all generation steps in order"""
        steps = [
            self.generate_usuarios,
            self.generate_tarjetas,
            self.generate_estaciones,
            self.generate_puntos_recarga,
            self.generate_tarjetas_subsidios,
            self.generate_rutas,
            self.generate_estaciones_intermedias,
            self.generate_recargas,
            self.generate_viajes,
        ]

        for step in steps:
            try:
                step()
            except Exception as e:
                click.echo(click.style(f"\n❌ Error in {step.__name__}: {e}", fg='red'))
                if self.verbose:
                    import traceback
                    traceback.print_exc()
                raise

    def print_summary(self, total_duration):
        """Print final summary"""
        click.echo('\n' + '='*60)
        click.echo(click.style('SUMMARY', fg='cyan', bold=True))
        click.echo('='*60)

        total_records = sum(s['count'] for s in self.stats.values())
        click.echo(f"Total records generated: {total_records:,}")
        click.echo(f"Total duration: {total_duration:.2f}s")
        if total_duration > 0:
            click.echo(f"Average speed: {total_records/total_duration:.2f} records/second")

        click.echo('\nBy table:')
        for table, stats in sorted(self.stats.items()):
            click.echo(f"  {table:25} {stats['count']:>6,} records  ({stats['duration']:.2f}s)")

        click.echo('='*60)


@click.command()
@click.option('--profile', '-p', default='medium', help='Profile to use (small, medium, large)')
@click.option('--database', '-d', default='postgresql', help='Database adapter (postgresql, sqlserver)')
@click.option('--clear-all', is_flag=True, help='Clear all existing data before generating')
@click.option('--verbose', '-v', is_flag=True, help='Show detailed progress')
def generate_all(profile, database, clear_all, verbose):
    """Generate data for all tables using specified profile and database"""

    click.echo(click.style('═'*60, fg='cyan'))
    click.echo(click.style('  DATA GENERATION MASTER SCRIPT', fg='cyan', bold=True))
    click.echo(click.style('═'*60, fg='cyan'))
    click.echo()

    # Load profile
    click.echo(f"Loading profile: {profile}")
    try:
        profile_config = load_profile(profile)
        click.echo(f"✅ Profile loaded: {profile_config.get('description', 'No description')}")
    except Exception as e:
        click.echo(click.style(f"❌ Failed to load profile '{profile}': {e}", fg='red'))
        sys.exit(1)

    # Get database adapter
    click.echo(f"\nConnecting to database: {database}")
    try:
        db_adapter = get_adapter(database)
        success, message = db_adapter.test_connection()
        if not success:
            click.echo(click.style(f"❌ Database connection failed: {message}", fg='red'))
            sys.exit(1)
        click.echo(f"✅ {message}")
    except Exception as e:
        click.echo(click.style(f"❌ Failed to get database adapter: {e}", fg='red'))
        sys.exit(1)

    # Clear all data if requested
    if clear_all:
        click.echo(click.style('\n⚠️  WARNING: Clearing all existing data!', fg='yellow', bold=True))
        if click.confirm('Are you sure you want to delete all data?'):
            tables = [
                'VIAJES', 'RECARGAS', 'ESTACIONES_INTERMEDIAS', 'RUTAS',
                'TARJETAS_SUBSIDIOS', 'PUNTOS_RECARGA', 'ESTACIONES',
                'TARJETAS', 'USUARIOS'
            ]
            for table in tables:
                try:
                    click.echo(f"  Clearing {table}...")
                    db_adapter.clear_table(table)
                except Exception as e:
                    click.echo(f"  ⚠️  Could not clear {table}: {e}")
            click.echo("✅ All data cleared")
        else:
            click.echo("Operation cancelled")
            sys.exit(0)

    # Run generation
    click.echo(click.style('\n🚀 Starting data generation...', fg='green', bold=True))
    start_time = time.time()

    orchestrator = DataGenerationOrchestrator(db_adapter, profile_config, verbose)

    try:
        orchestrator.run_all()
        total_duration = time.time() - start_time
        orchestrator.print_summary(total_duration)
        click.echo(click.style('\n🎉 Data generation completed successfully!', fg='green', bold=True))
        return 0

    except KeyboardInterrupt:
        click.echo(click.style('\n\n⚠️  Interrupted by user', fg='yellow'))
        return 1

    except Exception as e:
        click.echo(click.style(f'\n\n❌ Generation failed: {e}', fg='red'))
        if verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(generate_all())
