#!/usr/bin/env python3
"""
Test Runner Script
Run all tests with coverage reporting.
"""

import subprocess
import sys
import os

def run_tests():
    """Run the test suite with coverage."""
    # Change to the script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)

    # Activate virtual environment if it exists
    venv_path = os.path.join(script_dir, 'venv', 'bin', 'activate')
    if os.path.exists(venv_path):
        activate_cmd = f"source {venv_path} && "
    else:
        activate_cmd = ""

    # Run tests with coverage
    cmd = f"{activate_cmd}python -m pytest --cov=app --cov-report=term-missing --cov-report=html"
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)

    print("STDOUT:")
    print(result.stdout)
    if result.stderr:
        print("STDERR:")
        print(result.stderr)

    return result.returncode

if __name__ == "__main__":
    sys.exit(run_tests())