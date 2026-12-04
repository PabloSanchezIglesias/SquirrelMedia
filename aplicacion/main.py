"""
Punto de Entrada Principal de SquirrelMedia.
Reproductor Multimedia de Escritorio.
"""
import os
import sys

# Usar el backend nativo Windows Media Foundation en Windows para evitar
# mensajes de error de inicialización de codificadores AV1 MFT de Qt FFmpeg.
if os.name == "nt":
    os.environ.setdefault("QT_MEDIA_BACKEND", "windows")

# Asegurar que el directorio de la aplicación esté en el path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

try:
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QIcon
except ImportError:
    print("[AVISO] Falta la librería principal 'PyQt6'.")
    resp = input("¿Deseas instalar automáticamente todas las librerías requeridas ahora? (s/n): ").strip().lower()
    if resp in ("s", "si", "sí", "y", "yes"):
        import subprocess
        req_file = os.path.join(current_dir, "requirements.txt")
        rc = subprocess.call([sys.executable, "-m", "pip", "install", "-r", req_file])
        if rc == 0:
            from PyQt6.QtWidgets import QApplication
            from PyQt6.QtCore import Qt
            from PyQt6.QtGui import QIcon
        else:
            print("[ERROR] No se pudieron instalar las dependencias automáticamente.")
            sys.exit(1)
    else:
        print("Instala las dependencias con: pip install -r aplicacion/requirements.txt")
        sys.exit(1)

from player.styles import register_style_assets, SQUIRRELMEDIA_THEME, get_app_base_dir
from player.updater import check_dependencies, DependencyInstallerDialog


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
    app.setStyleSheet(SQUIRRELMEDIA_THEME)

    logo_path = os.path.join(get_app_base_dir(), "assets", "squirrelmedia_logo.png")
    if os.path.exists(logo_path):
        app.setWindowIcon(QIcon(logo_path))

    # Comprobar librerías solo cuando se ejecuta desde código fuente (el .exe ya las incluye todas)
    if not getattr(sys, "frozen", False):
        all_ok, _, missing = check_dependencies()
        if not all_ok:
            installer = DependencyInstallerDialog(missing)
            installer.exec()

    # Importar MainWindow después de la comprobación/instalación para usar las librerías recién instaladas
    from player.main_window import MainWindow

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
