"""Run validation checks and save results to file."""
import subprocess
import sys

results = []

# 1. Compileall
results.append("=== COMPILEALL ===")
try:
    result = subprocess.run(
        [sys.executable, "-m", "compileall", "-q", "."],
        capture_output=True,
        text=True,
        cwd="e:\\AI-Based Health Assistant\\backend"
    )
    if result.returncode == 0:
        results.append("PASSED")
    else:
        results.append(f"FAILED: {result.stderr}")
except Exception as e:
    results.append(f"ERROR: {e}")

# 2. Ruff check
results.append("\n=== RUFF CHECK ===")
try:
    result = subprocess.run(
        [sys.executable, "-m", "ruff", "check", "."],
        capture_output=True,
        text=True,
        cwd="e:\\AI-Based Health Assistant\\backend"
    )
    if result.returncode == 0:
        results.append("PASSED")
    else:
        results.append(f"ISSUES:\n{result.stdout}")
except Exception as e:
    results.append(f"ERROR: {e}")

# 3. Ruff format check
results.append("\n=== RUFF FORMAT ===")
try:
    result = subprocess.run(
        [sys.executable, "-m", "ruff", "format", "--check", "."],
        capture_output=True,
        text=True,
        cwd="e:\\AI-Based Health Assistant\\backend"
    )
    if result.returncode == 0:
        results.append("ALREADY FORMATTED")
    else:
        results.append("NEEDS FORMATTING")
        # Format
        result = subprocess.run(
            [sys.executable, "-m", "ruff", "format", "."],
            capture_output=True,
            text=True,
            cwd="e:\\AI-Based Health Assistant\\backend"
        )
        results.append(f"FORMATTED: {result.stdout[:200]}")
except Exception as e:
    results.append(f"ERROR: {e}")

# 4. Pytest
results.append("\n=== PYTEST ===")
try:
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/unit/test_seed_data.py", "-v"],
        capture_output=True,
        text=True,
        cwd="e:\\AI-Based Health Assistant\\backend"
    )
    results.append(result.stdout)
    if result.returncode == 0:
        results.append("PASSED")
    else:
        results.append(f"FAILED:\n{result.stderr}")
except Exception as e:
    results.append(f"ERROR: {e}")

# Write results
output = "\n".join(results)
with open("e:\\AI-Based Health Assistant\\check_results.txt", "w") as f:
    f.write(output)

print("Validation complete. Results written to check_results.txt")
print(output)
