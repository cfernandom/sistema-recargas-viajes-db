#!/usr/bin/env python3
"""
Master test runner for all generators

Run: python scripts/run_tests.py
"""

import sys
import os
import traceback
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import test classes
from tests.test_generators import (
    TestUsuariosGenerator,
    TestTarjetasGenerator,
    TestEstacionesGenerator,
    TestPuntosRecargaGenerator,
    TestTarjetasSubsidiosGenerator,
    TestRutasGenerator,
    TestEstacionesIntermediasGenerator,
    TestRecargasGenerator,
    TestViajesGenerator,
    TestIntegration
)


def run_test_class(test_class, verbose=False):
    """
    Run all tests in a test class

    Args:
        test_class: Test class to run
        verbose: Show detailed output

    Returns:
        Tuple of (passed, failed, total)
    """
    test_instance = test_class()
    test_methods = [method for method in dir(test_instance) if method.startswith('test_')]

    passed = 0
    failed = 0
    errors = []

    for method_name in test_methods:
        try:
            # Setup
            if hasattr(test_instance, 'setup_method'):
                test_instance.setup_method()

            # Run test
            method = getattr(test_instance, method_name)
            method()

            # Teardown
            if hasattr(test_instance, 'teardown_method'):
                test_instance.teardown_method()

            passed += 1
            if verbose:
                print(f"  ✅ {method_name}")

        except AssertionError as e:
            failed += 1
            error_msg = str(e) if str(e) else "Assertion failed"
            errors.append((method_name, error_msg))
            if verbose:
                print(f"  ❌ {method_name}: {error_msg}")

        except Exception as e:
            failed += 1
            error_msg = f"{type(e).__name__}: {e}"
            errors.append((method_name, error_msg))
            if verbose:
                print(f"  ❌ {method_name}: {error_msg}")
                traceback.print_exc()

    return passed, failed, len(test_methods), errors


def main():
    """Run all tests"""
    print("╔═══════════════════════════════════════════════╗")
    print("║      Data Generators Test Suite              ║")
    print("╚═══════════════════════════════════════════════╝\n")

    start_time = datetime.now()

    test_classes = [
        ("USUARIOS Generator", TestUsuariosGenerator),
        ("TARJETAS Generator", TestTarjetasGenerator),
        ("ESTACIONES Generator", TestEstacionesGenerator),
        ("PUNTOS_RECARGA Generator", TestPuntosRecargaGenerator),
        ("TARJETAS_SUBSIDIOS Generator", TestTarjetasSubsidiosGenerator),
        ("RUTAS Generator", TestRutasGenerator),
        ("ESTACIONES_INTERMEDIAS Generator", TestEstacionesIntermediasGenerator),
        ("RECARGAS Generator", TestRecargasGenerator),
        ("VIAJES Generator", TestViajesGenerator),
        ("Integration Tests", TestIntegration),
    ]

    total_passed = 0
    total_failed = 0
    total_tests = 0
    all_errors = []

    verbose = '--verbose' in sys.argv or '-v' in sys.argv

    for test_name, test_class in test_classes:
        print(f"Testing {test_name}...")
        passed, failed, total, errors = run_test_class(test_class, verbose=verbose)

        total_passed += passed
        total_failed += failed
        total_tests += total

        if errors:
            all_errors.extend([(test_name, method, error) for method, error in errors])

        # Summary for this test class
        status = "✅" if failed == 0 else "❌"
        print(f"{status} {test_name}: {passed}/{total} passed\n")

    # Overall summary
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()

    print("="*60)
    print("SUMMARY")
    print("="*60)
    print(f"Total tests run: {total_tests}")
    print(f"Passed: {total_passed}")
    print(f"Failed: {total_failed}")
    print(f"Duration: {duration:.2f}s")
    print("="*60)

    # Show errors if any
    if all_errors:
        print("\nFAILURES:")
        print("-"*60)
        for test_class, method, error in all_errors:
            print(f"\n{test_class} :: {method}")
            print(f"  {error}")
        print("-"*60)

    # Exit with appropriate code
    if total_failed > 0:
        print(f"\n❌ {total_failed} test(s) failed")
        return 1
    else:
        print(f"\n🎉 All {total_passed} tests passed!")
        return 0


if __name__ == "__main__":
    sys.exit(main())
