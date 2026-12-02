"""
Gestor y analizador de subtítulos (.srt, .vtt) con soporte de sincronización, estilizado
y generación automática de subtítulos mediante transcripción local (faster-whisper + FFmpeg).
"""
import os
import re
import subprocess
import tempfile
import wave
from typing import List, Optional, Tuple
import numpy as np
from PyQt6.QtCore import QThread, pyqtSignal

class SubtitleItem:
    def __init__(self, index: int, start_ms: int, end_ms: int, text: str):
        self.index = index
        self.start_ms = start_ms
        self.end_ms = end_ms
        self.text = text

    def is_active(self, current_ms: int, offset_ms: int = 0) -> bool:
        adjusted_time = current_ms - offset_ms
        return self.start_ms <= adjusted_time <= self.end_ms


class SubtitleManager:
    def __init__(self):
        self.items: List[SubtitleItem] = []
        self.offset_ms: int = 0
        self.font_size: int = 24
        self.color: str = "#FFFFFF"
        self.is_enabled: bool = True
        self.current_file: Optional[str] = None

    def load_file(self, file_path: str) -> bool:
        """Carga y parsea un archivo de subtítulos .srt o .vtt."""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()

            self.items = self._parse_content(content)
            self.current_file = file_path
            self.offset_ms = 0
            return len(self.items) > 0
        except Exception as e:
            print(f"Error cargando subtítulos de {file_path}: {e}")
            return False

    def clear(self):
        self.items.clear()
        self.current_file = None
        self.offset_ms = 0

    def adjust_sync(self, delta_ms: int):
        """Ajusta el desfase de sincronización (adelanto o retraso)."""
        self.offset_ms += delta_ms

    def set_font_size(self, size: int):
        self.font_size = max(12, min(56, size))

    def set_enabled(self, enabled: bool):
        self.is_enabled = enabled

    def get_text_at(self, current_ms: int) -> str:
        """Retorna el texto del subtítulo correspondiente al instante actual en ms."""
        if not self.is_enabled or not self.items:
            return ""

        adjusted = current_ms - self.offset_ms

        # Búsqueda rápida
        for item in self.items:
            if item.start_ms <= adjusted <= item.end_ms:
                return item.text
            if item.start_ms > adjusted:
                # Al estar ordenados cronológicamente, si ya superó el inicio no hay necesidad de seguir buscando
                break
        return ""

    def _parse_content(self, content: str) -> List[SubtitleItem]:
        # Normalizar saltos de línea
        content = content.replace('\r\n', '\n').replace('\r', '\n')
        # Limpiar cabecera WEBVTT si existe
        if content.startswith("WEBVTT"):
            content = re.sub(r'^WEBVTT[^\n]*\n', '', content)

        blocks = re.split(r'\n\s*\n', content.strip())
        items = []

        time_pattern = re.compile(
            r'(?:(\d+)\s*\n)?'                          # número opcional
            r'(\d{2}):(\d{2}):(\d{2})[,\.](\d{3})\s*-->\s*' # tiempo inicio
            r'(\d{2}):(\d{2}):(\d{2})[,\.](\d{3})'           # tiempo fin
            r'(?:[^\n]*)\n'                             # directivas de estilo opcionales
            r'([\s\S]+)'                                # cuerpo del texto
        )

        idx = 1
        for b in blocks:
            b = b.strip()
            if not b:
                continue

            match = time_pattern.search(b)
            if match:
                seq, h1, m1, s1, ms1, h2, m2, s2, ms2, text = match.groups()
                start_ms = (int(h1) * 3600 + int(m1) * 60 + int(s1)) * 1000 + int(ms1)
                end_ms = (int(h2) * 3600 + int(m2) * 60 + int(s2)) * 1000 + int(ms2)

                # Limpieza de etiquetas HTML sencillas (<b>, <i>, <font>, etc.)
                clean_text = re.sub(r'<[^>]+>', '', text).strip()
                item_idx = int(seq) if seq else idx
                items.append(SubtitleItem(item_idx, start_ms, end_ms, clean_text))
                idx += 1

        items.sort(key=lambda x: x.start_ms)
        return items


