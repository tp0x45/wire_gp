$ErrorActionPreference = "Stop"

Set-Location -Path $PSScriptRoot
Write-Host "=== WIRE GP v2.0.0-rc10-dev4 — Windows Standalone Build Script ===" -ForegroundColor Cyan

if (-Not (Test-Path ".venv")) {
    Write-Host "[1/4] Creating Python virtual environment (.venv)..."
    python -m venv .venv
}

.\.venv\Scripts\Activate.ps1

Write-Host "[2/4] Installing runtime & packaging dependencies..."
python -m pip install --upgrade pip
pip install -r requirements.txt pyinstaller

Write-Host "[3/4] Cleaning previous build artifacts..."
Remove-Item -Recurse -Force -ErrorAction SilentlyContinue build, dist, wire_gp.spec

Write-Host "[4/4] Packaging standalone Windows executable..."
pyinstaller `
    --onefile `
    --windowed `
    --name wire_gp `
    --icon "assets/wire_gp.ico" `
    --add-data "assets/wire_gp.png:assets" `
    wire_gp.py

$env:SDL_VIDEODRIVER = "dummy"
$env:SDL_AUDIODRIVER = "dummy"
$p = Start-Process -FilePath (Resolve-Path "dist/wire_gp.exe") -ArgumentList @('--smoke-test','--capture-dir','dist/native-smoke') -Wait -PassThru
if ($p.ExitCode -ne 0) { throw "Frozen smoke test failed: $($p.ExitCode)" }
Write-Host ""
Write-Host "Build complete! Standalone executable created at: $PSScriptRoot\dist\wire_gp.exe" -ForegroundColor Green
