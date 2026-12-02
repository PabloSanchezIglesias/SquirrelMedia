"""
Analizador de Espectro de Audio en Tiempo Real mediante FFT (Transformada Rápida de Fourier).
Decodifica la pista de audio con FFmpeg en segundo plano y calcula las bandas de frecuencia
sincronizadas con la posición actual de reproducción en SquirrelMedia.
"""
import math
import os
import subprocess
from typing import Optional
import numpy as np
from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer, QRectF
from PyQt6.QtGui import QPainter, QColor, QLinearGradient, QPen, QFont


class AudioPCMExtractor(QThread):
    """Extrae muestras PCM mono (22050 Hz) en segundo plano para el análisis FFT."""
    loaded_signal = pyqtSignal(str, object, int)
    error_signal = pyqtSignal(str)

    def __init__(self, media_path: str, sample_rate: int = 22050, max_seconds: int = 900):
        super().__init__()
        self.media_path = media_path
        self.sample_rate = sample_rate
        self.max_seconds = max_seconds

    def run(self):
        if not self.media_path or not os.path.exists(self.media_path):
            self.error_signal.emit("Sin archivo local para analizar.")
            return

        try:
            import imageio_ffmpeg
            ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
            cmd = [
                ffmpeg_exe, "-v", "error",
                "-i", self.media_path,
                "-t", str(self.max_seconds),
                "-vn", "-ac", "1", "-ar", str(self.sample_rate),
                "-f", "s16le", "-"
            ]
            proc = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            )
            if proc.returncode != 0 or not proc.stdout:
                self.error_signal.emit("No se detectó pista de audio analizable.")
                return

            raw = np.frombuffer(proc.stdout, dtype=np.int16)
            if raw.size == 0:
                self.error_signal.emit("Audio vacío.")
                return

            samples = raw.astype(np.float32) / 32768.0
            self.loaded_signal.emit(self.media_path, samples, self.sample_rate)
        except Exception as e:
            self.error_signal.emit(f"Error FFT: {e}")


