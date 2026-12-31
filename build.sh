#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=== WIRE GP v2.0.0-rc10-dev3 — Standalone Build Script ==="

if [ ! -d ".venv" ]; then
    echo "[1/4] Creating Python virtual environment (.venv)..."
    python3 -m venv .venv
fi

source .venv/bin/activate

echo "[2/4] Installing runtime & packaging dependencies..."
python -m pip install --upgrade pip
pip install -r requirements.txt pyinstaller

echo "[3/4] Cleaning previous build artifacts..."
rm -rf build dist wire_gp.spec

echo "[4/4] Packaging standalone binary with PyInstaller..."
pyinstaller \
    --onefile \
    --windowed \
    --name wire_gp \
    --icon "assets/wire_gp.png" \
    --add-data "assets/wire_gp.png:assets" \
    wire_gp.py

chmod +x dist/wire_gp
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy ./dist/wire_gp --smoke-test --capture-dir dist/native-smoke
echo ""
echo "Build complete! Standalone binary created at: $SCRIPT_DIR/dist/wire_gp"
echo "Run './install_desktop.sh' to install WIRE GP into your Linux application menu."
