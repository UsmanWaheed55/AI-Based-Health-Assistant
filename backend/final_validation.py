import subprocess
import sys


def run(cmd_list, name, timeout=120):
    print(f"\n{'='*60}\n{name}\n{'='*60}")
    result = subprocess.run(cmd_list, capture_output=True, text=True, timeout=timeout)
    print(f"Exit code: {result.returncode}")
    if result.stdout:
        print(result.stdout[-1500:] if len(result.stdout) > 1500 else result.stdout)
    if result.stderr and result.returncode != 0:
        print("STDERR:", result.stderr[-500:] if len(result.stderr) > 500 else result.stderr)
    return result.returncode


# Remove test scripts that ruff is complaining about
import os

for f in [
    "add_email_validator.py",
    "inspect_git.py",
    "run_auth_tests.py",
    "run_full_validation.py",
    "run_pytest.py",
    "run_validation.py",
    "test_imports.py",
    "install_deps.py",
    "check_deps.py",
    "fix_email.py",
    "fix_tests.py",
    "fix_handlers.py",
]:
    if os.path.exists(f):
        os.remove(f)
        print(f"Removed {f}")

# Run validations
run([sys.executable, "-m", "compileall", "app"], "COMPILEALL", 60)
run([sys.executable, "-m", "ruff", "check", "."], "RUFF CHECK", 60)
run([sys.executable, "-m", "ruff", "format", "--check", "."], "RUFF FORMAT CHECK", 60)
run([sys.executable, "-m", "pytest", "tests/integration/test_auth.py", "-v"], "AUTH TESTS", 120)
run([sys.executable, "-m", "pytest", "-q"], "ALL TESTS", 180)

print("\n" + "=" * 60)
print("VALIDATION COMPLETE")
print("=" * 60)
