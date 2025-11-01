#!/usr/bin/env python3
"""
Insert USUARIOS data into database

This script generates and inserts user records into the USUARIOS table.
Run: python scripts/insert_usuarios.py --count 1000
"""

import sys
import os
import time
from datetime import datetime

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import click
except ImportError:
    print("Error: 'click' library not found. Install it with: pip install click")
    sys.exit(1)

from generators.usuarios import UsuariosGenerator
from adapters import get_adapter


@click.command()
@click.option('--count', '-c', default=1000, help='Number of users to generate', type=int)
@click.option('--batch-size', '-b', default=100, help='Batch size for insertion', type=int)
@click.option('--clear', is_flag=True, help='Clear existing data before inserting')
@click.option('--dry-run', is_flag=True, help='Generate data without inserting to database')
@click.option('--verbose', '-v', is_flag=True, help='Show detailed progress')
@click.option('--database', '-d', default='postgresql', help='Database adapter to use (postgresql, sqlserver)', type=str)
def insert_usuarios(count, batch_size, clear, dry_run, verbose, database):
    """Generate and insert USUARIOS data into the database"""

    click.echo(click.style('=== USUARIOS Data Insertion ===\n', fg='cyan', bold=True))

    # Get database adapter
    if not dry_run:
        try:
            db_adapter = get_adapter(database)
            click.echo(f'Using database adapter: {database}')
        except Exception as e:
            click.echo(click.style(f'❌ Failed to load adapter: {e}', fg='red'))
            sys.exit(1)

        # Test database connection
        click.echo('Testing database connection...')
        success, message = db_adapter.test_connection()
        if not success:
            click.echo(click.style(f'❌ Database connection failed: {message}', fg='red'))
            sys.exit(1)
        click.echo(click.style(f'✅ {message}\n', fg='green'))
    else:
        db_adapter = None

    # Initialize generator
    generator = UsuariosGenerator()

    # Clear existing data if requested
    if clear and not dry_run:
        click.echo('Clearing existing USUARIOS data...')
        try:
            db_adapter.clear_table('USUARIOS')
            click.echo(click.style('✅ Table cleared\n', fg='green'))
        except Exception as e:
            click.echo(click.style(f'❌ Error clearing table: {e}', fg='red'))
            sys.exit(1)

    # Show current count
    if not dry_run:
        current_count = db_adapter.count_records('USUARIOS')
        click.echo(f'Current records in USUARIOS: {current_count}')

    click.echo(f'Generating {count} user records...\n')

    # Generate and insert in batches
    start_time = time.time()
    total_inserted = 0
    errors = 0

    try:
        with click.progressbar(
            range(0, count, batch_size),
            label='Inserting users',
            show_pos=True,
            show_percent=True
        ) as bar:
            for i in bar:
                current_batch_size = min(batch_size, count - i)

                # Generate batch
                users = generator.generate_batch(current_batch_size)

                if dry_run:
                    # Just validate in dry-run mode
                    for user in users:
                        is_valid, message = generator.validate_record(user)
                        if not is_valid:
                            errors += 1
                            if verbose:
                                click.echo(f'\n⚠️  Validation error: {message}')
                    total_inserted += len(users)
                else:
                    # Insert into database
                    try:
                        db_adapter.insert_batch(
                            'USUARIOS',
                            users,
                            return_ids=False
                        )
                        total_inserted += current_batch_size

                        if verbose:
                            click.echo(f'\n✅ Inserted batch {i//batch_size + 1}: {current_batch_size} users')

                    except Exception as e:
                        errors += 1
                        click.echo(f'\n❌ Error inserting batch: {e}')
                        if verbose:
                            import traceback
                            traceback.print_exc()

    except KeyboardInterrupt:
        click.echo(click.style('\n\n⚠️  Interrupted by user', fg='yellow'))

    except Exception as e:
        click.echo(click.style(f'\n\n❌ Unexpected error: {e}', fg='red'))
        if verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)

    # Calculate statistics
    end_time = time.time()
    duration = end_time - start_time
    records_per_second = total_inserted / duration if duration > 0 else 0

    # Show final statistics
    click.echo('\n' + '='*50)
    click.echo(click.style('Summary:', fg='cyan', bold=True))
    click.echo(f'  Mode: {"DRY RUN" if dry_run else "INSERT"}')
    click.echo(f'  Total records: {total_inserted}')
    click.echo(f'  Errors: {errors}')
    click.echo(f'  Duration: {duration:.2f} seconds')
    click.echo(f'  Speed: {records_per_second:.2f} records/second')

    if not dry_run:
        final_count = db_adapter.count_records('USUARIOS')
        click.echo(f'  Final count in database: {final_count}')

    click.echo('='*50)

    if errors == 0:
        click.echo(click.style('\n🎉 Completed successfully!', fg='green', bold=True))
    else:
        click.echo(click.style(f'\n⚠️  Completed with {errors} errors', fg='yellow', bold=True))


if __name__ == '__main__':
    insert_usuarios()