"""
Gestor de streaming en red y descargas multimedia utilizando yt-dlp.
Incluye diálogo gráfico para abrir streams o descargar vídeos/audios y subtítulos desde páginas web.
"""
import glob
import os
from typing import Optional, Dict, Any
from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QComboBox, QCheckBox, QProgressBar, QGroupBox, QFileDialog, QMessageBox
)
import imageio_ffmpeg
import yt_dlp


class StreamResolver:
    @staticmethod
    def resolve_url(url: str) -> Optional[Dict[str, Any]]:
        """Extrae la URL directa del stream multimedia reproducible sin descargar el archivo."""
        ydl_opts = {
            'format': 'best[ext=mp4]/best',
            'quiet': True,
            'no_warnings': True,
            'noplaylist': True,
        }
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                if not info:
                    return None
                stream_url = info.get('url')
                title = info.get('title', 'Stream en línea')
                duration = info.get('duration', 0)
                return {
                    'stream_url': stream_url,
                    'title': title,
                    'duration': duration,
                    'thumbnail': info.get('thumbnail', ''),
                    'format': info.get('format', 'Desconocido')
                }
        except Exception as e:
            print(f"[StreamResolver] Error resolviendo URL {url}: {e}")
            return None


class StreamResolveWorker(QThread):
    finished_signal = pyqtSignal(bool, object)

    def __init__(self, url: str):
        super().__init__()
        self.url = url

    def run(self):
        info = StreamResolver.resolve_url(self.url)
        if info and info.get('stream_url'):
            self.finished_signal.emit(True, info)
        else:
            self.finished_signal.emit(False, "No se pudo obtener un enlace de streaming directo para esta URL.")


class DownloadWorker(QThread):
    progress_signal = pyqtSignal(float, str)  # porcentaje (0-100), mensaje de estado
    finished_signal = pyqtSignal(bool, str)   # éxito, ruta de archivo o error

    def __init__(self, url: str, output_folder: str, audio_only: bool = False, download_subtitles: bool = True):
        super().__init__()
        self.url = url
        self.output_folder = output_folder
        self.audio_only = audio_only
        self.download_subtitles = download_subtitles
        self._is_cancelled = False

    def run(self):
        os.makedirs(self.output_folder, exist_ok=True)

        def ydl_hook(d):
            if self._is_cancelled:
                raise Exception("Descarga cancelada por el usuario")
            if d['status'] == 'downloading':
                total = d.get('total_bytes') or d.get('total_bytes_estimate') or 0
                downloaded = d.get('downloaded_bytes', 0)
                speed = d.get('speed', 0) or 0
                eta = d.get('eta', 0) or 0

                pct = (downloaded / total * 100) if total > 0 else 0
                speed_str = f"{speed / (1024 * 1024):.1f} MB/s" if speed else "Calculando..."
                msg = f"{pct:.1f}% a {speed_str} (ETA: {eta}s)"
                self.progress_signal.emit(pct, msg)
            elif d['status'] == 'finished':
                self.progress_signal.emit(98.0, "Procesando y finalizando archivo...")

        out_template = os.path.join(self.output_folder, '%(title)s.%(ext)s')
        ydl_opts = {
            'outtmpl': out_template,
            'progress_hooks': [ydl_hook],
            'quiet': True,
            'no_warnings': True,
            'noplaylist': True,
            'ffmpeg_location': imageio_ffmpeg.get_ffmpeg_exe(),
        }

        if self.audio_only:
            ydl_opts.update({
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            })
        else:
            ydl_opts.update({
                'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
                'merge_output_format': 'mp4',
            })
            if self.download_subtitles:
                # Intenta descargar subtítulos oficiales o automáticos de la página web
                ydl_opts.update({
                    'writesubtitles': True,
                    'writeautomaticsub': True,
                    'subtitleslangs': ['es', 'es-ES', 'es-419', 'en', 'en-US'],
                    'subtitlesformat': 'srt/vtt/best',
                })

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(self.url, download=True)
                if not info:
                    self.finished_signal.emit(False, "No se pudo obtener información del enlace.")
                    return
                filename = ydl.prepare_filename(info)
                base, _ = os.path.splitext(filename)
                if self.audio_only:
                    filename = base + ".mp3"
                elif not os.path.exists(filename) and os.path.exists(base + ".mp4"):
                    filename = base + ".mp4"
                self.progress_signal.emit(100.0, "¡Descarga completada!")
                self.finished_signal.emit(True, filename)
        except Exception as e:
            self.finished_signal.emit(False, str(e))

    def cancel(self):
        self._is_cancelled = True


