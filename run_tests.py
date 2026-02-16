"""
Test Runner
Executes all test suites and generates a summary report
"""

import sys
import os
import subprocess
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def run_test_file(test_file):
    """Run a single test file"""
    print(f"\n{'=' * 80}")
    print(f"Running: {test_file}")
    print('=' * 80)
    
    result = subprocess.run(
        [sys.executable, test_file],
        capture_output=False
    )
    
    return result.returncode == 0


def main():
    """Run all tests"""
    print("\n" + "=" * 80)
    print("FRANKING DOCKET SYSTEM - TEST SUITE")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    
    # List of test files
    test_files = [
        'tests/test_gst_calculations.py',
        'tests/test_database.py',
    ]
    
    # Run each test
    results = {}
    for test_file in test_files:
        if os.path.exists(test_file):
            success = run_test_file(test_file)
            results[test_file] = success
        else:
            print(f"\n✗ Test file not found: {test_file}")
            results[test_file] = False
    
    # Summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    
    passed = sum(1 for success in results.values() if success)
    total = len(results)
    
    for test_file, success in results.items():
        status = "✓ PASSED" if success else "✗ FAILED"
        print(f"{status}: {test_file}")
    
    print("\n" + "=" * 80)
    print(f"Total: {total} test suites")
    print(f"Passed: {passed}")
    print(f"Failed: {total - passed}")
    print(f"Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    
    # Exit with appropriate code
    if passed == total:
        print("\n🎉 ALL TESTS PASSED! 🎉\n")
        sys.exit(0)
    else:
        print(f"\n⚠️  {total - passed} TEST SUITE(S) FAILED\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
