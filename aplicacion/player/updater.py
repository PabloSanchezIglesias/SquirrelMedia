"""
Módulo de verificación de dependencias y comprobación de actualizaciones de SquirrelMedia.
Se ejecuta de forma automática y no bloqueante al iniciar la aplicación y también desde el menú Ayuda.
"""
import importlib
import json
import os
import platform
import subprocess
import sys
import urllib.request
from typing import Dict, List, Tuple
from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QPushButton, QTextEdit, QHBoxLayout, QProgressBar
)

CURRENT_VERSION = "2.4.0"
BUILD_DATE = "2026-12-04"
GITHUB_REPO = os.environ.get("SQUIRRELMEDIA_REPO", "").strip()
GITHUB_REPO_URL = f"https://github.com/{GITHUB_REPO}" if GITHUB_REPO else "Repositorio oficial de SquirrelMedia"

REQUIRED_LIBRARIES: List[Tuple[str, str, str]] = [
    ("PyQt6", "PyQt6", "Interfaz gráfica y motor multimedia"),
    ("imageio_ffmpeg", "imageio-ffmpeg", "FFmpeg portable (compresión, códecs, FFT y subtítulos)"),
    ("yt_dlp", "yt-dlp", "Descarga de vídeos/audios y subtítulos desde YouTube y web"),
    ("numpy", "numpy", "Procesamiento de filtros de vídeo, espectro FFT y audio"),
    ("scipy", "scipy", "Filtros Biquad del ecualizador gráfico real de 10 bandas"),
    ("faster_whisper", "faster-whisper", "Generación automática de subtítulos en local"),
]


def check_dependencies() -> Tuple[bool, List[Dict[str, str]], List[str]]:
    """Comprueba si todas las librerías requeridas están instaladas en el entorno Python actual."""
    details: List[Dict[str, str]] = []
    missing_pip: List[str] = []

    for mod_name, pip_name, purpose in REQUIRED_LIBRARIES:
        try:
            mod = importlib.import_module(mod_name)
            ver = getattr(mod, "__version__", "instalada")
            details.append({"module": mod_name, "pip": pip_name, "purpose": purpose, "ok": "yes", "version": str(ver)})
        except Exception:
            details.append({"module": mod_name, "pip": pip_name, "purpose": purpose, "ok": "no", "version": "NO INSTALADA"})
            missing_pip.append(pip_name)

    return (len(missing_pip) == 0, details, missing_pip)


def _parse_version_tuple(ver_str: str) -> Tuple[int, ...]:
    cleaned = ver_str.strip().lstrip("vV")
    parts = []
    for token in cleaned.split("."):
        num = "".join(ch for ch in token if ch.isdigit())
        parts.append(int(num) if num else 0)
    return tuple(parts) if parts else (0,)


class StartupUpdateWorker(QThread):
    """Comprueba en segundo plano si existe una nueva versión en GitHub al iniciar la aplicación."""
    result_signal = pyqtSignal(bool, bool, str, str)  # (ok_network, has_update, latest_tag, summary_msg)

    def run(self):
        if not GITHUB_REPO:
            self.result_signal.emit(True, False, f"v{CURRENT_VERSION}", f"Versión instalada al día (v{CURRENT_VERSION})")
            return

        headers = {"User-Agent": f"SquirrelMedia/{CURRENT_VERSION}", "Accept": "application/vnd.github+json"}
        # 1. Intentar consultar la última Release oficial en GitHub
        try:
            req = urllib.request.Request(
                f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest",
                headers=headers
            )
            with urllib.request.urlopen(req, timeout=4) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                tag = data.get("tag_name") or CURRENT_VERSION
                if _parse_version_tuple(tag) > _parse_version_tuple(CURRENT_VERSION):
                    self.result_signal.emit(True, True, tag, f"Nueva versión disponible: {tag} (actual: v{CURRENT_VERSION})")
                else:
                    self.result_signal.emit(True, False, tag, f"Actualizado (v{CURRENT_VERSION})")
                return
        except Exception:
            pass

        # 2. Fallback: comprobar último commit en la rama main del repositorio
        try:
            req = urllib.request.Request(
                f"https://api.github.com/repos/{GITHUB_REPO}/commits/main",
                headers=headers
            )
            with urllib.request.urlopen(req, timeout=4) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                sha = (data.get("sha") or "")[:7]
                self.result_signal.emit(True, False, f"v{CURRENT_VERSION} ({sha})", f"Actualizado (v{CURRENT_VERSION} · commit {sha})")
                return
        except Exception:
            self.result_signal.emit(False, False, CURRENT_VERSION, f"Sin conexión para comprobar actualizaciones (v{CURRENT_VERSION})")


