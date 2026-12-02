"""
Punto de Entrada Principal de SquirrelMedia.
Reproductor Multimedia de Escritorio.
"""
import sys
import os

# Asegurar que el directorio de la aplicación esté en el path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon
from player.styles import register_style_assets
from player.main_window import MainWindow

def main():
    # Habilitar soporte High DPI para pantallas modernas
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("SquirrelMedia")
    app.setOrganizationName("SquirrelMedia")
    app.setApplicationVersion("2.4.0")

    register_style_assets()

    logo_path = os.path.join(current_dir, "assets", "squirrelmedia_logo.png")
    if os.path.exists(logo_path):
        app.setWindowIcon(QIcon(logo_path))

    window = MainWindow()
    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
