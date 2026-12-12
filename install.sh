#!/usr/bin/env bash
set -euo pipefail

SOURCE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="${HOME}/.local/share/findor"
BIN_DIR="${HOME}/.local/bin"
APPS_DIR="${HOME}/.local/share/applications"

echo "Instalando FinDor..."

if ! command -v python3 >/dev/null 2>&1; then
    echo "Erro: Python 3 não foi encontrado."
    exit 1
fi

mkdir -p "$APP_DIR" "$BIN_DIR" "$APPS_DIR"

# Copia os arquivos necessários para a instalação.
cp "$SOURCE_DIR/main.py" "$APP_DIR/"
cp "$SOURCE_DIR/requirements.txt" "$APP_DIR/"
cp -a "$SOURCE_DIR/assets" "$APP_DIR/"
cp "$SOURCE_DIR/blur_bridge.cpp" "$APP_DIR/"
cp "$SOURCE_DIR/CMakeLists.txt" "$APP_DIR/"

# Cria o ambiente Python isolado.
python3 -m venv "$APP_DIR/.venv"
"$APP_DIR/.venv/bin/python" -m pip install --upgrade pip
"$APP_DIR/.venv/bin/python" -m pip install -r "$APP_DIR/requirements.txt"

# Tenta compilar a integração opcional de blur do KDE.
if command -v cmake >/dev/null 2>&1 && command -v c++ >/dev/null 2>&1; then
    echo "Tentando compilar a integração de blur do KDE..."

    if cmake -S "$APP_DIR" -B "$APP_DIR/build" &&
       cmake --build "$APP_DIR/build"; then
        echo "Integração de blur compilada."
    else
        echo "Aviso: não foi possível compilar o blur."
        echo "O FinDor será instalado sem essa integração."
    fi
else
    echo "Aviso: CMake ou compilador C++ não encontrado."
    echo "O FinDor será instalado sem a integração de blur."
fi

# Cria o comando de execução.
cat > "$BIN_DIR/findor" <<EOF_BIN
#!/usr/bin/env bash
exec "$APP_DIR/.venv/bin/python" "$APP_DIR/main.py" "\$@"
EOF_BIN
chmod +x "$BIN_DIR/findor"

# Cria o atalho do menu de aplicativos.
cat > "$APPS_DIR/findor.desktop" <<EOF_DESKTOP
[Desktop Entry]
Version=1.0
Type=Application
Name=FinDor
GenericName=Launcher de aplicativos
Comment=Launcher de aplicativos para Linux
Exec=$BIN_DIR/findor
Icon=$APP_DIR/assets/findor.svg
Terminal=false
Categories=Utility;
StartupNotify=true
EOF_DESKTOP

# Remove atalhos antigos da versão Raycast Glass, se existirem.
rm -f "$HOME/.local/share/applications/raycast-glass.desktop"
rm -f "$HOME/.config/autostart/raycast-glass.desktop"
rm -f "$BIN_DIR/raycast-glass"
rm -rf "$HOME/.local/share/raycast-glass"

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$APPS_DIR" >/dev/null 2>&1 || true
fi

echo
echo "FinDor instalado com sucesso!"
echo "Procure por FinDor no menu de aplicativos."
echo "Ou execute: $BIN_DIR/findor"
echo
echo "O início automático não foi ativado."
