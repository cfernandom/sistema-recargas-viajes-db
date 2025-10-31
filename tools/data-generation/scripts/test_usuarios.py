#!/usr/bin/env python3
"""
Test script for USUARIOS generator

This script tests the UsuariosGenerator without inserting into the database.
Run: python scripts/test_usuarios.py
"""

import sys
import os
import json
from datetime import datetime

# Add parent directory to path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from generators.usuarios import UsuariosGenerator
from utils.database import DatabaseConnection


def test_generator():
    """Test the usuarios generator"""
    print("=== Testing USUARIOS Generator ===\n")

    # Initialize generator
    generator = UsuariosGenerator()

    # Test single record generation
    print("1. Testing single record generation...")
    user = generator.generate_record()

    print("Generated user:")
    for key, value in user.items():
        print(f"  {key}: {value}")

    # Test validation
    is_valid, message = generator.validate_record(user)
    print(f"\nValidation: {'✅ PASS' if is_valid else '❌ FAIL'} - {message}")

    # Test batch generation
    print(f"\n2. Testing batch generation (5 users)...")
    users = generator.generate_batch(5)
    print(f"Generated {len(users)} users")

    for i, user in enumerate(users, 1):
        is_valid, message = generator.validate_record(user)
        status = '✅' if is_valid else '❌'
        print(f"  User {i}: {status} {user['nombre']} {user['apellido']}")

    # Test database connection (without inserting)
    print(f"\n3. Testing database connection...")
    success, message = DatabaseConnection.test_connection()
    print(f"Database connection: {'✅ PASS' if success else '❌ FAIL'} - {message}")

    return users


def save_sample_data(users, filename="sample_usuarios.json"):
    """Save sample data to JSON file for inspection"""
    # Convert dates to strings for JSON serialization
    json_users = []
    for user in users:
        json_user = {}
        for key, value in user.items():
            if hasattr(value, 'isoformat'):  # datetime/date objects
                json_user[key] = value.isoformat()
            else:
                json_user[key] = value
        json_users.append(json_user)

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(json_users, f, indent=2, ensure_ascii=False)

    print(f"\n4. Sample data saved to: {filename}")


def main():
    """Main test function"""
    try:
        users = test_generator()
        save_sample_data(users)
        print(f"\n🎉 All tests completed successfully!")

    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()