class SpectrumAnalyzerWidget(QWidget):
    """Widget gráfico de 32 barras de espectro FFT en paleta Ardilla (naranja, marrón y verde)."""

    def __init__(self, num_bars: int = 32, parent=None):
        super().__init__(parent)
        self.num_bars = num_bars
        self.fft_size = 2048
        self.sample_rate = 22050
        self.samples: Optional[np.ndarray] = None
        self.current_media_path: str = ""
        self.status_text: str = "Reproduce un vídeo o audio para ver el espectro FFT"

        self.levels = np.zeros(self.num_bars, dtype=np.float32)
        self.peaks = np.zeros(self.num_bars, dtype=np.float32)
        self.eq_bands_db = np.zeros(10, dtype=np.float32)
        self._eq_center_freqs = np.array([32, 64, 125, 250, 500, 1000, 2000, 4000, 8000, 16000], dtype=np.float32)
        self._window = np.hanning(self.fft_size).astype(np.float32)
        self._extractor: Optional[AudioPCMExtractor] = None
        self._is_playing = False
        self._last_pos_ms = 0

        self.setMinimumHeight(210)

        # Temporizador de refresco suave (~30 fps) para caída natural de barras y picos
        self._decay_timer = QTimer(self)
        self._decay_timer.setInterval(33)
        self._decay_timer.timeout.connect(self._on_tick)
        self._decay_timer.start()

    def load_media(self, media_path: str):
        """Inicia la extracción asíncrona de audio para un nuevo archivo multimedia."""
        if not media_path or media_path == self.current_media_path:
            return
        self.current_media_path = media_path
        self.samples = None
        self.levels.fill(0.0)
        self.peaks.fill(0.0)
        self.status_text = f"Analizando audio de {os.path.basename(media_path)}..."
        self.update()

        self._extractor = AudioPCMExtractor(media_path, sample_rate=self.sample_rate)
        self._extractor.loaded_signal.connect(self._on_pcm_loaded)
        self._extractor.error_signal.connect(self._on_pcm_error)
        self._extractor.start()

    def _on_pcm_loaded(self, media_path: str, samples: object, sample_rate: int):
        if media_path != self.current_media_path:
            return
        self.samples = samples
        self.sample_rate = sample_rate
        self.status_text = f"FFT activo · {os.path.basename(media_path)} ({sample_rate} Hz)"
        self.update()

    def _on_pcm_error(self, msg: str):
        self.samples = None
        self.status_text = msg
        self.update()

    def update_position(self, pos_ms: int, is_playing: bool):
        """Actualiza la ventana temporal del análisis FFT sincronizada con el reproductor."""
        self._last_pos_ms = pos_ms
        self._is_playing = is_playing
        if is_playing and self.samples is not None:
            self._compute_fft_at(pos_ms)

    def set_eq_bands(self, bands: list):
        """Aplica la curva del ecualizador de 10 bandas también a la visualización FFT."""
        arr = np.zeros(10, dtype=np.float32)
        for i in range(min(10, len(bands))):
            arr[i] = float(bands[i])
        self.eq_bands_db = arr

    def _compute_fft_at(self, pos_ms: int):
        if self.samples is None or self.samples.size < self.fft_size:
            return

        center_idx = int((pos_ms / 1000.0) * self.sample_rate)
        start_idx = max(0, min(self.samples.size - self.fft_size, center_idx))
        chunk = self.samples[start_idx:start_idx + self.fft_size]
        if chunk.size < self.fft_size:
            return

        spectrum = np.abs(np.fft.rfft(chunk * self._window))
        freqs = np.fft.rfftfreq(self.fft_size, d=1.0 / self.sample_rate)

        # Bandas logarítmicas de 40 Hz a 10 kHz
        edges = np.geomspace(40.0, min(10500.0, self.sample_rate / 2.0 - 1.0), self.num_bars + 1)
        new_levels = np.zeros(self.num_bars, dtype=np.float32)

        log_eq_freqs = np.log10(self._eq_center_freqs)
        for i in range(self.num_bars):
            mask = (freqs >= edges[i]) & (freqs < edges[i + 1])
            if np.any(mask):
                mag = float(np.mean(spectrum[mask]))
            else:
                bin_idx = min(spectrum.size - 1, int(np.searchsorted(freqs, edges[i])))
                mag = float(spectrum[bin_idx])
            # Escala logarítmica en dB + ganancia del ecualizador interpolada en la banda
            band_center = math.sqrt(edges[i] * edges[i + 1])
            eq_db = float(np.interp(math.log10(band_center), log_eq_freqs, self.eq_bands_db))
            db = 20.0 * np.log10(mag + 1e-6) + eq_db
            norm = (db + 45.0) / 70.0
            new_levels[i] = max(0.0, min(1.0, norm))

        # Suavizado rápido en subida y suave en bajada
        self.levels = np.maximum(new_levels, self.levels * 0.72)
        self.peaks = np.maximum(self.peaks, self.levels)
        self.update()

    def _on_tick(self):
        if not self._is_playing:
            if np.any(self.levels > 0.005) or np.any(self.peaks > 0.005):
                self.levels *= 0.82
                self.peaks *= 0.88
                self.update()
        else:
            self.peaks = np.maximum(self.levels, self.peaks - 0.025)
            self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()
        margin_left = 14
        margin_right = 14
        margin_top = 28
        margin_bottom = 26

        # Fondo negro profundo con borde marrón/naranja
        painter.fillRect(self.rect(), QColor("#080808"))
        painter.setPen(QPen(QColor("#7c4a26"), 1))
        painter.drawRoundedRect(1, 1, w - 2, h - 2, 4, 4)

        # Cabecera de estado
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))
        painter.setPen(QColor("#4ade80"))
        painter.drawText(margin_left, 18, self.status_text)

        plot_w = max(10, w - margin_left - margin_right)
        plot_h = max(10, h - margin_top - margin_bottom)

        # Rejilla horizontal sutil en marrón
        painter.setPen(QPen(QColor("#3a2414"), 1, Qt.PenStyle.DashLine))
        for step in [0.25, 0.5, 0.75, 1.0]:
            y = margin_top + plot_h * (1.0 - step)
            painter.drawLine(margin_left, int(y), margin_left + plot_w, int(y))

        # Dibujo de barras FFT en verde vivo con base/picos naranja
        gap = 3.0
        bar_w = max(3.0, (plot_w - gap * (self.num_bars - 1)) / self.num_bars)

        grad = QLinearGradient(0, margin_top + plot_h, 0, margin_top)
        grad.setColorAt(0.0, QColor("#15803d"))
        grad.setColorAt(0.55, QColor("#22c55e"))
        grad.setColorAt(0.88, QColor("#4ade80"))
        grad.setColorAt(1.0, QColor("#fb923c"))

        painter.setPen(Qt.PenStyle.NoPen)
        for i in range(self.num_bars):
            x = margin_left + i * (bar_w + gap)
            val = float(self.levels[i])
            bar_h = max(2.0, val * plot_h)
            y = margin_top + plot_h - bar_h

            painter.setBrush(grad)
            painter.drawRoundedRect(QRectF(x, y, bar_w, bar_h), 2, 2)

            # Tope indicador de pico en naranja vivo
            peak_val = float(self.peaks[i])
            if peak_val > 0.02:
                peak_y = margin_top + plot_h - peak_val * plot_h
                painter.setBrush(QColor("#f97316"))
                painter.drawRoundedRect(QRectF(x, peak_y - 2.5, bar_w, 2.5), 1, 1)

        # Etiquetas del eje de frecuencias
        painter.setFont(QFont("Consolas", 8))
        painter.setPen(QColor("#d6b89c"))
        freq_marks = [(0.0, "40Hz"), (0.25, "200Hz"), (0.5, "1kHz"), (0.75, "4kHz"), (0.94, "10kHz")]
        for ratio, label in freq_marks:
            fx = margin_left + int(ratio * plot_w)
            painter.drawText(fx, h - 8, label)

        painter.end()
