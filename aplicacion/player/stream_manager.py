"""
Gestor de streaming en red y descargas multimedia utilizando yt-dlp.
Separa la descarga del vídeo (priorizando H.264/AAC compatible con Windows) de la descarga
de subtítulos web para que un error en subtítulos (ej. HTTP 429) nunca impida descargar ni
reproducir el vídeo, limpiando archivos inútiles y ofreciendo generación automática si faltan.
"""
import glob
import os
import re
from typing import Optional, Dict, Any
from PyQt6.QtCore import QThread, pyqtSignal, QTimer
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QComboBox, QCheckBox, QProgressBar, QGroupBox, QFileDialog
)
import imageio_ffmpeg
import yt_dlp

_ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


def _clean_ytdlp_error(err: Any) -> str:
    """Elimina códigos ANSI de color de los mensajes de yt-dlp para mostrar texto limpio."""
    return _ANSI_RE.sub("", str(err)).strip()


def cleanup_useless_download_files(media_path: str):
    """Elimina archivos temporales (.part, .ytdl) o subtítulos vacíos/corruptos tras una descarga."""
    if not media_path:
        return
    base, _ = os.path.splitext(media_path)
    escaped = glob.escape(base)

    # 1. Borrar residuos temporales .part / .ytdl / .temp
    for pattern in (escaped + "*.part*", escaped + "*.ytdl", escaped + "*.temp.*"):
        for f in glob.glob(pattern):
            if os.path.abspath(f) != os.path.abspath(media_path):
                try:
                    os.remove(f)
                except Exception:
                    pass

    # 2. Borrar subtítulos vacíos o inválidos (sin marcas de tiempo -->)
    for ext in ("*.srt", "*.vtt"):
        for f in glob.glob(escaped + "." + ext) + glob.glob(escaped + ext[1:]):
            try:
                if os.path.getsize(f) == 0:
                    os.remove(f)
                    continue
                with open(f, "r", encoding="utf-8", errors="replace") as fh:
                    sample = fh.read(4096)
                if "-->" not in sample:
                    os.remove(f)
            except Exception:
                try:
                    os.remove(f)
                except Exception:
                    pass


