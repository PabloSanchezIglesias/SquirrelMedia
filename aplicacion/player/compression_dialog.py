"""
Módulo y diálogo de Compresión y Transcodificación Multimedia de SquirrelMedia.
Implementa el requisito de 'Compresión' del programa de la asignatura Multimedia.
Permite transcodificar y comprimir vídeo y audio con selección de códecs (H.264, H.265, VP9, MP3, AAC),
control de resolución, CRF, bitrate y análisis comparativo legible de tamaño, ahorro (%) y ratio de compresión.
"""
import os
import re
import subprocess
import time
from typing import Optional
import imageio_ffmpeg
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QComboBox, QSlider, QProgressBar, QGroupBox, QFileDialog, QMessageBox,
    QGridLayout, QFrame, QTextEdit
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from .styles import get_app_base_dir, get_writable_base_dir

class TranscodeWorker(QThread):
    progress_signal = pyqtSignal(float, str)
    finished_signal = pyqtSignal(bool, str, dict)

    def __init__(self, input_path: str, output_path: str, codec: str, resolution: str,
                 crf: int, video_bitrate: str, audio_bitrate: str, preset: str, is_audio_only: bool):
        super().__init__()
        self.input_path = input_path
        self.output_path = output_path
        self.codec = codec
        self.resolution = resolution
        self.crf = crf
        self.video_bitrate = video_bitrate
        self.audio_bitrate = audio_bitrate
        self.preset = preset
        self.is_audio_only = is_audio_only
        self.process: Optional[subprocess.Popen] = None
        self._is_cancelled = False

    def run(self):
        start_time = time.time()
        orig_size_bytes = os.path.getsize(self.input_path) if os.path.exists(self.input_path) else 0
        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        duration_sec = self._get_input_duration(ffmpeg_exe, self.input_path)

        cmd = [ffmpeg_exe, '-y', '-i', self.input_path]
        is_webm = self.codec == "VP9 (WebM)" or self.output_path.lower().endswith(".webm")

        if self.is_audio_only:
            cmd.extend(['-map', '0:a:0?', '-vn'])
            audio_br = '128k' if self.audio_bitrate == "Copiar original" else self.audio_bitrate
            if self.codec == "MP3":
                cmd.extend(['-c:a', 'libmp3lame', '-b:a', audio_br])
            else:
                cmd.extend(['-c:a', 'aac', '-b:a', audio_br])
        else:
            # Mapear únicamente pista principal de vídeo y audio para evitar fallos con subtítulos/adjuntos incompatibles
            cmd.extend(['-map', '0:v:0', '-map', '0:a?'])

            if self.codec == "H.264 (AVC)":
                cmd.extend(['-c:v', 'libx264', '-preset', self.preset])
            elif self.codec == "H.265 (HEVC)":
                cmd.extend(['-c:v', 'libx265', '-preset', self.preset])
            elif self.codec == "VP9 (WebM)":
                cmd.extend(['-c:v', 'libvpx-vp9', '-deadline', 'good', '-cpu-used', '4'])

            if self.video_bitrate == "Auto (CRF)":
                if self.codec == "VP9 (WebM)":
                    cmd.extend(['-b:v', '0', '-crf', str(self.crf)])
                else:
                    cmd.extend(['-crf', str(self.crf)])
            else:
                cmd.extend(['-b:v', self.video_bitrate])

            if self.resolution == "1080p (1920x1080)":
                cmd.extend(['-vf', 'scale=1920:1080:force_original_aspect_ratio=decrease:force_divisible_by=2'])
            elif self.resolution == "720p (1280x720)":
                cmd.extend(['-vf', 'scale=1280:720:force_original_aspect_ratio=decrease:force_divisible_by=2'])
            elif self.resolution == "480p (854x480)":
                cmd.extend(['-vf', 'scale=854:480:force_original_aspect_ratio=decrease:force_divisible_by=2'])
            elif self.resolution == "360p (640x360)":
                cmd.extend(['-vf', 'scale=640:360:force_original_aspect_ratio=decrease:force_divisible_by=2'])
            elif self.resolution == "50% de la resolución":
                cmd.extend(['-vf', 'scale=trunc(iw/4)*2:trunc(ih/4)*2'])
            else:
                # Asegurar dimensiones pares requeridas por yuv420p en H.264/H.265/VP9
                cmd.extend(['-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2'])

            if is_webm:
                # WebM solo admite audio Opus o Vorbis (AAC falla con código -22 / 4294967274)
                webm_audio_br = '128k' if self.audio_bitrate == "Copiar original" else self.audio_bitrate
                cmd.extend(['-c:a', 'libopus', '-b:a', webm_audio_br])
            elif self.audio_bitrate == "Copiar original":
                cmd.extend(['-c:a', 'copy'])
            else:
                cmd.extend(['-c:a', 'aac', '-b:a', self.audio_bitrate])

            cmd.extend(['-pix_fmt', 'yuv420p'])
            if self.output_path.lower().endswith(".mp4"):
                cmd.extend(['-movflags', '+faststart'])

        cmd.append(self.output_path)

        try:
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                encoding='utf-8',
                errors='replace',
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            )

            time_pattern = re.compile(r'time=(\d+):(\d+):(\d+)\.(\d+)')
            log_lines = []

            while True:
                line = self.process.stdout.readline()
                if not line and self.process.poll() is not None:
                    break

                stripped = line.strip()
                if stripped and not stripped.startswith(("frame=", "size=")):
                    log_lines.append(stripped)
                    if len(log_lines) > 40:
                        log_lines.pop(0)

                if self._is_cancelled:
                    self.process.terminate()
                    if os.path.exists(self.output_path):
                        os.remove(self.output_path)
                    self.finished_signal.emit(False, "Proceso cancelado por el usuario", {})
                    return

                match = time_pattern.search(line)
                if match and duration_sec > 0:
                    h, m, s, _ = match.groups()
                    current_sec = int(h) * 3600 + int(m) * 60 + int(s)
                    pct = min(99.0, (current_sec / duration_sec) * 100)
                    self.progress_signal.emit(pct, f"Comprimiendo: {pct:.1f}% ({current_sec}s / {int(duration_sec)}s)")

            retcode = self.process.wait()
            if retcode == 0 and os.path.exists(self.output_path) and os.path.getsize(self.output_path) > 0:
                elapsed = time.time() - start_time
                new_size_bytes = os.path.getsize(self.output_path)
                saved_bytes = max(0, orig_size_bytes - new_size_bytes)
                reduction_pct = (saved_bytes / orig_size_bytes * 100) if orig_size_bytes > 0 else 0
                ratio = (orig_size_bytes / new_size_bytes) if new_size_bytes > 0 else 1.0

                metrics = {
                    'original_size_mb': orig_size_bytes / (1024 * 1024),
                    'compressed_size_mb': new_size_bytes / (1024 * 1024),
                    'saved_mb': saved_bytes / (1024 * 1024),
                    'reduction_pct': reduction_pct,
                    'ratio': ratio,
                    'elapsed_sec': elapsed
                }
                self.progress_signal.emit(100.0, "¡Compresión finalizada con éxito!")
                self.finished_signal.emit(True, self.output_path, metrics)
            else:
                # Limpiar archivo parcial/vacío si falló la compresión
                if os.path.exists(self.output_path):
                    try:
                        os.remove(self.output_path)
                    except OSError:
                        pass
                signed_code = retcode - (1 << 32) if retcode > 0x7FFFFFFF else retcode
                err_lines = [
                    l for l in log_lines
                    if any(k in l.lower() for k in ("error", "invalid", "failed", "only ", "cannot", "denied", "no such", "not divisible"))
                ]
                detail = "\n".join(err_lines[-3:]) if err_lines else ("\n".join(log_lines[-3:]) if log_lines else "")
                msg = f"Error durante la compresión (código {signed_code})"
                if detail:
                    msg = f"{msg}:\n{detail}"
                self.finished_signal.emit(False, msg, {})

        except Exception as e:
            self.finished_signal.emit(False, str(e), {})

    def _get_input_duration(self, ffmpeg_exe: str, path: str) -> float:
        try:
            cmd = [ffmpeg_exe, '-i', path]
            p = subprocess.Popen(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                universal_newlines=True, encoding='utf-8', errors='replace',
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            )
            _, err = p.communicate()
            match = re.search(r'Duration:\s*(\d+):(\d+):(\d+)\.(\d+)', err)
            if match:
                h, m, s, _ = match.groups()
                return int(h) * 3600 + int(m) * 60 + int(s)
        except Exception:
            pass
        return 0.0

    def cancel(self):
        self._is_cancelled = True
        if self.process:
            try:
                self.process.terminate()
            except Exception:
                pass