def _format_srt_timestamp(seconds: float) -> str:
    """Convierte segundos decimales al formato estándar SubRip HH:MM:SS,mmm."""
    total_ms = max(0, int(round(seconds * 1000)))
    h = total_ms // 3600000
    total_ms %= 3600000
    m = total_ms // 60000
    total_ms %= 60000
    s = total_ms // 1000
    ms = total_ms % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _split_audio_chunks(audio_np: np.ndarray, sample_rate: int = 16000, target_chunk_sec: float = 45.0):
    """Divide el audio en bloques de ~45 s buscando pausas naturales para no cortar palabras
    y poder mostrar progreso fluido y cancelación rápida en vídeos largos."""
    total_samples = audio_np.size
    chunk_samples = int(target_chunk_sec * sample_rate)
    if total_samples <= int(target_chunk_sec * 1.25 * sample_rate):
        return [(0.0, audio_np)]

    chunks = []
    pos = 0
    win = int(0.25 * sample_rate)  # ventana de 250 ms para buscar silencio
    search_radius = int(5.0 * sample_rate)

    while pos < total_samples:
        end_target = pos + chunk_samples
        if end_target >= total_samples - int(10.0 * sample_rate):
            chunks.append((pos / sample_rate, audio_np[pos:]))
            break

        lo = max(pos + int(15.0 * sample_rate), end_target - search_radius)
        hi = min(total_samples - win, end_target + search_radius)
        best_cut = end_target
        if hi > lo:
            # Buscar la ventana de 250 ms con menor energía (pausa al hablar)
            step = max(1, win // 2)
            min_energy = float("inf")
            for idx in range(lo, hi, step):
                seg = audio_np[idx:idx + win]
                energy = float(np.dot(seg, seg))
                if energy < min_energy:
                    min_energy = energy
                    best_cut = idx + win // 2

        chunks.append((pos / sample_rate, audio_np[pos:best_cut]))
        pos = best_cut

    return chunks


class AutoSubtitleWorker(QThread):
    """Hilo asíncrono para extraer audio y generar subtítulos .srt automáticamente."""
    progress_signal = pyqtSignal(int, str)   # -1 indica progreso indeterminado (descargando/cargando)
    finished_signal = pyqtSignal(bool, str)

    def __init__(self, media_path: str, language: str = "auto", model_size: str = "small"):
        super().__init__()
        self.media_path = media_path
        self.language = language
        self.model_size = model_size
        self._is_cancelled = False

    def cancel(self):
        self._is_cancelled = True

    def run(self):
        temp_wav = None
        try:
            if not self.media_path or not os.path.exists(self.media_path):
                self.finished_signal.emit(False, "No hay ningún archivo local válido cargado para subtitular.")
                return

            try:
                import imageio_ffmpeg
            except ImportError:
                self.finished_signal.emit(False, "Falta la librería 'imageio-ffmpeg' para extraer el audio.")
                return

            try:
                from faster_whisper import WhisperModel
            except ImportError:
                self.finished_signal.emit(
                    False,
                    "Falta la librería 'faster-whisper'. Instala las dependencias con:\npip install -r requirements.txt"
                )
                return

            self.progress_signal.emit(5, "Extrayendo pista de audio con FFmpeg...")
            ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
            fd, temp_wav = tempfile.mkstemp(suffix=".wav", prefix="squirrelmedia_sub_")
            os.close(fd)

            cmd = [
                ffmpeg_exe, "-y", "-i", self.media_path,
                "-vn", "-ac", "1", "-ar", "16000", "-f", "wav", temp_wav
            ]
            proc = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            )
            if proc.returncode != 0 or not os.path.exists(temp_wav):
                self.finished_signal.emit(False, "No se pudo extraer audio del archivo (¿contiene pista de sonido?).")
                return

            if self._is_cancelled:
                self.finished_signal.emit(False, "Generación de subtítulos cancelada.")
                return

            self.progress_signal.emit(12, "Leyendo audio en memoria...")
            with wave.open(temp_wav, "rb") as wf:
                raw_pcm = wf.readframes(wf.getnframes())
            audio_np = np.frombuffer(raw_pcm, dtype=np.int16).astype(np.float32) / 32768.0
            if audio_np.size == 0:
                self.finished_signal.emit(False, "La pista de audio extraída está vacía.")
                return

            total_dur = max(1.0, audio_np.size / 16000.0)
            chunks = _split_audio_chunks(audio_np, sample_rate=16000, target_chunk_sec=45.0)

            self.progress_signal.emit(
                -1,
                f"Cargando modelo '{self.model_size}' (la 1ª vez puede descargarlo, espera un momento)..."
            )
            cpu_threads = max(4, os.cpu_count() or 4)
            model = WhisperModel(
                self.model_size,
                device="cpu",
                compute_type="int8",
                cpu_threads=cpu_threads,
                num_workers=1
            )

            if self._is_cancelled:
                self.finished_signal.emit(False, "Generación de subtítulos cancelada.")
                return

            lang_arg = None if self.language == "auto" else self.language
            use_beam = 1 if self.model_size == "tiny" else 2
            srt_lines = []
            idx = 1
            num_chunks = len(chunks)

            for c_idx, (offset_sec, chunk_audio) in enumerate(chunks, start=1):
                if self._is_cancelled:
                    self.finished_signal.emit(False, "Generación de subtítulos cancelada.")
                    return

                base_pct = 15 + int(((c_idx - 1) / num_chunks) * 80)
                self.progress_signal.emit(
                    base_pct,
                    f"Transcribiendo bloque {c_idx}/{num_chunks} ({base_pct}%)..."
                )

                segments, info = model.transcribe(
                    chunk_audio,
                    language=lang_arg,
                    beam_size=use_beam,
                    best_of=1,
                    temperature=0.0,
                    condition_on_previous_text=False,
                    vad_filter=True,
                    vad_parameters={"min_silence_duration_ms": 400}
                )
                # Si el idioma estaba en auto, fijar el detectado en el primer bloque para coherencia y rapidez
                if lang_arg is None and getattr(info, "language", None):
                    lang_arg = info.language

                for seg in segments:
                    if self._is_cancelled:
                        self.finished_signal.emit(False, "Generación de subtítulos cancelada.")
                        return
                    text = (seg.text or "").strip()
                    if not text:
                        continue
                    abs_start = offset_sec + float(seg.start)
                    abs_end = offset_sec + float(seg.end)
                    srt_lines.append(
                        f"{idx}\n{_format_srt_timestamp(abs_start)} --> {_format_srt_timestamp(abs_end)}\n{text}\n"
                    )
                    idx += 1
                    pct = min(96, 15 + int((abs_end / total_dur) * 80))
                    self.progress_signal.emit(
                        pct,
                        f"Bloque {c_idx}/{num_chunks} · {pct}% ({idx - 1} frases)"
                    )

            if not srt_lines:
                self.finished_signal.emit(False, "No se detectó voz hablada en el audio del archivo.")
                return

            base, _ = os.path.splitext(self.media_path)
            srt_path = f"{base}_auto.srt"
            with open(srt_path, "w", encoding="utf-8") as f:
                f.write("\n".join(srt_lines))

            self.progress_signal.emit(100, f"¡Listo! {idx - 1} líneas generadas y cargadas.")
            self.finished_signal.emit(True, srt_path)
        except Exception as e:
            self.finished_signal.emit(False, f"Error generando subtítulos: {e}")
        finally:
            if temp_wav and os.path.exists(temp_wav):
                try:
                    os.remove(temp_wav)
                except Exception:
                    pass
