#!/usr/bin/env pwsh
# Frontend setup verification script

Write-Host "=== Frontend Setup Verification ===" -ForegroundColor Cyan
Write-Host ""

$allGood = $true

# Check 1: tsconfig.json paths
Write-Host "1. Checking tsconfig.json..." -ForegroundColor Yellow
$tsconfig = Get-Content "tsconfig.json" -Raw | ConvertFrom-Json
$paths = $tsconfig.compilerOptions.paths.'@/*'
if ($paths -contains "./src/*") {
    Write-Host "   ✓ Path alias '@/*' correctly points to './src/*'" -ForegroundColor Green
} else {
    Write-Host "   ✗ Path alias incorrect: $paths" -ForegroundColor Red
    $allGood = $false
}
Write-Host ""

# Check 2: Required files
Write-Host "2. Checking required files..." -ForegroundColor Yellow
$requiredFiles = @(
    "src/lib/api.ts",
    "src/lib/auth-context.tsx",
    "src/app/page.tsx",
    "src/app/layout.tsx",
    ".env.local"
)

foreach ($file in $requiredFiles) {
    if (Test-Path $file) {
        Write-Host "   ✓ $file exists" -ForegroundColor Green
    } else {
        Write-Host "   ✗ $file MISSING" -ForegroundColor Red
        $allGood = $false
    }
}
Write-Host ""

# Check 3: .env.local content
Write-Host "3. Checking .env.local configuration..." -ForegroundColor Yellow
if (Test-Path ".env.local") {
    $envContent = Get-Content ".env.local" -Raw
    if ($envContent -match "NEXT_PUBLIC_API_BASE_URL") {
        Write-Host "   ✓ API_BASE_URL is configured" -ForegroundColor Green
        $apiUrl = ($envContent -split "`n" | Where-Object { $_ -match "NEXT_PUBLIC_API_BASE_URL" })[0]
        Write-Host "   $apiUrl" -ForegroundColor Gray
    } else {
        Write-Host "   ✗ NEXT_PUBLIC_API_BASE_URL not found" -ForegroundColor Red
        $allGood = $false
    }
} else {
    Write-Host "   ✗ .env.local file missing" -ForegroundColor Red
    $allGood = $false
}
Write-Host ""

# Check 4: node_modules
Write-Host "4. Checking dependencies..." -ForegroundColor Yellow
if (Test-Path "node_modules") {
    Write-Host "   ✓ node_modules directory exists" -ForegroundColor Green
    if (Test-Path "node_modules/next") {
        Write-Host "   ✓ Next.js installed" -ForegroundColor Green
    } else {
        Write-Host "   ⚠ Next.js not found - run 'npm install'" -ForegroundColor Yellow
        $allGood = $false
    }
} else {
    Write-Host "   ✗ node_modules not found - run 'npm install'" -ForegroundColor Red
    $allGood = $false
}
Write-Host ""

# Summary
Write-Host "=== Summary ===" -ForegroundColor Cyan
if ($allGood) {
    Write-Host "✓ All checks passed! Frontend is ready." -ForegroundColor Green
    Write-Host ""
    Write-Host "To start the development server:" -ForegroundColor Yellow
    Write-Host "  npm run dev" -ForegroundColor White
} else {
    Write-Host "✗ Some issues found. Please fix them before starting." -ForegroundColor Red
    Write-Host ""
    Write-Host "Common fixes:" -ForegroundColor Yellow
    Write-Host "  1. Run 'npm install' to install dependencies" -ForegroundColor White
    Write-Host "  2. Ensure all required files exist in src/ directory" -ForegroundColor White
    Write-Host "  3. Check tsconfig.json has correct paths configuration" -ForegroundColor White
}
