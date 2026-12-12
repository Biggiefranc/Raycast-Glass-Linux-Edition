
from __future__ import annotations

import ast
import ctypes
import math
import operator
import os
import platform
import shlex
import subprocess
import sys
import urllib.parse
import webbrowser

import shiboken6

from dataclasses import dataclass
from pathlib import Path
from shutil import which

from PySide6.QtCore import Qt, QSize, QTimer
from PySide6.QtGui import QColor, QIcon, QPainter, QPen
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLineEdit,
    QLabel, QListWidget, QListWidgetItem
)

APP_NAME = "FinDor"
HOME = Path.home()
IS_LINUX = platform.system() == "Linux"
IS_MAC = platform.system() == "Darwin"

BG = QColor(20, 20, 20, 145)
TEXT = "#F5F5F5"


def safe_calculate(expression: str) -> str | None:
    if len(expression) > 100:
        return None

    operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.UAdd: operator.pos,
        ast.USub: operator.neg,
    }

    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            if not math.isfinite(node.value):
                raise ValueError
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in operators:
            left, right = visit(node.left), visit(node.right)

            if isinstance(node.op, ast.Pow) and abs(right) > 8:
                raise ValueError

            if isinstance(node.op, (ast.Div, ast.FloorDiv, ast.Mod)) and right == 0:
                raise ValueError

            result = operators[type(node.op)](left, right)

            if not math.isfinite(result) or abs(result) > 1e15:
                raise ValueError

            return result

        if isinstance(node, ast.UnaryOp) and type(node.op) in operators:
            return operators[type(node.op)](visit(node.operand))

        raise ValueError

    try:
        tree = ast.parse(expression, mode="eval")

        if len(list(ast.walk(tree))) > 30:
            return None

        result = visit(tree.body)

        return str(int(result)) if isinstance(result, float) and result.is_integer() else str(result)

    except Exception:
        return None


@dataclass
class Entry:
    title: str
    kind: str
    payload: str = ""
    icon: str = "application-x-executable"
    detail: str = ""


def desktop_entries() -> list[Entry]:
    if not IS_LINUX:
        return []

    roots = [
        HOME / ".local/share/applications",
        Path("/usr/local/share/applications"),
        Path("/usr/share/applications"),
        Path("/var/lib/flatpak/exports/share/applications"),
        HOME / ".local/share/flatpak/exports/share/applications",
    ]

    found = {}

    for root in roots:
        if not root.is_dir():
            continue

        for file in root.rglob("*.desktop"):
            try:
                lines = file.read_text(
                    encoding="utf-8",
                    errors="replace"
                ).splitlines()

                section = False
                values = {}

                for line in lines:
                    line = line.strip()

                    if line == "[Desktop Entry]":
                        section = True
                        continue

                    if line.startswith("[") and line.endswith("]"):
                        if section:
                            break
                        continue

                    if section and "=" in line and not line.startswith("#"):
                        k, v = line.split("=", 1)
                        values[k] = v

                if values.get("Type", "Application") != "Application":
                    continue

                if values.get("Hidden", "false").lower() == "true":
                    continue

                if values.get("NoDisplay", "false").lower() == "true":
                    continue

                if values.get("Terminal", "false").lower() == "true":
                    continue

                name = values.get("Name", "").strip()
                command = values.get("Exec", "").strip()

                if not name or not command:
                    continue

                key = name.casefold()

                if key not in found:
                    found[key] = Entry(
                        title=name,
                        kind="desktop",
                        payload=command,
                        icon=values.get("Icon", "application-x-executable"),
                        detail="Aplicativo instalado"
                    )

            except (OSError, UnicodeError):
                continue

    return sorted(found.values(), key=lambda x: x.title.casefold())



class DragLabel(QLabel):
    """Área do cabeçalho que permite mover a janela pelo compositor."""

    def __init__(self, text=""):
        super().__init__(text)
        self.setCursor(Qt.CursorShape.OpenHandCursor)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            window = self.window().windowHandle()

            if window is not None:
                window.startSystemMove()

            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
            return

        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        self.setCursor(Qt.CursorShape.OpenHandCursor)
        super().mouseReleaseEvent(event)


