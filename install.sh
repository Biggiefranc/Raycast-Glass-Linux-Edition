#!/usr/bin/env bash
set -euo pipefail

APP_DIR="${HOME}/.local/share/raycast-glass"
BIN_DIR="${HOME}/.local/bin"
APPS_DIR="${HOME}/.local/share/applications"
AUTOSTART_DIR="${HOME}/.config/autostart"

echo "Instalando Raycast Glass..."
mkdir -p "$APP_DIR" "$BIN_DIR" "$APPS_DIR" "$AUTOSTART_DIR"

cp "$(dirname "$0")/main.py" "$APP_DIR/main.py"

if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 não foi encontrado. Instale python3 primeiro."
  exit 1
fi

python3 -m venv "$APP_DIR/.venv"
"$APP_DIR/.venv/bin/python" -m pip install --upgrade pip
"$APP_DIR/.venv/bin/python" -m pip install PySide6

cat > "$BIN_DIR/raycast-glass" <<EOF
#!/usr/bin/env bash
exec "$APP_DIR/.venv/bin/python" "$APP_DIR/main.py" "\$@"
EOF
chmod +x "$BIN_DIR/raycast-glass"

cat > "$APPS_DIR/raycast-glass.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Raycast Glass
Comment=Launcher rápido com busca e calculadora
Exec=$BIN_DIR/raycast-glass
Icon=system-search
Terminal=false
Categories=Utility;
StartupNotify=false
EOF

cat > "$AUTOSTART_DIR/raycast-glass.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Raycast Glass
Exec=$BIN_DIR/raycast-glass
Terminal=false
X-KDE-autostart-after=panel
EOF

echo
echo "Instalação concluída."
echo "Abra pelo menu de aplicativos procurando por Raycast Glass."
echo "Se ~/.local/bin não estiver no PATH, use: $BIN_DIR/raycast-glass"
echo "O atalho global será configurado nas instruções do README."
