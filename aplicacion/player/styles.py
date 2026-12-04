"""
Estilos y tema visual de SquirrelMedia:
Fondo negro profundo (#0a0a0a), barras y detalles en verde vivo (#22c55e / #4ade80),
y líneas, bordes y acentos en naranja (#f97316) y marrón cálido (#7c4a26).
"""
import os
import sys
from PyQt6.QtCore import QDir


def get_app_base_dir() -> str:
    """Devuelve la carpeta base de recursos tanto en código fuente como empaquetado en .exe (PyInstaller)."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return sys._MEIPASS
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get_writable_base_dir() -> str:
    """Devuelve una carpeta escribible junto al .exe o la carpeta aplicacion/ en modo código fuente."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


_ASSETS_DIR = os.path.join(get_app_base_dir(), "assets")


def register_style_assets():
    """Registra el prefijo de búsqueda Qt 'sqassets:' para evitar problemas con espacios o tildes en rutas."""
    QDir.addSearchPath("sqassets", _ASSETS_DIR)


SQUIRRELMEDIA_THEME = """
/* Ventana principal y widgets base (Fondo negro) */
QMainWindow, QDialog, QWidget {
    background-color: #0a0a0a;
    color: #f5f5f5;
    font-family: 'Segoe UI', 'Inter', -apple-system, sans-serif;
    font-size: 12px;
}

/* Barra de menús */
QMenuBar {
    background-color: #111111;
    color: #f5f5f5;
    border-bottom: 1px solid #7c4a26;
    padding: 3px 8px;
    font-weight: 500;
}

QMenuBar::item {
    background-color: transparent;
    padding: 4px 10px;
    border-radius: 3px;
}

QMenuBar::item:selected {
    background-color: #1f1610;
    color: #fb923c;
}

QMenu {
    background-color: #111111;
    color: #f5f5f5;
    border: 1px solid #7c4a26;
    padding: 4px;
    border-radius: 4px;
}

QMenu::item {
    padding: 6px 28px 6px 22px;
    border-radius: 2px;
}

QMenu::item:selected {
    background-color: #1c2b1f;
    color: #4ade80;
}

QMenu::separator {
    height: 1px;
    background-color: #5c3a21;
    margin: 4px 6px;
}

/* Barra de estado */
QStatusBar {
    background-color: #080808;
    color: #d6b89c;
    border-top: 1px solid #7c4a26;
    font-size: 11px;
    padding: 2px 10px;
}

/* Pestañas (QTabWidget) */
QTabWidget::pane {
    border: 1px solid #7c4a26;
    background-color: #0f0f0f;
    top: -1px;
}

QTabBar::tab {
    background-color: #161616;
    color: #d6b89c;
    padding: 8px 14px;
    margin-right: 2px;
    border: 1px solid #5c3a21;
    border-bottom: none;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
    font-weight: 500;
}

QTabBar::tab:selected {
    background-color: #0f0f0f;
    color: #4ade80;
    font-weight: bold;
    border-top: 2px solid #f97316;
}

QTabBar::tab:hover:!selected {
    background-color: #1f1610;
    color: #ffffff;
}

/* Botones estándar (fondo negro/oscuro con líneas marrón/naranja) */
QPushButton {
    background-color: #161616;
    color: #f5f5f5;
    border: 1px solid #7c4a26;
    border-radius: 4px;
    padding: 6px 12px;
    font-weight: 500;
    outline: none;
}

QPushButton:hover {
    background-color: #1f1610;
    border-color: #f97316;
    color: #ffffff;
}

QPushButton:pressed {
    background-color: #0d0d0d;
    border-color: #22c55e;
    color: #4ade80;
}

QPushButton:disabled {
    background-color: #101010;
    color: #5a5a5a;
    border-color: #2e2016;
}

/* Botón de acento Naranja */
QPushButton.accent-btn {
    background-color: #ea580c;
    color: #ffffff;
    border: 1px solid #fb923c;
    font-weight: 600;
    border-radius: 4px;
    padding: 6px 14px;
}

QPushButton.accent-btn:hover {
    background-color: #f97316;
    border-color: #fdba74;
}

QPushButton.accent-btn:pressed {
    background-color: #c2410c;
}

/* Botón de acento Verde Vivo */
QPushButton.green-btn {
    background-color: #16a34a;
    color: #ffffff;
    border: 1px solid #4ade80;
    font-weight: 600;
    border-radius: 4px;
    padding: 6px 14px;
}

QPushButton.green-btn:hover {
    background-color: #22c55e;
    border-color: #86efac;
}

QPushButton.green-btn:pressed {
    background-color: #15803d;
}

/* Botones de control de transporte (cuadrados elegantes para iconos) */
QPushButton.player-btn {
    background-color: #141414;
    border: 1px solid #7c4a26;
    border-radius: 4px;
    min-width: 32px;
    max-width: 32px;
    min-height: 32px;
    max-height: 32px;
    padding: 0px;
    color: #f5f5f5;
}

QPushButton.player-btn:hover {
    background-color: #1f1610;
    border-color: #f97316;
    color: #4ade80;
}

QPushButton.player-btn:pressed {
    background-color: #0a0a0a;
    border-color: #22c55e;
}

/* Botón principal Play/Pause en Verde Vivo */
QPushButton.player-btn-main {
    background-color: #16a34a;
    border: 1px solid #4ade80;
    border-radius: 4px;
    min-width: 38px;
    max-width: 38px;
    min-height: 32px;
    max-height: 32px;
    padding: 0px;
    color: #ffffff;
}

QPushButton.player-btn-main:hover {
    background-color: #22c55e;
    border-color: #86efac;
}

QPushButton.player-btn-main:pressed {
    background-color: #15803d;
}

/* Campos de entrada y desplegables */
QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QDoubleSpinBox, QComboBox {
    background-color: #141414;
    color: #f5f5f5;
    border: 1px solid #7c4a26;
    border-radius: 4px;
    padding: 5px 9px;
    selection-background-color: #16a34a;
    selection-color: #ffffff;
}

QComboBox {
    padding-right: 26px;
}

QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
    border: 1px solid #f97316;
    background-color: #1a1510;
}

QComboBox:hover {
    border-color: #f97316;
}

QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 24px;
    border-left: 1px solid #7c4a26;
    border-top-right-radius: 3px;
    border-bottom-right-radius: 3px;
    background-color: #1c1611;
}

QComboBox::drop-down:hover {
    background-color: #2a1e15;
}

QComboBox::down-arrow {
    image: url(sqassets:arrow_down.png);
    width: 12px;
    height: 12px;
}

QComboBox QAbstractItemView {
    background-color: #111111;
    color: #f5f5f5;
    border: 1px solid #7c4a26;
    selection-background-color: #1c2b1f;
    selection-color: #4ade80;
    outline: none;
}

/* CheckBox */
QCheckBox {
    color: #f5f5f5;
    spacing: 6px;
}

QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 1px solid #7c4a26;
    border-radius: 3px;
    background-color: #141414;
}

QCheckBox::indicator:checked {
    background-color: #22c55e;
    border-color: #4ade80;
    image: url(sqassets:checkmark.png);
}

/* Sliders: barras finas de audio, progreso del vídeo y ecualizador en VERDE VIVO */
QSlider::groove:horizontal {
    border: none;
    height: 3px;
    background: #2b1d12;
    border-radius: 1px;
}

QSlider::sub-page:horizontal {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #15803d, stop:0.6 #22c55e, stop:1 #4ade80);
    border-radius: 1px;
}

QSlider::handle:horizontal {
    background: #4ade80;
    border: 1px solid #f97316;
    width: 10px;
    height: 10px;
    margin: -4px 0;
    border-radius: 2px;
}

QSlider::handle:horizontal:hover {
    background: #ffffff;
    border-color: #fb923c;
    width: 12px;
    height: 12px;
    margin: -5px 0;
}

QSlider::groove:vertical {
    border: none;
    width: 3px;
    background: #2b1d12;
    border-radius: 1px;
}

QSlider::sub-page:vertical {
    background: #2b1d12;
    border-radius: 1px;
}

QSlider::add-page:vertical {
    background: qlineargradient(x1:0, y1:1, x2:0, y2:0, stop:0 #15803d, stop:0.6 #22c55e, stop:1 #4ade80);
    border-radius: 1px;
}

QSlider::handle:vertical {
    background: #4ade80;
    border: 1px solid #f97316;
    width: 10px;
    height: 10px;
    margin: 0 -4px;
    border-radius: 2px;
}

QSlider::handle:vertical:hover {
    background: #ffffff;
    border-color: #fb923c;
}

/* Listas y tablas */
QListWidget, QTableWidget, QTreeView {
    background-color: #101010;
    color: #f5f5f5;
    border: 1px solid #7c4a26;
    border-radius: 4px;
    padding: 3px;
}

QListWidget::item, QTableWidget::item {
    padding: 6px 10px;
    border-radius: 3px;
    border-bottom: 1px solid #261a11;
}

QListWidget::item:hover, QTableWidget::item:hover {
    background-color: #1a1410;
    color: #ffffff;
}

QListWidget::item:selected, QTableWidget::item:selected {
    background-color: #16261a;
    color: #4ade80;
    border-left: 3px solid #f97316;
}

/* Scrollbars */
QScrollBar:vertical {
    background: #0a0a0a;
    width: 7px;
    margin: 0px;
}

QScrollBar::handle:vertical {
    background: #7c4a26;
    min-height: 20px;
    border-radius: 3px;
}

QScrollBar::handle:vertical:hover {
    background: #22c55e;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: none;
    height: 0px;
}

QScrollBar:horizontal {
    background: #0a0a0a;
    height: 7px;
    margin: 0px;
}

QScrollBar::handle:horizontal {
    background: #7c4a26;
    min-width: 20px;
    border-radius: 3px;
}

QScrollBar::handle:horizontal:hover {
    background: #22c55e;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal,
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {
    background: none;
    width: 0px;
}

/* Barra de progreso en VERDE VIVO con borde naranja/marrón */
QProgressBar {
    border: 1px solid #7c4a26;
    border-radius: 4px;
    text-align: center;
    background-color: #141414;
    color: #ffffff;
    font-weight: 600;
    font-size: 11px;
    min-height: 18px;
}

QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #15803d, stop:0.6 #22c55e, stop:1 #4ade80);
    border-radius: 3px;
}

/* Tooltips */
QToolTip {
    background-color: #0f0f0f;
    color: #4ade80;
    border: 1px solid #f97316;
    padding: 4px 8px;
    border-radius: 3px;
    font-size: 11px;
}

/* Títulos y GroupBox (líneas marrón/naranja) */
QLabel.section-title {
    color: #4ade80;
    font-size: 13px;
    font-weight: bold;
    padding: 4px 0px;
}

QLabel.time-label {
    color: #4ade80;
    font-family: 'Consolas', 'Cascadia Code', monospace;
    font-size: 12px;
    font-weight: 600;
}

QGroupBox {
    border: 1px solid #7c4a26;
    border-radius: 4px;
    margin-top: 10px;
    padding-top: 10px;
    font-weight: bold;
    color: #f5f5f5;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 10px;
    padding: 0 5px;
    color: #fb923c;
}
"""