class StreamResolver:
    @staticmethod
    def resolve_url(url: str) -> Optional[Dict[str, Any]]:
        """Extrae la URL directa del stream multimedia reproducible sin descargar el archivo."""
        ydl_opts = {
            'format': 'best[vcodec^=avc1][ext=mp4]/best[ext=mp4]/best',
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
            print(f"[StreamResolver] Error resolviendo URL {url}: {_clean_ytdlp_error(e)}")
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
    progress_signal = pyqtSignal(float, str)        # porcentaje (0-100), mensaje de estado
    subtitle_notice_signal = pyqtSignal(str)        # aviso integrado si fallan los subtítulos web
    finished_signal = pyqtSignal(bool, str, str)    # éxito, ruta o error, aviso de subtítulos

    def __init__(self, url: str, output_folder: str, audio_only: bool = False, download_subtitles: bool = True):
        super().__init__()
        self.url = url
        self.output_folder = output_folder
        self.audio_only = audio_only
        self.download_subtitles = download_subtitles
        self._is_cancelled = False

    def run(self):
        os.makedirs(self.output_folder, exist_ok=True)
        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        final_filename = ""
        sub_notice = ""

        def ydl_hook(d):
            if self._is_cancelled:
                raise Exception("Descarga cancelada por el usuario")
            if d['status'] == 'downloading':
                total = d.get('total_bytes') or d.get('total_bytes_estimate') or 0
                downloaded = d.get('downloaded_bytes', 0)
                speed = d.get('speed', 0) or 0
                eta = d.get('eta', 0) or 0

                pct = (downloaded / total * 92.0) if total > 0 else 0.0
                speed_str = f"{speed / (1024 * 1024):.1f} MB/s" if speed else "Calculando..."
                msg = f"{min(92.0, pct):.1f}% a {speed_str} (ETA: {eta}s)"
                self.progress_signal.emit(min(92.0, pct), msg)
            elif d['status'] == 'finished':
                self.progress_signal.emit(93.0, "Procesando y finalizando archivo multimedia...")

        out_template = os.path.join(self.output_folder, '%(title)s.%(ext)s')
        ydl_opts = {
            'outtmpl': out_template,
            'progress_hooks': [ydl_hook],
            'quiet': True,
            'no_warnings': True,
            'noplaylist': True,
            'nocolor': True,
            'ffmpeg_location': ffmpeg_exe,
            'writesubtitles': False,
            'writeautomaticsub': False,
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
            # Priorizar H.264 (avc1) + AAC (mp4a) para máxima compatibilidad nativa en Windows
            # (evita descargar vídeos AV1 que fallan al reproducirse en sistemas sin extensión AV1)
            ydl_opts.update({
                'format': (
                    'bestvideo[vcodec^=avc1][ext=mp4]+bestaudio[acodec^=mp4a][ext=m4a]/'
                    'bestvideo[vcodec^=avc1]+bestaudio/'
                    'bestvideo[ext=mp4]+bestaudio[ext=m4a]/'
                    'best[ext=mp4]/best'
                ),
                'merge_output_format': 'mp4',
            })

        # --- FASE 1: Descargar el vídeo o audio sin que un fallo de subtítulos pueda abortarlo ---
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(self.url, download=True)
                if not info:
                    self.finished_signal.emit(False, "No se pudo obtener información del enlace.", "")
                    return
                prepared = ydl.prepare_filename(info)
                base, _ = os.path.splitext(prepared)
                if self.audio_only:
                    final_filename = base + ".mp3"
                elif os.path.exists(base + ".mp4"):
                    final_filename = base + ".mp4"
                else:
                    final_filename = prepared

                if not os.path.exists(final_filename):
                    self.finished_signal.emit(False, "No se encontró el archivo resultante tras la descarga.", "")
                    return
        except Exception as e:
            if final_filename:
                cleanup_useless_download_files(final_filename)
            self.finished_signal.emit(False, _clean_ytdlp_error(e), "")
            return

        # --- FASE 2: Intentar descargar subtítulos por separado (si falla, se ignora y se limpia) ---
        if self.download_subtitles and not self.audio_only and not self._is_cancelled:
            self.progress_signal.emit(95.0, "Vídeo descargado. Buscando subtítulos en la web...")
            base_no_ext, _ = os.path.splitext(final_filename)
            sub_opts = {
                'outtmpl': base_no_ext + '.%(ext)s',
                'skip_download': True,
                'writesubtitles': True,
                'writeautomaticsub': True,
                'subtitleslangs': ['es', 'en'],
                'subtitlesformat': 'srt/vtt/best',
                'quiet': True,
                'no_warnings': True,
                'noplaylist': True,
                'nocolor': True,
                'sleep_subtitles': 1,
                'ffmpeg_location': ffmpeg_exe,
            }
            try:
                with yt_dlp.YoutubeDL(sub_opts) as ydl_sub:
                    ydl_sub.download([self.url])
            except Exception as sub_err:
                clean_err = _clean_ytdlp_error(sub_err)
                if "429" in clean_err:
                    sub_notice = "La web bloqueó temporalmente la descarga de subtítulos (HTTP 429). Se ignoró y se conservó el vídeo."
                else:
                    sub_notice = f"No se pudieron descargar subtítulos web ({clean_err}). Se conservó el vídeo."

            # Limpiar cualquier archivo temporal o subtítulo vacío/inútil
            cleanup_useless_download_files(final_filename)

            if not find_matching_subtitle(final_filename):
                if not sub_notice:
                    sub_notice = "No se encontraron subtítulos en la web para este vídeo."
                self.subtitle_notice_signal.emit(sub_notice)

        cleanup_useless_download_files(final_filename)
        self.progress_signal.emit(100.0, "¡Descarga completada!")
        self.finished_signal.emit(True, final_filename, sub_notice)

    def cancel(self):
        self._is_cancelled = True


def find_matching_subtitle(media_path: str) -> Optional[str]:
    """Busca un archivo de subtítulos (.srt o .vtt) válido y no vacío asociado al vídeo."""
    base, _ = os.path.splitext(media_path)
    priority_suffixes = [
        ".srt", ".vtt", "_auto.srt",
        ".es.srt", ".es.vtt", ".es-ES.srt", ".es-ES.vtt", ".es-419.srt", ".es-419.vtt",
        ".en.srt", ".en.vtt", ".en-US.srt", ".en-US.vtt"
    ]
    for suffix in priority_suffixes:
        cand = base + suffix
        if os.path.exists(cand) and os.path.getsize(cand) > 0:
            return cand
    for ext in ("*.srt", "*.vtt"):
        matches = [m for m in glob.glob(glob.escape(base) + "." + ext) if os.path.getsize(m) > 0]
        if matches:
            return matches[0]
    return None


class StreamDownloadDialog(QDialog):
    """Ventana para descargar vídeos/audios de YouTube u otras webs (con subtítulos o generación automática)."""
    file_downloaded = pyqtSignal(str, bool, str)   # (ruta_local, generar_sub_auto_si_falta, aviso_subtitulos)
    stream_resolved = pyqtSignal(str, str)         # (stream_url, title)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Descargar / Abrir URL (YouTube y Web) - SquirrelMedia")
        self.resize(640, 430)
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
            "Pega un enlace de YouTube u otra web compatible para descargarlo en formato compatible "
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
        opt_grp = QGroupBox("Opciones de Descarga y Subtítulos")
        opt_layout = QVBoxLayout(opt_grp)

        row_fmt = QHBoxLayout()
        row_fmt.addWidget(QLabel("Formato:"))
        self.combo_mode = QComboBox()
        self.combo_mode.addItems(["Vídeo completo (MP4 H.264)", "Solo Audio (MP3 192 kbps)"])
        self.combo_mode.currentIndexChanged.connect(self._on_mode_changed)
        row_fmt.addWidget(self.combo_mode, 1)
        opt_layout.addLayout(row_fmt)

        self.chk_subs = QCheckBox("Intentar descargar subtítulos web (.srt / .vtt)")
        self.chk_subs.setChecked(True)
        opt_layout.addWidget(self.chk_subs)

        self.chk_auto_gen_fallback = QCheckBox("Si no se encuentran subtítulos en la web, generarlos automáticamente")
        self.chk_auto_gen_fallback.setChecked(True)
        self.chk_auto_gen_fallback.setToolTip(
            "Si la web no ofrece subtítulos o falla su descarga, SquirrelMedia los generará en local tras descargar el vídeo"
        )
        opt_layout.addWidget(self.chk_auto_gen_fallback)

        row_dir = QHBoxLayout()
        row_dir.addWidget(QLabel("Guardar en:"))
        self.txt_folder = QLineEdit(self.default_folder)
        row_dir.addWidget(self.txt_folder, 1)
        btn_dir = QPushButton("Examinar...")
        btn_dir.clicked.connect(self._browse_folder)
        row_dir.addWidget(btn_dir)
        opt_layout.addLayout(row_dir)

        layout.addWidget(opt_grp)

        # Progreso y aviso integrado (sin popups molestos si fallan subtítulos)
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)

        self.lbl_status = QLabel("Listo. Pega un enlace para empezar.")
        self.lbl_status.setStyleSheet("color: #fb923c; font-weight: bold; font-size: 11.5px;")
        layout.addWidget(self.lbl_status)

        self.lbl_notice = QLabel("")
        self.lbl_notice.setWordWrap(True)
        self.lbl_notice.setVisible(False)
        self.lbl_notice.setStyleSheet(
            "background-color: #1a120b; border: 1px solid #f97316; border-left: 4px solid #f97316; "
            "border-radius: 4px; padding: 7px 10px; color: #fde68a; font-size: 11px;"
        )
        layout.addWidget(self.lbl_notice)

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

        self.btn_close = QPushButton("Cerrar")
        self.btn_close.setMinimumHeight(34)
        self.btn_close.clicked.connect(self.close)
        btn_row.addWidget(self.btn_close)

        layout.addLayout(btn_row)

    def _show_inline_notice(self, text: str, is_error: bool = False):
        if not text:
            self.lbl_notice.setVisible(False)
            return
        border = "#ef4444" if is_error else "#f97316"
        fg = "#fecaca" if is_error else "#fde68a"
        self.lbl_notice.setStyleSheet(
            f"background-color: #1a120b; border: 1px solid {border}; border-left: 4px solid {border}; "
            f"border-radius: 4px; padding: 7px 10px; color: {fg}; font-size: 11px;"
        )
        self.lbl_notice.setText(text)
        self.lbl_notice.setVisible(True)

    def _on_mode_changed(self, idx: int):
        is_video = (idx == 0)
        self.chk_subs.setEnabled(is_video)
        self.chk_auto_gen_fallback.setEnabled(is_video)

    def _browse_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Seleccionar carpeta de descarga", self.txt_folder.text())
        if folder:
            self.txt_folder.setText(folder)

    def _set_busy(self, busy: bool):
        self.btn_download.setEnabled(not busy)
        self.btn_stream.setEnabled(not busy)
        self.txt_url.setEnabled(not busy)
        self.combo_mode.setEnabled(not busy)
        is_video = (self.combo_mode.currentIndex() == 0)
        self.chk_subs.setEnabled((not busy) and is_video)
        self.chk_auto_gen_fallback.setEnabled((not busy) and is_video)
        self.btn_cancel.setEnabled(busy)

    def start_download(self):
        url = self.txt_url.text().strip()
        if not url:
            self._show_inline_notice("Pega una URL válida (por ejemplo de YouTube) antes de descargar.", is_error=True)
            return

        folder = self.txt_folder.text().strip() or self.default_folder
        audio_only = (self.combo_mode.currentIndex() == 1)
        dl_subs = self.chk_subs.isChecked() and not audio_only

        self._show_inline_notice("")
        self._set_busy(True)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.lbl_status.setStyleSheet("color: #fb923c; font-weight: bold; font-size: 11.5px;")
        self.lbl_status.setText("Conectando e iniciando descarga del vídeo...")

        self.download_worker = DownloadWorker(url, folder, audio_only=audio_only, download_subtitles=dl_subs)
        self.download_worker.progress_signal.connect(self._on_download_progress)
        self.download_worker.subtitle_notice_signal.connect(lambda m: self._show_inline_notice(f"Aviso de subtítulos: {m}"))
        self.download_worker.finished_signal.connect(self._on_download_finished)
        self.download_worker.start()

    def _on_download_progress(self, pct: float, msg: str):
        self.progress_bar.setValue(int(pct))
        self.lbl_status.setText(msg)

    def _on_download_finished(self, ok: bool, path_or_err: str, sub_notice: str):
        self._set_busy(False)
        if ok and os.path.exists(path_or_err):
            self.progress_bar.setValue(100)
            sub = find_matching_subtitle(path_or_err)
            audio_only = (self.combo_mode.currentIndex() == 1)
            should_auto_gen = (not audio_only) and (sub is None) and self.chk_auto_gen_fallback.isChecked()

            if sub:
                self.lbl_status.setStyleSheet("color: #4ade80; font-weight: bold; font-size: 11.5px;")
                self.lbl_status.setText(f"¡Descargado! {os.path.basename(path_or_err)} (+ subtítulos)")
            else:
                self.lbl_status.setStyleSheet("color: #4ade80; font-weight: bold; font-size: 11.5px;")
                self.lbl_status.setText(f"¡Vídeo descargado! {os.path.basename(path_or_err)}")
                if sub_notice:
                    extra = " Se iniciará la generación automática de subtítulos." if should_auto_gen else ""
                    self._show_inline_notice(f"{sub_notice}{extra}", is_error=False)

            # Mantener la ventana abierta al finalizar para que el usuario vea el resultado,
            # el aviso de subtítulos o pueda descargar otro enlace sin reabrirla.
            self.file_downloaded.emit(path_or_err, should_auto_gen, sub_notice)
        else:
            self.lbl_status.setStyleSheet("color: #ef4444; font-weight: bold; font-size: 11.5px;")
            self.lbl_status.setText("No se pudo completar la descarga.")
            if "cancelada" not in path_or_err.lower():
                self._show_inline_notice(f"Error al descargar el enlace: {path_or_err}", is_error=True)

    def start_stream(self):
        url = self.txt_url.text().strip()
        if not url:
            self._show_inline_notice("Pega una URL válida para reproducir en streaming.", is_error=True)
            return

        self._show_inline_notice("")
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
            self._show_inline_notice(str(payload), is_error=True)

    def cancel_download(self):
        if self.download_worker and self.download_worker.isRunning():
            self.download_worker.cancel()
            self.lbl_status.setText("Cancelando descarga...")
            self.btn_cancel.setEnabled(False)
