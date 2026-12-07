#!/usr/bin/env bash
set -euo pipefail
rm -rf "${HOME}/.local/share/raycast-glass"
rm -f "${HOME}/.local/bin/raycast-glass"
rm -f "${HOME}/.local/share/applications/raycast-glass.desktop"
rm -f "${HOME}/.config/autostart/raycast-glass.desktop"
echo "Raycast Glass removido."