class Launcher(QWidget):

    def __init__(self):
        super().__init__()

        self._blur_library = None

        try:
            library_path = Path(__file__).resolve().parent / "libfindor_blur.so"

            self._blur_library = ctypes.CDLL(str(library_path))
            self._blur_library.findor_enable_blur.argtypes = [ctypes.c_void_p]
            self._blur_library.findor_enable_blur.restype = None

            print("FinDor: biblioteca de blur carregada.")

        except (OSError, AttributeError) as error:
            print(f"FinDor: falha ao carregar blur: {error}")

        self.setObjectName("Launcher")
        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(
            QIcon(str(Path(__file__).resolve().parent / "assets" / "findor.svg"))
        )
        self.setFixedSize(690, 510)

        self.setWindowFlags(
            Qt.WindowType.Tool |
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        self.apps = desktop_entries()
        self.entries: list[Entry] = []

        self._build_ui()
        self.refresh_results("")

    def _enable_blur(self):
        if not self._blur_library:
            return

        try:
            self.winId()
            window_handle = self.windowHandle()

            if window_handle is None:
                print("FinDor: janela nativa indisponível.")
                return

            pointer = shiboken6.getCppPointer(window_handle)[0]

            self._blur_library.findor_enable_blur(
                ctypes.c_void_p(pointer)
            )

            print("FinDor: solicitação de blur enviada ao KDE.")

        except Exception as error:
            print(f"FinDor: erro ao ativar blur: {error}")

    def showEvent(self, event):
        super().showEvent(event)
        QTimer.singleShot(300, self._enable_blur)

    def _build_ui(self):
        self.setStyleSheet("""
            QWidget#Launcher {
                color: #F5F5F5;
                font-family: Inter, Noto Sans, Arial;
            }

            QLabel {
                background: transparent;
                border: none;
            }

            QLineEdit {
                background: rgba(255,255,255,17);
                border: 1px solid rgba(255,255,255,45);
                border-radius: 15px;
                padding: 17px 18px;
                color: #FFFFFF;
                font-size: 17px;
                selection-background-color: #777777;
            }

            QLineEdit:focus {
                border: 1px solid #FFFFFF;
                background: rgba(255,255,255,23);
            }

            QListWidget {
                background: transparent;
                border: none;
                outline: none;
                color: #F5F5F5;
                font-size: 14px;
            }

            QListWidget::item {
                padding: 11px 13px;
                border-radius: 11px;
                margin: 2px 0;
                min-height: 27px;
            }

            QListWidget::item:selected {
                background: rgba(255,255,255,35);
                border: 1px solid rgba(255,255,255,65);
            }

            QScrollBar:vertical {
                width: 5px;
                background: transparent;
            }

            QScrollBar::handle:vertical {
                background: rgba(220,220,220,100);
                border-radius: 2px;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0;
            }
        """)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(25, 22, 25, 18)
        outer.setSpacing(13)

        header = QHBoxLayout()

        brand = DragLabel("✦  FINDOR")
        brand.setStyleSheet(
            "color:#F2F2F2;font-size:14px;font-weight:800;letter-spacing:1px;"
        )


        header.addWidget(brand)
        header.addStretch()
        outer.addLayout(header)

        self.search = QLineEdit()
        self.search.setPlaceholderText(
            "Pesquisar aplicativos, comandos ou calcular…"
        )
        self.search.textChanged.connect(self.refresh_results)
        self.search.returnPressed.connect(self.activate_current)
        outer.addWidget(self.search)

        self.section = QLabel("SUGESTÕES")
        self.section.setStyleSheet(
            "color:#A8A8A8;font-size:10px;font-weight:800;letter-spacing:1px;"
        )
        outer.addWidget(self.section)

        self.results = QListWidget()
        self.results.setIconSize(QSize(24, 24))
        self.results.itemActivated.connect(self.activate_item)
        outer.addWidget(self.results, 1)

        footer = QHBoxLayout()

        hint = QLabel("↑ ↓ NAVEGAR     ↵ ABRIR     ESC FECHAR")
        hint.setStyleSheet("color:#858585;font-size:10px;")


        footer.addWidget(hint)
        footer.addStretch()
        outer.addLayout(footer)

        self.search.setFocus()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = self.rect().adjusted(1, 1, -1, -1)

        painter.setPen(QPen(QColor(255, 255, 255, 65), 1))
        painter.setBrush(BG)
        painter.drawRoundedRect(rect, 22, 22)

        painter.setPen(QPen(QColor(255, 255, 255, 24), 1))
        painter.drawLine(24, 2, self.width() - 24, 2)

        painter.end()

    def _icon(self, name: str) -> QIcon:
        icon = QIcon.fromTheme(name)

        if icon.isNull():
            icon = self.style().standardIcon(
                self.style().StandardPixmap.SP_ComputerIcon
            )

        return icon

    def _add(self, entry: Entry):
        item = QListWidgetItem(self._icon(entry.icon), entry.title)
        item.setData(Qt.ItemDataRole.UserRole, entry)

        if entry.detail:
            item.setToolTip(entry.detail)

        self.results.addItem(item)

    def refresh_results(self, text: str):
        query = text.strip().casefold()

        self.results.clear()
        self.entries = []

        if query and any(ch.isdigit() for ch in query) and any(
            op in query for op in "+-*/%"
        ):
            value = safe_calculate(query)

            if value is not None:
                self._add(Entry(
                    f"{value}    ·    Copiar resultado",
                    "copy",
                    value,
                    "accessories-calculator",
                    "Resultado da calculadora"
                ))
                self.results.setCurrentRow(0)
                return

        commands = [
            Entry("Pesquisar no Google", "google", icon="web-browser"),
            Entry("Abrir GitHub", "url", "https://github.com", "github"),
            Entry(
                "Abrir DevCursos+",
                "url",
                "https://devcursos-s9i4.vercel.app/",
                "applications-internet"
            ),
            Entry("Abrir Figma", "url", "https://www.figma.com/", "figma"),
            Entry("Abrir Spotify", "spotify", icon="spotify"),
            Entry("Abrir VS Code", "vscode", icon="code"),
            Entry("Abrir Terminal", "terminal", icon="utilities-terminal"),
            Entry(
                "Abrir pasta Downloads",
                "folder",
                str(HOME / "Downloads"),
                "folder-download"
            ),
            Entry(
                "Abrir pasta Documentos",
                "folder",
                str(HOME / "Documents"),
                "folder-documents"
            ),
            Entry(
                "Abrir Configurações do Sistema",
                "settings",
                icon="preferences-system"
            ),
        ]

        matched_apps = [
            app for app in self.apps
            if query in app.title.casefold()
        ][:30]

        for app in matched_apps:
            self._add(app)

        for entry in commands:
            if not query or query in entry.title.casefold():
                self._add(entry)

        if query and not any(
            e.title.casefold() == query for e in matched_apps
        ):
            self._add(Entry(
                f"Pesquisar no Google: {text.strip()}",
                "search",
                text.strip(),
                "web-browser"
            ))

        if self.results.count():
            self.results.setCurrentRow(0)

        self.section.setText(
            f"APLICATIVOS  •  {len(matched_apps)} ENCONTRADOS"
            if query else
            f"APLICATIVOS E COMANDOS  •  {len(self.apps)} APLICATIVOS DETECTADOS"
        )

    def activate_current(self):
        self.activate_item(self.results.currentItem())

    def activate_item(self, item):
        if item is None:
            return

        entry = item.data(Qt.ItemDataRole.UserRole)

        if not isinstance(entry, Entry):
            return

        try:
            if entry.kind == "copy":
                QApplication.clipboard().setText(entry.payload)

            elif entry.kind == "desktop":
                args = shlex.split(entry.payload)
                args = [
                    a for a in args
                    if not (a.startswith("%") and len(a) <= 2)
                ]
                args = [a.replace("%%", "%") for a in args]

                if args:
                    subprocess.Popen(args, start_new_session=True)

            elif entry.kind == "url":
                webbrowser.open(entry.payload)

            elif entry.kind == "google":
                webbrowser.open("https://www.google.com/")

            elif entry.kind == "search":
                webbrowser.open(
                    "https://www.google.com/search?q=" +
                    urllib.parse.quote(entry.payload)
                )

            elif entry.kind == "spotify":
                self._launch_app(["spotify"], "Spotify")

            elif entry.kind == "vscode":
                self._launch_app(["code"], "Visual Studio Code")

            elif entry.kind == "terminal":
                self._launch_terminal()

            elif entry.kind == "folder":
                self._open_path(entry.payload)

            elif entry.kind == "settings":
                self._launch_app(["systemsettings"], "Configurações do Sistema")

        except Exception as exc:
            print(f"Falha ao executar {entry.title}: {exc}")
            return

        self.hide()

    def _launch_app(self, command, mac_name=None):
        if IS_MAC and mac_name:
            subprocess.Popen(["open", "-a", mac_name])
        else:
            subprocess.Popen(command, start_new_session=True)

    def _launch_terminal(self):
        if IS_MAC:
            subprocess.Popen(["open", "-a", "Terminal"])
            return

        for terminal in (
            "konsole", "kgx", "gnome-terminal", "xfce4-terminal", "xterm"
        ):
            if which(terminal):
                subprocess.Popen([terminal], start_new_session=True)
                return

        raise RuntimeError("Nenhum terminal compatível foi encontrado.")

    def _open_path(self, path):
        if IS_MAC:
            subprocess.Popen(["open", path])
        elif IS_LINUX:
            subprocess.Popen(["xdg-open", path], start_new_session=True)
        else:
            os.startfile(path)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.hide()

        elif event.key() == Qt.Key.Key_Down:
            self.results.setFocus()
            self.results.setCurrentRow(
                min(self.results.currentRow() + 1, self.results.count() - 1)
            )

        elif event.key() == Qt.Key.Key_Up:
            self.results.setFocus()
            self.results.setCurrentRow(
                max(self.results.currentRow() - 1, 0)
            )

        else:
            super().keyPressEvent(event)

    def show_launcher(self):
        self.refresh_results(self.search.text())
        self.show()
        self.raise_()
        self.activateWindow()
        self.search.setFocus()
        self.search.selectAll()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("FinDor")
    app.setApplicationDisplayName("FinDor")
    app.setDesktopFileName("findor")
    app.setQuitOnLastWindowClosed(True)

    if IS_LINUX:
        try:
            ctypes.CDLL(None).prctl(
                15, ctypes.c_char_p(b"FinDor"), 0, 0, 0
            )
        except Exception as error:
            print(f"FinDor: não foi possível renomear o processo: {error}")

    launcher = Launcher()
    launcher.show()
    launcher.search.setFocus()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
