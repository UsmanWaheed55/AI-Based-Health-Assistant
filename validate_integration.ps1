#!/usr/bin/env pwsh
# Validation script for backend integration

Write-Host "=== Backend Integration Validation ===" -ForegroundColor Cyan
Write-Host ""

Set-Location backend

Write-Host "1. Formatting code with ruff..." -ForegroundColor Yellow
python -m ruff format app tests
if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Formatting failed" -ForegroundColor Red
    exit 1
}
Write-Host "✓ Formatting complete" -ForegroundColor Green
Write-Host ""

Write-Host "2. Linting with ruff..." -ForegroundColor Yellow
python -m ruff check app tests
if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Linting failed" -ForegroundColor Red
    exit 1
}
Write-Host "✓ Linting passed" -ForegroundColor Green
Write-Host ""

Write-Host "3. Type checking with mypy..." -ForegroundColor Yellow
python -m mypy app
if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Type checking failed" -ForegroundColor Red
    exit 1
}
Write-Host "✓ Type checking passed" -ForegroundColor Green
Write-Host ""

Write-Host "4. Running unit tests..." -ForegroundColor Yellow
python -m pytest tests/unit -v
if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Unit tests failed" -ForegroundColor Red
    exit 1
}
Write-Host "✓ Unit tests passed" -ForegroundColor Green
Write-Host ""

Write-Host "=== All validation checks passed! ===" -ForegroundColor Green
