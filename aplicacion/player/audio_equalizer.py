"""
Motor de Ecualizador Gráfico Real de 10 Bandas en Tiempo Real para SquirrelMedia.
Aplica un banco de 10 filtros Biquad Peaking (32Hz a 16kHz, -12 dB a +12 dB) con SciPy/NumPy
y reproduce el audio ecualizado sincronizado con QMediaPlayer mediante PyQt6 QAudioSink.
"""
import math
import os
import subprocess
from typing import List, Optional
import numpy as np
from scipy.signal import sosfilt, sosfilt_zi
from PyQt6.QtCore import QObject, QThread, QTimer, pyqtSignal
from PyQt6.QtMultimedia import QAudioFormat, QAudioSink, QMediaDevices

BAND_CENTER_FREQS = [32.0, 64.0, 125.0, 250.0, 500.0, 1000.0, 2000.0, 4000.0, 8000.0, 16000.0]


def design_10band_eq_sos(gains_db: List[float], fs: float = 44100.0, q: float = 1.414) -> Optional[np.ndarray]:
    """Calcula la matriz SOS (Second-Order Sections) para las bandas activas del ecualizador."""
    sections = []
    for freq, gain_db in zip(BAND_CENTER_FREQS, gains_db):
        if abs(gain_db) < 0.05 or freq >= fs * 0.48:
            continue
        A = 10.0 ** (gain_db / 40.0)
        w0 = 2.0 * math.pi * freq / fs
        cos_w0 = math.cos(w0)
        sin_w0 = math.sin(w0)
        alpha = sin_w0 / (2.0 * q)

        b0 = 1.0 + alpha * A
        b1 = -2.0 * cos_w0
        b2 = 1.0 - alpha * A
        a0 = 1.0 + alpha / A
        a1 = -2.0 * cos_w0
        a2 = 1.0 - alpha / A

        sections.append([b0 / a0, b1 / a0, b2 / a0, 1.0, a1 / a0, a2 / a0])

    if not sections:
        return None
    return np.asarray(sections, dtype=np.float64)


class StereoPCMExtractor(QThread):
    """Decodifica en segundo plano el audio estéreo (44.1 kHz, int16) para el ecualizador en tiempo real."""
    loaded_signal = pyqtSignal(str, object, int)
    error_signal = pyqtSignal(str)

    def __init__(self, media_path: str, sample_rate: int = 44100, max_seconds: int = 1800):
        super().__init__()
        self.media_path = media_path
        self.sample_rate = sample_rate
        self.max_seconds = max_seconds

    def run(self):
        if not self.media_path or not os.path.exists(self.media_path):
            self.error_signal.emit("Sin archivo local para ecualizar.")
            return
        try:
            import imageio_ffmpeg
            ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
            cmd = [
                ffmpeg_exe, "-v", "error",
                "-i", self.media_path,
                "-t", str(self.max_seconds),
                "-vn", "-ac", "2", "-ar", str(self.sample_rate),
                "-f", "s16le", "-"
            ]
            proc = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            )
            if proc.returncode != 0 or not proc.stdout:
                self.error_signal.emit("No se detectó pista de audio para ecualizar.")
                return
            raw = np.frombuffer(proc.stdout, dtype=np.int16)
            n_frames = raw.size // 2
            if n_frames == 0:
                self.error_signal.emit("Pista de audio vacía.")
                return
            stereo = raw[:n_frames * 2].reshape((n_frames, 2))
            self.loaded_signal.emit(self.media_path, stereo, self.sample_rate)
        except Exception as e:
            self.error_signal.emit(f"Error preparando ecualizador: {e}")


