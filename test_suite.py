import sys
import pytest

if __name__ == "__main__":
    print("Running test suite...")
    # Run the e2e tests
    sys.exit(pytest.main(["tests/test_e2e.py"]))
