#!/usr/bin/env bash
set -euo pipefail

echo "Removendo FinDor..."

rm -rf "$HOME/.local/share/findor"
rm -f "$HOME/.local/bin/findor"
rm -f "$HOME/.local/share/applications/findor.desktop"
rm -f "$HOME/.config/autostart/findor.desktop"

# Limpa arquivos de instalações antigas.
rm -rf "$HOME/.local/share/raycast-glass"
rm -f "$HOME/.local/bin/raycast-glass"
rm -f "$HOME/.local/share/applications/raycast-glass.desktop"
rm -f "$HOME/.config/autostart/raycast-glass.desktop"

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$HOME/.local/share/applications" >/dev/null 2>&1 || true
fi

echo "FinDor foi removido."