class RealtimeEqualizerEngine(QObject):
    """Motor de reproducción de audio ecualizado mediante QAudioSink (modo push, baja latencia)."""
    ready_changed = pyqtSignal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.sample_rate: int = 44100
        self.samples: Optional[np.ndarray] = None  # int16 shape (N, 2)
        self.current_media_path: str = ""
        self.bands: List[float] = [0.0] * 10
        self.sos: Optional[np.ndarray] = None
        self.zi: Optional[np.ndarray] = None

        self.volume: float = 0.8
        self.is_muted: bool = False
        self.is_playing: bool = False
        self.playback_rate: float = 1.0
        self.sample_cursor: float = 0.0

        self._extractor: Optional[StereoPCMExtractor] = None
        self._audio_sink: Optional[QAudioSink] = None
        self._io_device = None

        self._pump_timer = QTimer(self)
        self._pump_timer.setInterval(20)  # 50 Hz alimentación de buffer
        self._pump_timer.timeout.connect(self._pump_audio)

    def load_media(self, media_path: str):
        """Carga en segundo plano el PCM estéreo del medio actual."""
        if not media_path or not os.path.exists(media_path):
            self.stop_output()
            self.samples = None
            self.current_media_path = ""
            self.ready_changed.emit(False)
            return

        if media_path == self.current_media_path and self.samples is not None:
            return

        self.stop_output()
        self.current_media_path = media_path
        self.samples = None
        self.sample_cursor = 0.0
        self.ready_changed.emit(False)

        self._extractor = StereoPCMExtractor(media_path, sample_rate=self.sample_rate)
        self._extractor.loaded_signal.connect(self._on_pcm_loaded)
        self._extractor.error_signal.connect(self._on_pcm_error)
        self._extractor.start()

    def _on_pcm_loaded(self, media_path: str, samples: object, sample_rate: int):
        if media_path != self.current_media_path:
            return
        self.samples = samples
        self.sample_rate = sample_rate
        self.ready_changed.emit(True)

    def _on_pcm_error(self, msg: str):
        self.samples = None
        self.ready_changed.emit(False)

    def is_eq_enabled(self) -> bool:
        return any(abs(b) >= 0.05 for b in self.bands)

    def is_ready(self) -> bool:
        return self.samples is not None and self.samples.shape[0] > 0

    def is_active_output(self) -> bool:
        return self.is_eq_enabled() and self.is_ready()

    def set_bands(self, bands: List[int]):
        self.bands = [float(b) for b in bands[:10]]
        if len(self.bands) < 10:
            self.bands.extend([0.0] * (10 - len(self.bands)))

        new_sos = design_10band_eq_sos(self.bands, fs=float(self.sample_rate))
        self.sos = new_sos
        if new_sos is not None:
            # Inicializar estado del filtro para 2 canales (estéreo)
            zi_base = sosfilt_zi(new_sos)  # shape (n_sections, 2)
            self.zi = np.zeros((zi_base.shape[0], 2, 2), dtype=np.float64)
        else:
            self.zi = None

    def set_volume(self, vol_0_to_1: float):
        self.volume = max(0.0, min(1.0, float(vol_0_to_1)))
        if self._audio_sink is not None:
            self._audio_sink.setVolume(0.0 if self.is_muted else self.volume)

    def set_muted(self, muted: bool):
        self.is_muted = bool(muted)
        if self._audio_sink is not None:
            self._audio_sink.setVolume(0.0 if self.is_muted else self.volume)

    def set_playback_rate(self, rate: float):
        self.playback_rate = max(0.25, min(4.0, float(rate)))

    def sync_position(self, pos_ms: int, force: bool = False):
        if not self.is_ready():
            return
        target = (pos_ms / 1000.0) * self.sample_rate
        # Si hay un salto manual o desfase > 180 ms, resincronizar inmediatamente
        if force or abs(self.sample_cursor - target) > (0.18 * self.sample_rate):
            self.sample_cursor = max(0.0, min(float(self.samples.shape[0] - 1), target))
            if self.sos is not None:
                self.zi = np.zeros((self.sos.shape[0], 2, 2), dtype=np.float64)

    def start_output(self, pos_ms: int):
        if not self.is_active_output():
            self.stop_output()
            return

        self.is_playing = True
        self.sync_position(pos_ms, force=True)

        if self._audio_sink is None:
            fmt = QAudioFormat()
            fmt.setSampleRate(self.sample_rate)
            fmt.setChannelCount(2)
            fmt.setSampleFormat(QAudioFormat.SampleFormat.Int16)

            device = QMediaDevices.defaultAudioOutput()
            self._audio_sink = QAudioSink(device, fmt, self)
            self._audio_sink.setBufferSize(self.sample_rate * 4 // 8)  # ~125 ms de buffer fluido
            self._audio_sink.setVolume(0.0 if self.is_muted else self.volume)
            self._io_device = self._audio_sink.start()
        else:
            self._audio_sink.setVolume(0.0 if self.is_muted else self.volume)
            if self._io_device is None:
                self._io_device = self._audio_sink.start()

        if not self._pump_timer.isActive():
            self._pump_timer.start()
        self._pump_audio()

    def stop_output(self):
        self.is_playing = False
        if self._pump_timer.isActive():
            self._pump_timer.stop()
        if self._audio_sink is not None:
            try:
                self._audio_sink.stop()
            except Exception:
                pass
            self._audio_sink.deleteLater()
            self._audio_sink = None
            self._io_device = None

    def _pump_audio(self):
        if not self.is_playing or not self.is_active_output() or self._audio_sink is None or self._io_device is None:
            return

        avail_bytes = self._audio_sink.bytesFree()
        if avail_bytes < 1024:
            return

        # Máximo ~50 ms por pulso (4 bytes por frame estéreo int16)
        max_out_frames = min(avail_bytes // 4, int(self.sample_rate * 0.05))
        if max_out_frames <= 0:
            return

        total_frames = self.samples.shape[0]
        start_f = int(self.sample_cursor)
        if start_f >= total_frames:
            return

        if abs(self.playback_rate - 1.0) < 0.01:
            end_f = min(total_frames, start_f + max_out_frames)
            chunk = self.samples[start_f:end_f].astype(np.float64) / 32768.0
            self.sample_cursor = float(end_f)
        else:
            src_span = max_out_frames * self.playback_rate
            end_f = min(float(total_frames - 1), self.sample_cursor + src_span)
            out_len = max(1, int((end_f - self.sample_cursor) / self.playback_rate))
            positions = np.linspace(self.sample_cursor, end_f, out_len, endpoint=False)
            idx_lo = np.floor(positions).astype(np.int64)
            idx_hi = np.minimum(total_frames - 1, idx_lo + 1)
            frac = (positions - idx_lo)[:, None]
            chunk = (
                self.samples[idx_lo].astype(np.float64) * (1.0 - frac)
                + self.samples[idx_hi].astype(np.float64) * frac
            ) / 32768.0
            self.sample_cursor = end_f

        if chunk.shape[0] == 0:
            return

        # Aplicar banco de filtros Biquad de 10 bandas en tiempo real manteniendo estado continuo (sin clics)
        if self.sos is not None:
            if self.zi is None or self.zi.shape[0] != self.sos.shape[0]:
                self.zi = np.zeros((self.sos.shape[0], 2, 2), dtype=np.float64)
            filtered, self.zi = sosfilt(self.sos, chunk, axis=0, zi=self.zi)
        else:
            filtered = chunk

        # Limitador suave para evitar distorsión áspera cuando se suben varias bandas a +12 dB
        filtered = np.tanh(filtered * 0.95) / 0.95
        pcm_out = np.clip(filtered * 32767.0, -32768, 32767).astype(np.int16)
        self._io_device.write(pcm_out.tobytes())