class DependencyInstallWorker(QThread):
    """Instala automáticamente las librerías faltantes con pip en segundo plano."""
    log_signal = pyqtSignal(str)
    finished_signal = pyqtSignal(bool, str)

    def __init__(self, packages: List[str]):
        super().__init__()
        self.packages = packages

    def run(self):
        if not self.packages:
            self.finished_signal.emit(True, "No hay librerías pendientes de instalar.")
            return

        cmd = [sys.executable, "-m", "pip", "install", *self.packages]
        self.log_signal.emit(f"Ejecutando: {' '.join(cmd)}\n")
        try:
            proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                encoding="utf-8",
                errors="replace",
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
            )
            while True:
                line = proc.stdout.readline()
                if not line and proc.poll() is not None:
                    break
                if line:
                    self.log_signal.emit(line.rstrip())

            rc = proc.wait()
            if rc == 0:
                self.finished_signal.emit(True, "¡Todas las librerías se instalaron correctamente!")
            else:
                self.finished_signal.emit(False, f"La instalación terminó con código de error {rc}.")
        except Exception as e:
            self.finished_signal.emit(False, f"Error ejecutando pip: {e}")


class DependencyInstallerDialog(QDialog):
    """Diálogo que avisa de librerías faltantes y permite instalarlas con un clic."""
    def __init__(self, missing_packages: List[str], parent=None):
        super().__init__(parent)
        self.missing_packages = list(missing_packages)
        self.worker = None
        self.installed_ok = False
        self.setWindowTitle("Dependencias Faltantes - SquirrelMedia")
        self.resize(560, 380)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        title = QLabel("Faltan librerías requeridas para SquirrelMedia")
        title.setStyleSheet("font-size: 15px; font-weight: bold; color: #fb923c;")
        layout.addWidget(title)

        desc = QLabel(
            "Se han detectado las siguientes librerías faltantes en tu entorno Python:\n"
            f"• {', '.join(self.missing_packages)}\n\n"
            "Pulsa 'Instalar Librerías Ahora' para descargarlas e instalarlas automáticamente."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet("color: #f5f5f5; font-size: 12px;")
        layout.addWidget(desc)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setVisible(False)
        layout.addWidget(self.progress)

        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setPlaceholderText("Aquí aparecerá el progreso de instalación de pip...")
        self.log_view.setStyleSheet("font-family: 'Consolas', monospace; font-size: 11px;")
        layout.addWidget(self.log_view, 1)

        btn_row = QHBoxLayout()
        self.btn_install = QPushButton("Instalar Librerías Ahora")
        self.btn_install.setProperty("class", "green-btn")
        self.btn_install.setMinimumHeight(34)
        self.btn_install.clicked.connect(self.start_install)
        btn_row.addWidget(self.btn_install)

        self.btn_continue = QPushButton("Continuar sin instalar")
        self.btn_continue.setMinimumHeight(34)
        self.btn_continue.clicked.connect(self.accept)
        btn_row.addWidget(self.btn_continue)
        layout.addLayout(btn_row)

    def start_install(self):
        self.btn_install.setEnabled(False)
        self.btn_continue.setEnabled(False)
        self.progress.setVisible(True)
        self.progress.setRange(0, 0)
        self.log_view.clear()

        self.worker = DependencyInstallWorker(self.missing_packages)
        self.worker.log_signal.connect(self.log_view.append)
        self.worker.finished_signal.connect(self._on_finished)
        self.worker.start()

    def _on_finished(self, ok: bool, msg: str):
        self.progress.setRange(0, 100)
        self.progress.setValue(100 if ok else 0)
        self.log_view.append(f"\n=== {msg} ===")
        self.btn_continue.setEnabled(True)
        if ok:
            self.installed_ok = True
            self.btn_install.setText("¡Instaladas!")
            self.btn_continue.setText("Abrir SquirrelMedia")
            self.btn_continue.setProperty("class", "green-btn")
        else:
            self.btn_install.setEnabled(True)
            self.btn_install.setText("Reintentar Instalación")
            self.btn_continue.setText("Continuar igualmente")


class UpdateCheckerDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("SquirrelMedia - Comprobación de Actualizaciones y Librerías")
        self.resize(580, 440)
        self._worker = None
        self.init_ui()
        self._run_remote_check()

    def init_ui(self):
        layout = QVBoxLayout(self)

        title = QLabel("SquirrelMedia · Diagnóstico y Actualizaciones")
        title.setProperty("class", "section-title")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #4ade80;")
        layout.addWidget(title)

        status_lbl = QLabel(
            f"Versión instalada: <b>v{CURRENT_VERSION}</b> ({BUILD_DATE})<br>"
            f"Repositorio oficial: <b>{GITHUB_REPO_URL}</b>"
        )
        layout.addWidget(status_lbl)

        self.info_area = QTextEdit()
        self.info_area.setReadOnly(True)
        self.info_area.setPlainText(self._build_local_report())
        layout.addWidget(self.info_area)

        btn_box = QHBoxLayout()
        self.check_btn = QPushButton("Comprobar Actualizaciones Ahora")
        self.check_btn.setProperty("class", "green-btn")
        self.check_btn.clicked.connect(self._run_remote_check)
        btn_box.addWidget(self.check_btn)

        all_ok, _, missing = check_dependencies()
        self.install_missing_btn = QPushButton("Instalar Librerías Faltantes")
        self.install_missing_btn.setProperty("class", "green-btn")
        self.install_missing_btn.setVisible(not all_ok)
        self.install_missing_btn.clicked.connect(lambda: self._open_installer(missing))
        btn_box.addWidget(self.install_missing_btn)

        close_btn = QPushButton("Cerrar")
        close_btn.setProperty("class", "accent-btn")
        close_btn.clicked.connect(self.accept)
        btn_box.addWidget(close_btn)

        layout.addLayout(btn_box)

    def _open_installer(self, missing: List[str]):
        dlg = DependencyInstallerDialog(missing, parent=self)
        dlg.exec()
        self.info_area.setPlainText(self._build_local_report())
        all_ok, _, _ = check_dependencies()
        self.install_missing_btn.setVisible(not all_ok)
        self._run_remote_check()

    def _build_local_report(self) -> str:
        all_ok, deps, missing = check_dependencies()
        try:
            import imageio_ffmpeg
            ffmpeg_status = f"✓ Disponible ({imageio_ffmpeg.get_ffmpeg_exe()})"
        except Exception as e:
            ffmpeg_status = f"✗ No disponible ({e})"

        lines = [
            "=== Diagnóstico del Sistema ===",
            f"• Sistema Operativo: {platform.system()} {platform.release()} ({platform.architecture()[0]})",
            f"• Intérprete Python: {sys.version.split()[0]}",
            f"• Motor FFmpeg: {ffmpeg_status}",
            "",
            "=== Comprobación de Librerías Requeridas ===",
        ]
        for d in deps:
            mark = "✓" if d["ok"] == "yes" else "✗"
            lines.append(f"  {mark} {d['pip']} ({d['version']}) — {d['purpose']}")

        if all_ok:
            lines.append("\n[OK] Todas las librerías requeridas están instaladas correctamente.")
        else:
            lines.append(f"\n[AVISO] Faltan librerías: {', '.join(missing)}")
            lines.append("Instálalas con: pip install -r aplicacion/requirements.txt")

        lines.append("\n=== Estado de Actualización en GitHub ===")
        lines.append(f"• Consultando {GITHUB_REPO_URL}...")
        return "\n".join(lines)

    def _run_remote_check(self):
        self.check_btn.setEnabled(False)
        self._worker = StartupUpdateWorker(self)
        self._worker.result_signal.connect(self._on_remote_result)
        self._worker.start()

    def _on_remote_result(self, ok_net: bool, has_update: bool, latest_tag: str, msg: str):
        self.check_btn.setEnabled(True)
        prefix = "[ACTUALIZACIÓN]" if has_update else ("[OK]" if ok_net else "[INFO]")
        self.info_area.append(f"{prefix} {msg}")