def find_matching_subtitle(media_path: str) -> Optional[str]:
    """Busca un archivo de subtítulos (.srt o .vtt) asociado al vídeo (incluye sufijos de idioma de yt-dlp)."""
    base, _ = os.path.splitext(media_path)
    priority_suffixes = [
        ".srt", ".vtt", "_auto.srt",
        ".es.srt", ".es.vtt", ".es-ES.srt", ".es-ES.vtt", ".es-419.srt", ".es-419.vtt",
        ".en.srt", ".en.vtt", ".en-US.srt", ".en-US.vtt"
    ]
    for suffix in priority_suffixes:
        cand = base + suffix
        if os.path.exists(cand):
            return cand
    # Búsqueda genérica por prefijo del archivo (ej. Video.es-orig.vtt)
    for ext in ("*.srt", "*.vtt"):
        matches = glob.glob(glob.escape(base) + "." + ext)
        if matches:
            return matches[0]
    return None


class StreamDownloadDialog(QDialog):
    """Ventana para descargar vídeos/audios de YouTube u otras webs (con subtítulos) o reproducir streams."""
    file_downloaded = pyqtSignal(str)          # ruta local descargada
    stream_resolved = pyqtSignal(str, str)     # (stream_url, title)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Descargar / Abrir URL (YouTube y Web) - SquirrelMedia")
        self.resize(620, 360)
        self.download_worker: Optional[DownloadWorker] = None
        self.resolve_worker: Optional[StreamResolveWorker] = None
        self.default_folder = os.path.join(os.path.expanduser("~"), "Downloads")
        if not os.path.isdir(self.default_folder):
            self.default_folder = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        header = QLabel("Descargar Vídeo/Audio desde YouTube o Página Web")
        header.setProperty("class", "section-title")
        header.setStyleSheet("font-size: 15px; font-weight: bold; color: #4ade80;")
        layout.addWidget(header)

        desc = QLabel(
            "Pega un enlace de YouTube u otra web compatible para descargarlo (con sus subtítulos si existen) "
            "o reproducirlo directamente en streaming."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet("color: #d6b89c; font-size: 11.5px;")
        layout.addWidget(desc)

        # URL
        url_grp = QGroupBox("Enlace (URL)")
        url_layout = QVBoxLayout(url_grp)
        self.txt_url = QLineEdit()
        self.txt_url.setPlaceholderText("https://www.youtube.com/watch?v=...")
        url_layout.addWidget(self.txt_url)
        layout.addWidget(url_grp)

        # Opciones de descarga
        opt_grp = QGroupBox("Opciones de Descarga")
        opt_layout = QVBoxLayout(opt_grp)

        row_fmt = QHBoxLayout()
        row_fmt.addWidget(QLabel("Formato:"))
        self.combo_mode = QComboBox()
        self.combo_mode.addItems(["Vídeo completo (MP4)", "Solo Audio (MP3 192 kbps)"])
        self.combo_mode.currentIndexChanged.connect(self._on_mode_changed)
        row_fmt.addWidget(self.combo_mode, 1)
        opt_layout.addLayout(row_fmt)

        self.chk_subs = QCheckBox("Intentar descargar subtítulos automáticamente (.srt / .vtt)")
        self.chk_subs.setChecked(True)
        opt_layout.addWidget(self.chk_subs)

        row_dir = QHBoxLayout()
        row_dir.addWidget(QLabel("Guardar en:"))
        self.txt_folder = QLineEdit(self.default_folder)
        row_dir.addWidget(self.txt_folder, 1)
        btn_dir = QPushButton("Examinar...")
        btn_dir.clicked.connect(self._browse_folder)
        row_dir.addWidget(btn_dir)
        opt_layout.addLayout(row_dir)

        layout.addWidget(opt_grp)

        # Progreso
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)

        self.lbl_status = QLabel("Listo. Pega un enlace para empezar.")
        self.lbl_status.setStyleSheet("color: #fb923c; font-weight: bold; font-size: 11.5px;")
        layout.addWidget(self.lbl_status)

        # Botonera
        btn_row = QHBoxLayout()
        self.btn_download = QPushButton("Descargar y Reproducir")
        self.btn_download.setProperty("class", "green-btn")
        self.btn_download.setMinimumHeight(34)
        self.btn_download.clicked.connect(self.start_download)
        btn_row.addWidget(self.btn_download)

        self.btn_stream = QPushButton("Reproducir Stream")
        self.btn_stream.setProperty("class", "accent-btn")
        self.btn_stream.setMinimumHeight(34)
        self.btn_stream.clicked.connect(self.start_stream)
        btn_row.addWidget(self.btn_stream)

        self.btn_cancel = QPushButton("Cancelar")
        self.btn_cancel.setMinimumHeight(34)
        self.btn_cancel.setEnabled(False)
        self.btn_cancel.clicked.connect(self.cancel_download)
        btn_row.addWidget(self.btn_cancel)

        layout.addLayout(btn_row)

    def _on_mode_changed(self, idx: int):
        self.chk_subs.setEnabled(idx == 0)

    def _browse_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Seleccionar carpeta de descarga", self.txt_folder.text())
        if folder:
            self.txt_folder.setText(folder)

    def _set_busy(self, busy: bool):
        self.btn_download.setEnabled(not busy)
        self.btn_stream.setEnabled(not busy)
        self.txt_url.setEnabled(not busy)
        self.combo_mode.setEnabled(not busy)
        self.chk_subs.setEnabled((not busy) and (self.combo_mode.currentIndex() == 0))
        self.btn_cancel.setEnabled(busy)

    def start_download(self):
        url = self.txt_url.text().strip()
        if not url:
            QMessageBox.warning(self, "Enlace vacío", "Pega una URL válida (por ejemplo de YouTube).")
            return

        folder = self.txt_folder.text().strip() or self.default_folder
        audio_only = (self.combo_mode.currentIndex() == 1)
        dl_subs = self.chk_subs.isChecked() and not audio_only

        self._set_busy(True)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.lbl_status.setText("Conectando con yt-dlp e iniciando descarga...")

        self.download_worker = DownloadWorker(url, folder, audio_only=audio_only, download_subtitles=dl_subs)
        self.download_worker.progress_signal.connect(self._on_download_progress)
        self.download_worker.finished_signal.connect(self._on_download_finished)
        self.download_worker.start()

    def _on_download_progress(self, pct: float, msg: str):
        self.progress_bar.setValue(int(pct))
        self.lbl_status.setText(msg)

    def _on_download_finished(self, ok: bool, path_or_err: str):
        self._set_busy(False)
        if ok and os.path.exists(path_or_err):
            self.progress_bar.setValue(100)
            sub = find_matching_subtitle(path_or_err)
            sub_msg = f" (+ subtítulos: {os.path.basename(sub)})" if sub else ""
            self.lbl_status.setText(f"¡Descargado! {os.path.basename(path_or_err)}{sub_msg}")
            self.file_downloaded.emit(path_or_err)
            self.accept()
        else:
            self.lbl_status.setText("No se pudo completar la descarga.")
            if "cancelada" not in path_or_err.lower():
                QMessageBox.warning(self, "Error de Descarga", f"No se pudo descargar el enlace:\n{path_or_err}")

    def start_stream(self):
        url = self.txt_url.text().strip()
        if not url:
            QMessageBox.warning(self, "Enlace vacío", "Pega una URL válida para reproducir en streaming.")
            return

        self._set_busy(True)
        self.btn_cancel.setEnabled(False)
        self.progress_bar.setRange(0, 0)
        self.lbl_status.setText("Resolviendo enlace de streaming...")

        self.resolve_worker = StreamResolveWorker(url)
        self.resolve_worker.finished_signal.connect(self._on_stream_resolved)
        self.resolve_worker.start()

    def _on_stream_resolved(self, ok: bool, payload: object):
        self._set_busy(False)
        self.progress_bar.setRange(0, 100)
        if ok and isinstance(payload, dict):
            self.progress_bar.setValue(100)
            self.stream_resolved.emit(payload['stream_url'], payload.get('title', 'Stream web'))
            self.accept()
        else:
            self.progress_bar.setValue(0)
            self.lbl_status.setText("No se pudo resolver el stream.")
            QMessageBox.warning(self, "Error de Streaming", str(payload))

    def cancel_download(self):
        if self.download_worker and self.download_worker.isRunning():
            self.download_worker.cancel()
            self.lbl_status.setText("Cancelando descarga...")
            self.btn_cancel.setEnabled(False)
