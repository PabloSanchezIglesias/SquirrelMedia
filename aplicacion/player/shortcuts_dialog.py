"""
Diálogo de Chuletilla de Atajos de Teclado de SquirrelMedia.
Muestra todas las combinaciones de teclas organizadas de forma visual y clara.
"""
import os
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTabWidget, QTableWidget, QTableWidgetItem, QHeaderView
)
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QDesktopServices
from .styles import get_app_base_dir

SHORTCUTS_DATA = {
    "🎬 Reproducción y Cuadro a Cuadro": [
        ("Espacio", "Reproducir o pausar la reproducción multimedia"),
        (".", "Avanzar exactamente 1 fotograma (Frame forward)"),
        (",", "Retroceder exactamente 1 fotograma (Frame backward)"),
        ("D", "Avanzar 1 fotograma (Atajo alternativo rápido)"),
        ("Shift + Flecha Der", "Paso de fotograma adelante (+1 frame)"),
        ("Shift + Flecha Izq", "Paso de fotograma atrás (-1 frame)"),
        ("Retroceso (Backspace)", "Detener la reproducción por completo"),
        ("Inicio (Home)", "Ir al principio del vídeo (00:00:00)"),
        ("RePág (Page Up)", "Reproducir archivo/pista anterior en la cola"),
        ("AvPág (Page Down)", "Reproducir archivo/pista siguiente en la cola")
    ],
    "⏩ Navegación y Salto Temporal": [
        ("Flecha Derecha", "Salto corto hacia adelante (+5 segundos)"),
        ("Flecha Izquierda", "Salto corto hacia atrás (-5 segundos)"),
        ("Ctrl + Flecha Der", "Salto medio hacia adelante (+30 segundos)"),
        ("Ctrl + Flecha Izq", "Salto medio hacia atrás (-30 segundos)"),
        ("Rueda del ratón", "Subir / Bajar volumen en pasos de 5%"),
        ("Doble clic en visor", "Alternar modo Pantalla Completa"),
        ("Clic izquierdo en visor", "Reproducir / Pausar")
    ],
    "📺 Aspecto y Pantalla": [
        ("Enter / F", "Alternar Pantalla Completa"),
        ("Escape (Esc)", "Salir del modo Pantalla Completa"),
        ("1", "Relación de aspecto: Automático (Original del contenedor)"),
        ("2", "Relación de aspecto: Forzar 16:9 Panorámico"),
        ("3", "Relación de aspecto: Forzar 4:3 Clásico (con pillarbox)"),
        ("4", "Relación de aspecto: Forzar 21:9 Ultra-Panorámico"),
        ("5", "Relación de aspecto: Expandir / Rellenar pantalla completa")
    ],
    "🔊 Audio, Volumen y Filtros": [
        ("Flecha Arriba", "Aumentar volumen (+5%)"),
        ("Flecha Abajo", "Reducir volumen (-5%)"),
        ("M", "Silenciar / Activar sonido (Mute)"),
        ("F7", "Centro de Control: Ecualizador, Espectro FFT y Filtros de Imagen"),
        ("C", "Aumentar velocidad de reproducción (+0.1x)"),
        ("X", "Reducir velocidad de reproducción (-0.1x)"),
        ("Z", "Restablecer velocidad normal (1.0x)")
    ],
    "⚙️ Bucles A-B y Herramientas": [
        ("[", "Fijar punto inicial A para bucle de repetición"),
        ("]", "Fijar punto final B para bucle de repetición"),
        ("\\", "Cancelar y limpiar bucle A-B"),
        ("Ctrl + E", "Capturar fotograma actual a archivo de imagen PNG"),
        ("Ctrl + K", "Abrir Estudio de Compresión y Transcodificación"),
        ("Ctrl + U", "Descargar / Abrir URL de YouTube o Web (con subtítulos)"),
        ("S / Alt + S", "Activar o desactivar la visualización de subtítulos"),
        ("F8", "Mostrar / Ocultar Panel Lateral de Cola, Códecs y Subtítulos"),
        ("Ctrl + O", "Abrir archivos multimedia mediante explorador"),
        ("F1", "Abrir esta Chuletilla de Atajos de Teclado")
    ]
}

class ShortcutsHelpDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Chuletilla de Atajos de Teclado - SquirrelMedia")
        self.resize(740, 560)
        self.setStyleSheet("""
            QDialog {
                background-color: #0a0a0a;
                color: #f5f5f5;
            }
            QTableWidget {
                background-color: #111111;
                color: #f5f5f5;
                gridline-color: #5c3a21;
                border: 1px solid #7c4a26;
                border-radius: 4px;
                font-size: 12px;
            }
            QHeaderView::section {
                background-color: #161616;
                color: #fb923c;
                font-weight: bold;
                border: 1px solid #7c4a26;
                padding: 6px;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(14)

        # Cabecera
        header_layout = QHBoxLayout()
        title = QLabel("Guía Rápida de Atajos de Teclado")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #4ade80;")
        header_layout.addWidget(title)
        header_layout.addStretch()

        badge = QLabel("SQUIRRELMEDIA")
        badge.setStyleSheet("""
            background-color: #16a34a;
            color: #ffffff;
            font-size: 10px;
            font-weight: bold;
            padding: 4px 10px;
            border-radius: 3px;
        """)
        header_layout.addWidget(badge)
        layout.addLayout(header_layout)

        subtitle = QLabel("Accede rápidamente a las funciones clave de reproducción, salto fotograma a fotograma y ratios de pantalla:")
        subtitle.setStyleSheet("color: #d6b89c; font-size: 11px;")
        layout.addWidget(subtitle)

        # Pestañas por categorías
        tabs = QTabWidget()
        for cat_name, items in SHORTCUTS_DATA.items():
            table = QTableWidget(len(items), 2)
            table.setHorizontalHeaderLabels(["Combinación de Teclas", "Acción Ejecutada"])
            table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
            table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
            table.verticalHeader().setVisible(False)
            table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
            table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

            for row_idx, (key, desc) in enumerate(items):
                item_key = QTableWidgetItem(f"  {key}  ")
                item_key.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                item_key.setForeground(Qt.GlobalColor.yellow)
                
                item_desc = QTableWidgetItem(f" {desc}")
                table.setItem(row_idx, 0, item_key)
                table.setItem(row_idx, 1, item_desc)

            tabs.addTab(table, cat_name)

        layout.addWidget(tabs)

        # Botonera inferior (botones de texto completos, sin restricción de tamaño de icono)
        btn_layout = QHBoxLayout()

        btn_open_file = QPushButton("Abrir Chuletilla en Markdown (.md)")
        btn_open_file.setMinimumHeight(34)
        btn_open_file.clicked.connect(self._open_markdown_file)
        btn_layout.addWidget(btn_open_file)

        btn_layout.addStretch()

        btn_close = QPushButton("Cerrar (Esc)")
        btn_close.setProperty("class", "accent-btn")
        btn_close.setMinimumHeight(34)
        btn_close.setMinimumWidth(110)
        btn_close.clicked.connect(self.accept)
        btn_layout.addWidget(btn_close)

        layout.addLayout(btn_layout)

    def _open_markdown_file(self):
        candidates = [
            os.path.join(get_app_base_dir(), "CHULETILLA_ATAJOS.md"),
            os.path.join(os.path.dirname(get_app_base_dir()), "CHULETILLA_ATAJOS.md"),
        ]
        for md_path in candidates:
            if os.path.exists(md_path):
                QDesktopServices.openUrl(QUrl.fromLocalFile(md_path))
                return
