"""
Analizador de Espectro de Audio en Tiempo Real mediante FFT (Transformada Rápida de Fourier).
Interpolación temporal de alta precisión a 60 FPS con suavizado de ataque/caída,
escala en decibelios (dB), etiquetas de frecuencias y regiones Graves / Medios / Agudos.
"""
import math
import os
import subprocess
import time
from typing import Optional
import numpy as np
from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer, QRectF
from PyQt6.QtGui import QPainter, QColor, QLinearGradient, QPen, QFont


class AudioPCMExtractor(QThread):
    """Extrae muestras PCM mono (22050 Hz) en segundo plano para el análisis FFT."""
    loaded_signal = pyqtSignal(str, object, int)
    error_signal = pyqtSignal(str)

    def __init__(self, media_path: str, sample_rate: int = 22050, max_seconds: int = 1800):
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
    """Widget gráfico fluido (60 FPS) de 32 barras FFT con escala dB y regiones de frecuencia."""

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
        self.peak_vel = np.zeros(self.num_bars, dtype=np.float32)
        self.eq_bands_db = np.zeros(10, dtype=np.float32)
        self._eq_center_freqs = np.array([32, 64, 125, 250, 500, 1000, 2000, 4000, 8000, 16000], dtype=np.float32)
        self._window = np.hanning(self.fft_size).astype(np.float32)
        self._window_norm = float(np.sum(self._window)) * 0.5
        self._extractor: Optional[AudioPCMExtractor] = None

        # Reloj interpolado para renderizado real a 60 FPS aunque QMediaPlayer emita cada ~100-200 ms
        self._is_playing = False
        self._anchor_pos_ms = 0.0
        self._anchor_perf = time.perf_counter()
        self._playback_rate = 1.0

        self._band_bins = []
        self._band_eq_log_freqs = np.zeros(self.num_bars, dtype=np.float32)
        self._precompute_band_mapping()

        self.setMinimumHeight(270)

        # Temporizador de refresco continuo a ~60 FPS (16 ms)
        self._refresh_timer = QTimer(self)
        self._refresh_timer.setInterval(16)
        self._refresh_timer.timeout.connect(self._on_tick)
        self._refresh_timer.start()

    def _precompute_band_mapping(self):
        """Precalcula los rangos de bins FFT para cada barra logarítmica (<0.3 ms por frame)."""
        freqs = np.fft.rfftfreq(self.fft_size, d=1.0 / self.sample_rate)
        max_freq = min(10500.0, self.sample_rate / 2.0 - 1.0)
        edges = np.geomspace(40.0, max_freq, self.num_bars + 1)

        self._band_bins = []
        log_centers = []
        for i in range(self.num_bars):
            lo_idx = int(np.searchsorted(freqs, edges[i]))
            hi_idx = int(np.searchsorted(freqs, edges[i + 1]))
            if hi_idx <= lo_idx:
                hi_idx = min(freqs.size, lo_idx + 1)
            lo_idx = min(lo_idx, freqs.size - 1)
            hi_idx = max(lo_idx + 1, min(hi_idx, freqs.size))
            self._band_bins.append((lo_idx, hi_idx))
            log_centers.append(math.log10(math.sqrt(edges[i] * edges[i + 1])))
        self._band_eq_log_freqs = np.asarray(log_centers, dtype=np.float32)

    def load_media(self, media_path: str):
        """Inicia la extracción asíncrona de audio para un nuevo archivo multimedia."""
        if not media_path or media_path == self.current_media_path:
            return
        self.current_media_path = media_path
        self.samples = None
        self.levels.fill(0.0)
        self.peaks.fill(0.0)
        self.peak_vel.fill(0.0)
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
        if sample_rate != self.sample_rate:
            self.sample_rate = sample_rate
            self._precompute_band_mapping()
        self.status_text = f"FFT 60 FPS · {os.path.basename(media_path)} ({sample_rate} Hz)"
        self.update()

    def _on_pcm_error(self, msg: str):
        self.samples = None
        self.status_text = msg
        self.update()

    def update_position(self, pos_ms: int, is_playing: bool, playback_rate: float = 1.0):
        """Sincroniza el reloj interno de 60 FPS con la posición exacta de QMediaPlayer."""
        self._anchor_pos_ms = float(pos_ms)
        self._anchor_perf = time.perf_counter()
        self._is_playing = bool(is_playing)
        self._playback_rate = max(0.25, min(4.0, float(playback_rate)))

    def set_eq_bands(self, bands: list):
        """Aplica la curva del ecualizador de 10 bandas también a la visualización FFT."""
        arr = np.zeros(10, dtype=np.float32)
        for i in range(min(10, len(bands))):
            arr[i] = float(bands[i])
        self.eq_bands_db = arr

    def _compute_fft_at(self, pos_ms: float):
        if self.samples is None or self.samples.size < self.fft_size:
            return

        center_idx = int((pos_ms / 1000.0) * self.sample_rate)
        start_idx = max(0, min(self.samples.size - self.fft_size, center_idx))
        chunk = self.samples[start_idx:start_idx + self.fft_size]
        if chunk.size < self.fft_size:
            return

        spectrum = np.abs(np.fft.rfft(chunk * self._window)) / max(1.0, self._window_norm)
        log_eq_freqs = np.log10(self._eq_center_freqs)
        eq_offsets = np.interp(self._band_eq_log_freqs, log_eq_freqs, self.eq_bands_db)

        new_levels = np.zeros(self.num_bars, dtype=np.float32)
        for i, (lo_idx, hi_idx) in enumerate(self._band_bins):
            band_slice = spectrum[lo_idx:hi_idx]
            # RMS de la banda para una lectura más estable y legible
            mag = float(np.sqrt(np.mean(band_slice * band_slice))) if band_slice.size > 0 else 0.0
            db = 20.0 * math.log10(mag + 1e-6) + float(eq_offsets[i])
            # Rango visual optimizado para voz y música (-68 dB a -12 dB -> 0% a 100%)
            norm = (db + 68.0) / 56.0
            new_levels[i] = max(0.0, min(1.0, norm))

        # Suavizado natural a 60 FPS: subida ágil y caída suave sin saltos bruscos
        rising = new_levels > self.levels
        self.levels = np.where(
            rising,
            self.levels * 0.42 + new_levels * 0.58,
            self.levels * 0.84 + new_levels * 0.16,
        )

        # Topes de pico con caída suave tipo gravedad
        hit_peak = self.levels >= self.peaks
        self.peaks = np.where(hit_peak, self.levels, self.peaks)
        self.peak_vel = np.where(hit_peak, 0.0, self.peak_vel + 0.0012)
        self.peaks = np.maximum(self.levels, self.peaks - self.peak_vel)

    def _on_tick(self):
        if not self.isVisible():
            return

        if self._is_playing and self.samples is not None:
            elapsed_ms = (time.perf_counter() - self._anchor_perf) * 1000.0 * self._playback_rate
            interp_ms = self._anchor_pos_ms + elapsed_ms
            self._compute_fft_at(interp_ms)
            self.update()
        else:
            if np.any(self.levels > 0.004) or np.any(self.peaks > 0.004):
                self.levels *= 0.86
                self.peaks *= 0.90
                self.peak_vel.fill(0.0)
                self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()
        margin_left = 44
        margin_right = 16
        margin_top = 34
        margin_bottom = 42

        # Fondo negro profundo con borde marrón/naranja
        painter.fillRect(self.rect(), QColor("#080808"))
        painter.setPen(QPen(QColor("#7c4a26"), 1))
        painter.drawRoundedRect(1, 1, w - 2, h - 2, 4, 4)

        # Cabecera de estado + leyenda de regiones
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))
        painter.setPen(QColor("#4ade80"))
        painter.drawText(14, 21, self.status_text)

        plot_w = max(20, w - margin_left - margin_right)
        plot_h = max(20, h - margin_top - margin_bottom)

        # Etiquetas y rejilla horizontal en decibelios (0 dB a -60 dB)
        painter.setFont(QFont("Consolas", 8))
        for frac, db_lbl in [(1.0, "  0dB"), (0.67, "-20dB"), (0.33, "-40dB"), (0.0, "-60dB")]:
            y = margin_top + plot_h * (1.0 - frac)
            painter.setPen(QPen(QColor("#2c1c10"), 1, Qt.PenStyle.DashLine))
            painter.drawLine(margin_left, int(y), margin_left + plot_w, int(y))
            painter.setPen(QColor("#a68a6d"))
            painter.drawText(6, int(y) + 4, db_lbl)

        # Separadores verticales suaves de zonas (Graves | Medios | Agudos)
        painter.setPen(QPen(QColor("#3a2414"), 1, Qt.PenStyle.DotLine))
        for zone_ratio in (0.33, 0.68):
            zx = margin_left + int(zone_ratio * plot_w)
            painter.drawLine(zx, margin_top, zx, margin_top + plot_h)

        # Barras FFT con carriles oscuros de referencia + degradado verde -> naranja
        gap = 3.0
        bar_w = max(3.5, (plot_w - gap * (self.num_bars - 1)) / self.num_bars)

        grad = QLinearGradient(0, margin_top + plot_h, 0, margin_top)
        grad.setColorAt(0.0, QColor("#15803d"))
        grad.setColorAt(0.55, QColor("#22c55e"))
        grad.setColorAt(0.84, QColor("#4ade80"))
        grad.setColorAt(1.0, QColor("#f97316"))

        painter.setPen(Qt.PenStyle.NoPen)
        slot_color = QColor("#141414")
        for i in range(self.num_bars):
            x = margin_left + i * (bar_w + gap)

            # Carril de fondo para mejorar la legibilidad de cada banda
            painter.setBrush(slot_color)
            painter.drawRoundedRect(QRectF(x, margin_top, bar_w, plot_h), 2, 2)

            val = float(self.levels[i])
            bar_h = max(2.0, val * plot_h)
            y = margin_top + plot_h - bar_h

            painter.setBrush(grad)
            painter.drawRoundedRect(QRectF(x, y, bar_w, bar_h), 2, 2)

            # Tope indicador de pico en naranja vivo
            peak_val = float(self.peaks[i])
            if peak_val > 0.02:
                peak_y = margin_top + plot_h - peak_val * plot_h
                painter.setBrush(QColor("#fb923c"))
                painter.drawRoundedRect(QRectF(x, peak_y - 3.0, bar_w, 3.0), 1, 1)

        # Etiquetas claras del eje de frecuencias
        painter.setFont(QFont("Consolas", 8))
        painter.setPen(QColor("#e5d0bc"))
        freq_marks = [
            (0.00, "40Hz"), (0.16, "100Hz"), (0.33, "250Hz"),
            (0.49, "500Hz"), (0.64, "1kHz"), (0.79, "3kHz"), (0.93, "10kHz")
        ]
        for ratio, label in freq_marks:
            fx = margin_left + int(ratio * (plot_w - 28))
            painter.drawText(fx, margin_top + plot_h + 14, label)

        # Leyenda de zonas Graves / Medios / Agudos
        painter.setFont(QFont("Segoe UI", 8, QFont.Weight.DemiBold))
        painter.setPen(QColor("#fb923c"))
        painter.drawText(QRectF(margin_left, h - 18, plot_w * 0.33, 16), Qt.AlignmentFlag.AlignCenter, "GRAVES")
        painter.setPen(QColor("#4ade80"))
        painter.drawText(QRectF(margin_left + plot_w * 0.33, h - 18, plot_w * 0.35, 16), Qt.AlignmentFlag.AlignCenter, "MEDIOS (VOZ)")
        painter.setPen(QColor("#fb923c"))
        painter.drawText(QRectF(margin_left + plot_w * 0.68, h - 18, plot_w * 0.32, 16), Qt.AlignmentFlag.AlignCenter, "AGUDOS")

        painter.end()
