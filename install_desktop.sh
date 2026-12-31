#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN_SRC="$SCRIPT_DIR/dist/wire_gp"
ICON_SRC="$SCRIPT_DIR/assets/wire_gp.png"

INSTALL_BIN_DIR="$HOME/.local/bin"
INSTALL_ICON_DIR="$HOME/.local/share/icons/hicolor/256x256/apps"
INSTALL_APP_DIR="$HOME/.local/share/applications"

echo "=== WIRE GP — Linux Desktop Launcher Installer ==="

if [ ! -f "$BIN_SRC" ]; then
    echo "Standalone binary not found at $BIN_SRC."
    echo "Running ./build.sh first..."
    chmod +x "$SCRIPT_DIR/build.sh"
    "$SCRIPT_DIR/build.sh"
fi

mkdir -p "$INSTALL_BIN_DIR" "$INSTALL_ICON_DIR" "$INSTALL_APP_DIR"

cp "$BIN_SRC" "$INSTALL_BIN_DIR/wire_gp"
chmod +x "$INSTALL_BIN_DIR/wire_gp"

if [ -f "$ICON_SRC" ]; then
    cp "$ICON_SRC" "$INSTALL_ICON_DIR/wire_gp.png"
fi

DESKTOP_FILE="$INSTALL_APP_DIR/wire_gp.desktop"
cat > "$DESKTOP_FILE" <<EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=WIRE GP
GenericName=3D Vector Formula Racing Simulator
Comment=Retro 3D Wireframe and GP1 Solid Formula Racing Simulator
Exec=$INSTALL_BIN_DIR/wire_gp
Icon=$INSTALL_ICON_DIR/wire_gp.png
Terminal=false
Categories=Game;Simulation;SportsGame;
Keywords=F1;Formula;Racing;Retro;Vector;Wireframe;
StartupNotify=true
EOF

chmod +x "$DESKTOP_FILE"

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$INSTALL_APP_DIR" >/dev/null 2>&1 || true
fi

echo ""
echo "Installation complete!"
echo "  Binary  : $INSTALL_BIN_DIR/wire_gp"
echo "  Icon    : $INSTALL_ICON_DIR/wire_gp.png"
echo "  Launcher: $DESKTOP_FILE"
echo "You can now launch 'WIRE GP' from your Linux Mint / desktop application menu."
