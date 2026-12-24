#!/usr/bin/env pwsh
# Start backend with detailed logging

Write-Host "Starting backend with debug logging..." -ForegroundColor Cyan
Write-Host ""

$env:LOG_LEVEL = "DEBUG"

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 --log-level debug