class CompressionDialog(QDialog):
    play_file_requested = pyqtSignal(str)

    def __init__(self, current_file: str = "", parent=None):
        super().__init__(parent)
        self.setWindowTitle("Estudio de Compresión y Transcodificación - SquirrelMedia")
        self.resize(740, 700)
        self.current_file = current_file
        self.worker: Optional[TranscodeWorker] = None
        self.last_output_path = ""
        self.last_report_text = ""

        self.init_ui()

    def _create_metric_card(self, title: str, value_text: str, accent_color: str) -> tuple[QFrame, QLabel]:
        card = QFrame()
        card.setStyleSheet(
            f"QFrame {{ background-color: #121212; border: 1px solid #7c4a26; "
            f"border-left: 4px solid {accent_color}; border-radius: 5px; padding: 6px; }}"
        )
        v = QVBoxLayout(card)
        v.setContentsMargins(8, 6, 8, 6)
        v.setSpacing(2)

        lbl_t = QLabel(title)
        lbl_t.setStyleSheet("border: none; color: #d6b89c; font-size: 11px; font-weight: 600;")
        lbl_v = QLabel(value_text)
        lbl_v.setStyleSheet(f"border: none; color: {accent_color}; font-size: 16px; font-weight: bold;")
        v.addWidget(lbl_t)
        v.addWidget(lbl_v)
        return card, lbl_v

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        header = QLabel("Módulo de Compresión y Transcodificación de Medios")
        header.setProperty("class", "section-title")
        header.setStyleSheet("font-size: 16px; font-weight: bold; color: #fb923c; margin-bottom: 2px;")
        layout.addWidget(header)

        desc = QLabel(
            "Reduce el tamaño de tus vídeos y audios eligiendo códec, resolución y nivel de calidad (CRF). "
            "Al finalizar verás de forma clara cuánto espacio se ha ahorrado y la tasa de compresión conseguida."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet("color: #d6b89c; font-size: 11.5px; margin-bottom: 4px;")
        layout.addWidget(desc)

        # 1. Archivo origen
        input_grp = QGroupBox("Archivo Origen")
        in_layout = QHBoxLayout(input_grp)
        self.txt_input = QLineEdit(self.current_file)
        self.txt_input.setPlaceholderText("Selecciona un archivo multimedia para comprimir...")
        btn_browse_in = QPushButton("Examinar...")
        btn_browse_in.clicked.connect(self.browse_input)
        in_layout.addWidget(self.txt_input)
        in_layout.addWidget(btn_browse_in)
        layout.addWidget(input_grp)

        # 2. Configuración de compresión
        cfg_grp = QGroupBox("Parámetros de Compresión y Códec")
        grid = QGridLayout(cfg_grp)
        grid.setSpacing(8)

        grid.addWidget(QLabel("Códec de Salida:"), 0, 0)
        self.combo_codec = QComboBox()
        self.combo_codec.addItems([
            "H.264 (AVC) - Universal",
            "H.265 (HEVC) - Alta Compresión",
            "VP9 (WebM) - Estándar Web",
            "Extraer Audio MP3",
            "Extraer Audio AAC"
        ])
        self.combo_codec.currentIndexChanged.connect(self.on_codec_changed)
        grid.addWidget(self.combo_codec, 0, 1)

        self.lbl_res = QLabel("Resolución Escala:")
        grid.addWidget(self.lbl_res, 0, 2)
        self.combo_res = QComboBox()
        self.combo_res.addItems([
            "Original (Sin cambio)",
            "1080p (1920x1080)",
            "720p (1280x720)",
            "480p (854x480)",
            "360p (640x360)",
            "50% de la resolución"
        ])
        grid.addWidget(self.combo_res, 0, 3)

        self.lbl_crf_title = QLabel("Calidad CRF (18 = Alta, 32 = Máx. Ahorro):")
        grid.addWidget(self.lbl_crf_title, 1, 0, 1, 2)
        self.slider_crf = QSlider(Qt.Orientation.Horizontal)
        self.slider_crf.setRange(18, 35)
        self.slider_crf.setValue(24)
        self.lbl_crf_val = QLabel("24 (Equilibrado)")
        self.slider_crf.valueChanged.connect(self.on_crf_slider_changed)
        grid.addWidget(self.slider_crf, 1, 2)
        grid.addWidget(self.lbl_crf_val, 1, 3)

        grid.addWidget(QLabel("Calidad Audio:"), 2, 0)
        self.combo_audio_br = QComboBox()
        self.combo_audio_br.addItems(["128k", "64k", "96k", "192k", "256k", "Copiar original"])
        grid.addWidget(self.combo_audio_br, 2, 1)

        self.lbl_preset = QLabel("Velocidad Compresión:")
        grid.addWidget(self.lbl_preset, 2, 2)
        self.combo_preset = QComboBox()
        self.combo_preset.addItems(["fast", "ultrafast", "medium", "slow"])
        grid.addWidget(self.combo_preset, 2, 3)

        layout.addWidget(cfg_grp)

        # 3. Archivo destino
        out_grp = QGroupBox("Archivo Destino (Resultado Comprimido)")
        out_layout = QHBoxLayout(out_grp)
        self.txt_output = QLineEdit()
        self.txt_output.setPlaceholderText("Ruta del archivo comprimido...")
        self._update_default_output()
        btn_browse_out = QPushButton("Guardar Como...")
        btn_browse_out.clicked.connect(self.browse_output)
        out_layout.addWidget(self.txt_output)
        out_layout.addWidget(btn_browse_out)
        layout.addWidget(out_grp)

        # 4. Progreso y panel legible de resultados y métricas
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)

        self.lbl_status = QLabel("Listo para iniciar transcodificación.")
        self.lbl_status.setStyleSheet("color: #fb923c; font-weight: bold; font-size: 12px;")
        layout.addWidget(self.lbl_status)

        results_grp = QGroupBox("Resultados de Compresión y Métricas de Ahorro")
        res_layout = QVBoxLayout(results_grp)
        res_layout.setSpacing(8)

        cards_grid = QGridLayout()
        cards_grid.setSpacing(8)

        card_orig, self.lbl_val_orig = self._create_metric_card("Tamaño Original", "-- MB", "#fde68a")
        card_comp, self.lbl_val_comp = self._create_metric_card("Tamaño Comprimido", "-- MB", "#fb923c")
        card_save, self.lbl_val_save = self._create_metric_card("Espacio Ahorrado (%)", "-- %", "#4ade80")
        card_ratio, self.lbl_val_ratio = self._create_metric_card("Tasa de Compresión (Ratio)", "-- : 1", "#f97316")

        cards_grid.addWidget(card_orig, 0, 0)
        cards_grid.addWidget(card_comp, 0, 1)
        cards_grid.addWidget(card_save, 1, 0)
        cards_grid.addWidget(card_ratio, 1, 1)
        res_layout.addLayout(cards_grid)

        self.lbl_result_detail = QLabel("Inicia una compresión para ver el tiempo de proceso y el archivo generado.")
        self.lbl_result_detail.setWordWrap(True)
        self.lbl_result_detail.setStyleSheet(
            "background-color: #121212; border: 1px solid #7c4a26; border-radius: 4px; "
            "padding: 8px 10px; color: #f5f5f5; font-size: 12px;"
        )
        res_layout.addWidget(self.lbl_result_detail)
        layout.addWidget(results_grp)

        # Botonera inferior
        btn_box = QHBoxLayout()
        self.btn_compress = QPushButton("Iniciar Compresión")
        self.btn_compress.setProperty("class", "green-btn")
        self.btn_compress.setMinimumHeight(34)
        self.btn_compress.clicked.connect(self.start_compression)
        btn_box.addWidget(self.btn_compress)

        self.btn_cancel = QPushButton("Cancelar")
        self.btn_cancel.setMinimumHeight(34)
        self.btn_cancel.setEnabled(False)
        self.btn_cancel.clicked.connect(self.cancel_compression)
        btn_box.addWidget(self.btn_cancel)

        self.btn_text_report = QPushButton("Ver Informe Texto")
        self.btn_text_report.setMinimumHeight(34)
        self.btn_text_report.setEnabled(False)
        self.btn_text_report.setToolTip("Abrir el informe clásico de métricas en formato texto")
        self.btn_text_report.clicked.connect(self.show_text_report_dialog)
        btn_box.addWidget(self.btn_text_report)

        self.btn_play_result = QPushButton("Reproducir Resultado")
        self.btn_play_result.setProperty("class", "accent-btn")
        self.btn_play_result.setMinimumHeight(34)
        self.btn_play_result.setEnabled(False)
        self.btn_play_result.clicked.connect(self.play_result)
        btn_box.addWidget(self.btn_play_result)

        self.btn_open_folder = QPushButton("Abrir Carpeta")
        self.btn_open_folder.setMinimumHeight(34)
        self.btn_open_folder.setEnabled(False)
        self.btn_open_folder.clicked.connect(self.open_output_folder)
        btn_box.addWidget(self.btn_open_folder)

        layout.addLayout(btn_box)

    def on_codec_changed(self):
        choice = self.combo_codec.currentText()
        is_audio = "Extraer Audio" in choice
        self.lbl_res.setEnabled(not is_audio)
        self.combo_res.setEnabled(not is_audio)
        self.lbl_crf_title.setEnabled(not is_audio)
        self.slider_crf.setEnabled(not is_audio)
        self.lbl_preset.setEnabled(not is_audio)
        self.combo_preset.setEnabled(not is_audio)
        self._update_default_output()

    def on_crf_slider_changed(self, val: int):
        desc = "Alta calidad" if val <= 20 else ("Equilibrado" if val <= 26 else "Máx. Ahorro")
        self.lbl_crf_val.setText(f"{val} ({desc})")

    def _expected_extension(self) -> str:
        choice = self.combo_codec.currentText()
        if "MP3" in choice:
            return ".mp3"
        if "AAC" in choice:
            return ".m4a"
        if "WebM" in choice:
            return ".webm"
        return ".mp4"

    def _update_default_output(self):
        in_path = self.txt_input.text().strip()
        if in_path:
            ext = self._expected_extension()
            in_abs = os.path.abspath(in_path)
            in_dir = os.path.dirname(in_abs)
            stem = os.path.splitext(os.path.basename(in_abs))[0]

            # Evitar escribir dentro de _internal o en carpetas sin permisos de escritura
            app_dir = os.path.normcase(os.path.abspath(get_app_base_dir()))
            is_inside_internal = os.path.normcase(in_abs).startswith(app_dir + os.sep) and "_internal" in in_abs
            if is_inside_internal or not os.access(in_dir, os.W_OK):
                target_dir = get_writable_base_dir()
                if not os.access(target_dir, os.W_OK):
                    target_dir = os.path.expanduser("~")
            else:
                target_dir = in_dir

            self.txt_output.setText(os.path.join(target_dir, f"{stem}_comprimido{ext}"))

    def browse_input(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Seleccionar Archivo Multimedia", "",
            "Archivos Multimedia (*.mp4 *.mkv *.avi *.mov *.mp3 *.wav *.aac *.flac *.webm);;Todos los archivos (*.*)"
        )
        if path:
            self.txt_input.setText(path)
            self._update_default_output()

    def browse_output(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Guardar Archivo Comprimido", self.txt_output.text(),
            "Vídeo MP4 (*.mp4);;WebM (*.webm);;Audio MP3 (*.mp3);;Audio AAC (*.m4a);;Todos los archivos (*.*)"
        )
        if path:
            self.txt_output.setText(path)

    def start_compression(self):
        in_path = self.txt_input.text().strip()
        out_path = self.txt_output.text().strip()

        if not os.path.exists(in_path):
            QMessageBox.warning(self, "Archivo no encontrado", "Por favor selecciona un archivo de origen válido.")
            return

        if not out_path:
            QMessageBox.warning(self, "Ruta no válida", "Por favor indica dónde guardar el archivo comprimido.")
            return

        expected_ext = self._expected_extension()
        if not os.path.splitext(out_path)[1]:
            out_path = out_path + expected_ext
            self.txt_output.setText(out_path)

        if os.path.normcase(os.path.abspath(in_path)) == os.path.normcase(os.path.abspath(out_path)):
            QMessageBox.warning(
                self, "Ruta no válida",
                "El archivo de destino no puede ser el mismo que el archivo de origen.\n"
                "Cambia el nombre o la carpeta de salida."
            )
            return

        out_dir = os.path.dirname(os.path.abspath(out_path))
        if out_dir and not os.path.exists(out_dir):
            try:
                os.makedirs(out_dir, exist_ok=True)
            except OSError as e:
                QMessageBox.warning(self, "Carpeta no válida", f"No se pudo crear la carpeta de destino:\n{e}")
                return

        choice = self.combo_codec.currentText()
        is_audio = "Extraer Audio" in choice
        audio_exts = {".mp3", ".wav", ".aac", ".flac", ".ogg", ".m4a", ".wma"}
        if not is_audio and os.path.splitext(in_path)[1].lower() in audio_exts:
            QMessageBox.warning(
                self, "Archivo solo de audio",
                "El archivo seleccionado es solo de audio.\n"
                "Elige 'Extraer Audio MP3' o 'Extraer Audio AAC' en Códec de Salida."
            )
            return
        codec_name = "MP3" if "MP3" in choice else ("AAC" if "AAC" in choice else ("H.265 (HEVC)" if "H.265" in choice else ("VP9 (WebM)" if "VP9" in choice else "H.264 (AVC)")))

        self.btn_compress.setEnabled(False)
        self.btn_cancel.setEnabled(True)
        self.btn_text_report.setEnabled(False)
        self.btn_play_result.setEnabled(False)
        self.btn_open_folder.setEnabled(False)
        self.last_report_text = ""
        self.progress_bar.setValue(0)
        self.lbl_status.setText("Iniciando motor de compresión...")
        self.lbl_val_orig.setText("Calculando...")
        self.lbl_val_comp.setText("Procesando...")
        self.lbl_val_save.setText("-- %")
        self.lbl_val_ratio.setText("-- : 1")
        self.lbl_result_detail.setText("Comprimiendo archivo con FFmpeg en segundo plano...")

        self.worker = TranscodeWorker(
            input_path=in_path,
            output_path=out_path,
            codec=codec_name,
            resolution=self.combo_res.currentText(),
            crf=self.slider_crf.value(),
            video_bitrate="Auto (CRF)",
            audio_bitrate=self.combo_audio_br.currentText(),
            preset=self.combo_preset.currentText(),
            is_audio_only=is_audio
        )
        self.worker.progress_signal.connect(self.on_worker_progress)
        self.worker.finished_signal.connect(self.on_worker_finished)
        self.worker.start()

    def on_worker_progress(self, pct: float, msg: str):
        self.progress_bar.setValue(int(pct))
        self.lbl_status.setText(msg)

    def on_worker_finished(self, success: bool, result_path_or_err: str, metrics: dict):
        self.btn_compress.setEnabled(True)
        self.btn_cancel.setEnabled(False)

        if success:
            self.last_output_path = result_path_or_err
            self.btn_text_report.setEnabled(True)
            self.btn_play_result.setEnabled(True)
            self.btn_open_folder.setEnabled(True)
            self.progress_bar.setValue(100)
            self.lbl_status.setText("¡Compresión completada con éxito!")

            self.lbl_val_orig.setText(f"{metrics['original_size_mb']:.2f} MB")
            self.lbl_val_comp.setText(f"{metrics['compressed_size_mb']:.2f} MB")
            self.lbl_val_save.setText(f"-{metrics['saved_mb']:.2f} MB ({metrics['reduction_pct']:.1f}%)")
            self.lbl_val_ratio.setText(f"{metrics['ratio']:.2f} : 1")
            self.lbl_result_detail.setText(
                f"Tiempo de procesamiento: {metrics['elapsed_sec']:.2f} segundos   |   "
                f"Archivo generado: {os.path.basename(result_path_or_err)}"
            )
            self.last_report_text = (
                f"=== INFORME DE ANÁLISIS DE COMPRESIÓN MULTIMEDIA ===\n"
                f"• Tamaño Original: {metrics['original_size_mb']:.2f} MB\n"
                f"• Tamaño Comprimido: {metrics['compressed_size_mb']:.2f} MB\n"
                f"• Reducción Lograda: -{metrics['saved_mb']:.2f} MB ({metrics['reduction_pct']:.1f}% de espacio ahorrado)\n"
                f"• Tasa de Compresión (Ratio): {metrics['ratio']:.2f} : 1\n"
                f"• Tiempo de procesamiento: {metrics['elapsed_sec']:.2f} segundos\n"
                f"• Archivo generado: {os.path.basename(result_path_or_err)}\n"
                f"• Ruta completa: {result_path_or_err}\n"
            )
        else:
            self.lbl_status.setText("Fallo en la compresión")
            self.lbl_result_detail.setText(f"No se pudo completar: {result_path_or_err}")
            QMessageBox.critical(self, "Error de Compresión", f"Ha ocurrido un error:\n{result_path_or_err}")

    def cancel_compression(self):
        if self.worker:
            self.worker.cancel()
            self.lbl_status.setText("Cancelando...")
            self.btn_cancel.setEnabled(False)

    def play_result(self):
        if self.last_output_path and os.path.exists(self.last_output_path):
            self.play_file_requested.emit(self.last_output_path)
            self.accept()

    def open_output_folder(self):
        if self.last_output_path and os.path.exists(self.last_output_path):
            folder = os.path.dirname(os.path.abspath(self.last_output_path))
            os.system(f'explorer "{folder}"')

    def show_text_report_dialog(self):
        """Abre el informe de métricas clásico en formato texto con opción de abrirlo como .txt."""
        if not self.last_report_text:
            return
        dlg = QDialog(self)
        dlg.setWindowTitle("Informe de Compresión (Texto) - SquirrelMedia")
        dlg.resize(560, 320)
        v = QVBoxLayout(dlg)

        txt = QTextEdit()
        txt.setReadOnly(True)
        txt.setPlainText(self.last_report_text)
        txt.setStyleSheet("font-family: 'Consolas', monospace; font-size: 12px; padding: 8px;")
        v.addWidget(txt)

        row = QHBoxLayout()
        btn_open_txt = QPushButton("Guardar y Abrir en .txt")
        btn_open_txt.setProperty("class", "green-btn")

        def _save_and_open():
            base, _ = os.path.splitext(self.last_output_path)
            report_path = base + "_informe.txt"
            try:
                with open(report_path, "w", encoding="utf-8") as f:
                    f.write(self.last_report_text)
                os.startfile(report_path)
            except Exception as e:
                QMessageBox.warning(dlg, "Error", f"No se pudo abrir el archivo .txt:\n{e}")

        btn_open_txt.clicked.connect(_save_and_open)
        row.addWidget(btn_open_txt)
        row.addStretch()

        btn_close = QPushButton("Cerrar")
        btn_close.setProperty("class", "accent-btn")
        btn_close.clicked.connect(dlg.accept)
        row.addWidget(btn_close)
        v.addLayout(row)
        dlg.exec()
