#!/usr/bin/env bash
set -euo pipefail

rm -f "$HOME/.local/bin/wire_gp"
rm -f "$HOME/.local/share/icons/hicolor/256x256/apps/wire_gp.png"
rm -f "$HOME/.local/share/applications/wire_gp.desktop"

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$HOME/.local/share/applications" >/dev/null 2>&1 || true
fi

echo "WIRE GP removed from ~/.local/bin and desktop application menu."
