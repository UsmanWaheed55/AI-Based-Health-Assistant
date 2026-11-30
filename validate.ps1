# Backend Validation Script

Write-Host "=== Step 1: Check Python ===" -ForegroundColor Cyan
python --version

Write-Host "`n=== Step 2: Navigate to backend ===" -ForegroundColor Cyan
Set-Location "E:\AI-Based Health Assistant\backend"
Write-Host "Current directory: $(Get-Location)"

Write-Host "`n=== Step 3: Install ruff directly ===" -ForegroundColor Cyan
python -m pip install --quiet ruff mypy pytest pytest-cov pytest-asyncio

Write-Host "`n=== Step 4: Run ruff check ===" -ForegroundColor Cyan
python -m ruff check . 2>&1

Write-Host "`n=== Step 5: Run ruff format check ===" -ForegroundColor Cyan
python -m ruff format --check . 2>&1

Write-Host "`n=== Step 6: Compile Python files ===" -ForegroundColor Cyan
python -m compileall app 2>&1

Write-Host "`n=== Step 7: Run mypy ===" -ForegroundColor Cyan
python -m mypy app 2>&1

Write-Host "`n=== Step 8: Run pytest ===" -ForegroundColor Cyan
python -m pytest -q 2>&1

Write-Host "`n=== VALIDATION COMPLETE ===" -ForegroundColor Green
