"""
Centro de Control de Reproducción y Procesamiento (F7) - SquirrelMedia.
Ajustes de imagen/vídeo, Ecualizador gráfico de 10 bandas con presets,
Analizador de Espectro FFT en tiempo real y Repetición A-B.
"""
from typing import Dict, List, Optional
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTabWidget, QWidget, QLabel,
    QSlider, QPushButton, QComboBox, QGroupBox, QGridLayout
)
from PyQt6.QtCore import Qt, pyqtSignal
from .spectrum_widget import SpectrumAnalyzerWidget

EQUALIZER_PRESETS: Dict[str, List[int]] = {
    "Plano (Flat)": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    "Rock": [5, 4, 3, 1, -1, -1, 1, 3, 4, 5],
    "Pop": [-1, 1, 3, 4, 4, 3, 1, -1, -1, -1],
    "Clásica": [5, 4, 3, 2, -1, -1, 0, 2, 3, 4],
    "Bass Boost": [8, 7, 6, 4, 2, 0, 0, 0, 0, 0],
    "Voz / Diálogos": [-4, -3, 0, 2, 4, 5, 4, 2, 0, -2],
    "Jazz": [3, 2, 1, 2, -1, -1, 0, 1, 2, 3],
    "Electrónica": [6, 5, 2, 0, -2, 2, 1, 3, 5, 6]
}

BAND_FREQUENCIES = ["32Hz", "64Hz", "125Hz", "250Hz", "500Hz", "1kHz", "2kHz", "4kHz", "8kHz", "16kHz"]

class ControlCenterDialog(QDialog):
    video_adjustments_changed = pyqtSignal(dict)
    equalizer_changed = pyqtSignal(list, int)
    ab_repeat_changed = pyqtSignal(int, int)
    osd_requested = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Centro de Control, Ecualizador y Espectro FFT (F7) - SquirrelMedia")
        self.resize(620, 510)
        self.point_a_ms = -1
        self.point_b_ms = -1
        self.current_player_pos_ms = 0

        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(10)

        self.tabs = QTabWidget()

        # Pestaña 1: Vídeo
        video_tab = self.create_video_tab()
        self.tabs.addTab(video_tab, "Filtros de Vídeo")

        # Pestaña 2: Audio / Ecualizador
        audio_tab = self.create_audio_tab()
        self.tabs.addTab(audio_tab, "Ecualizador de Audio")

        # Pestaña 3: Analizador de Espectro FFT
        fft_tab = self.create_fft_tab()
        self.tabs.addTab(fft_tab, "Espectro FFT")

        # Pestaña 4: Bucle A-B
        ab_tab = self.create_ab_tab()
        self.tabs.addTab(ab_tab, "Bucle de Estudio A-B")

        main_layout.addWidget(self.tabs)

        # Botón inferior
        bottom_box = QHBoxLayout()
        close_btn = QPushButton("Cerrar")
        close_btn.setProperty("class", "accent-btn")
        close_btn.clicked.connect(self.hide)
        bottom_box.addStretch()
        bottom_box.addWidget(close_btn)
        main_layout.addLayout(bottom_box)

    def create_video_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)

        grp = QGroupBox("Ajustes de Color y Luminancia")
        grid = QGridLayout(grp)
        grid.setSpacing(8)

        # Brillo
        grid.addWidget(QLabel("Brillo:"), 0, 0)
        self.slider_bright = QSlider(Qt.Orientation.Horizontal)
        self.slider_bright.setRange(-100, 100)
        self.slider_bright.setValue(0)
        self.lbl_bright = QLabel("0")
        self.slider_bright.valueChanged.connect(lambda v: (self.lbl_bright.setText(str(v)), self._emit_video()))
        grid.addWidget(self.slider_bright, 0, 1)
        grid.addWidget(self.lbl_bright, 0, 2)

        # Contraste
        grid.addWidget(QLabel("Contraste:"), 1, 0)
        self.slider_contrast = QSlider(Qt.Orientation.Horizontal)
        self.slider_contrast.setRange(-100, 100)
        self.slider_contrast.setValue(0)
        self.lbl_contrast = QLabel("0")
        self.slider_contrast.valueChanged.connect(lambda v: (self.lbl_contrast.setText(str(v)), self._emit_video()))
        grid.addWidget(self.slider_contrast, 1, 1)
        grid.addWidget(self.lbl_contrast, 1, 2)

        # Saturación
        grid.addWidget(QLabel("Saturación:"), 2, 0)
        self.slider_sat = QSlider(Qt.Orientation.Horizontal)
        self.slider_sat.setRange(-100, 100)
        self.slider_sat.setValue(0)
        self.lbl_sat = QLabel("0")
        self.slider_sat.valueChanged.connect(lambda v: (self.lbl_sat.setText(str(v)), self._emit_video()))
        grid.addWidget(self.slider_sat, 2, 1)
        grid.addWidget(self.lbl_sat, 2, 2)

        # Matiz / Hue
        grid.addWidget(QLabel("Tono (Matiz):"), 3, 0)
        self.slider_hue = QSlider(Qt.Orientation.Horizontal)
        self.slider_hue.setRange(-180, 180)
        self.slider_hue.setValue(0)
        self.lbl_hue = QLabel("0°")
        self.slider_hue.valueChanged.connect(lambda v: (self.lbl_hue.setText(f"{v}°"), self._emit_video()))
        grid.addWidget(self.slider_hue, 3, 1)
        grid.addWidget(self.lbl_hue, 3, 2)

        layout.addWidget(grp)

        btn_reset = QPushButton("Restablecer Filtros a Cero")
        btn_reset.clicked.connect(self.reset_video_adjustments)
        layout.addWidget(btn_reset)
        layout.addStretch()
        return widget

    def create_audio_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)

        top_box = QHBoxLayout()
        top_box.addWidget(QLabel("Perfil de Ecualización:"))
        self.combo_presets = QComboBox()
        self.combo_presets.addItems(list(EQUALIZER_PRESETS.keys()))
        self.combo_presets.currentTextChanged.connect(self.apply_preset)
        top_box.addWidget(self.combo_presets)
        layout.addLayout(top_box)

        eq_grp = QGroupBox("Ecualizador Gráfico de 10 Bandas (-12 dB a +12 dB)")
        eq_layout = QHBoxLayout(eq_grp)

        self.band_sliders: List[QSlider] = []
        for i, freq in enumerate(BAND_FREQUENCIES):
            band_box = QVBoxLayout()
            val_lbl = QLabel("0")
            val_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            val_lbl.setStyleSheet("font-size: 10px; color: #d6b89c;")

            slider = QSlider(Qt.Orientation.Vertical)
            slider.setRange(-12, 12)
            slider.setValue(0)
            slider.valueChanged.connect(lambda val, l=val_lbl: (l.setText(f"{val:+d}"), self._emit_audio()))

            lbl_f = QLabel(freq)
            lbl_f.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_f.setStyleSheet("font-size: 9px; font-weight: 600; color: #fb923c;")

            band_box.addWidget(val_lbl)
            band_box.addWidget(slider, 1, Qt.AlignmentFlag.AlignHCenter)
            band_box.addWidget(lbl_f)

            eq_layout.addLayout(band_box)
            self.band_sliders.append(slider)

        layout.addWidget(eq_grp)

        btn_reset = QPushButton("Restablecer a Plano (0 dB)")
        btn_reset.clicked.connect(lambda: (self.combo_presets.setCurrentText("Plano (Flat)"), self.apply_preset("Plano (Flat)")))
        layout.addWidget(btn_reset)
        return widget

    def create_fft_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(8)

        desc = QLabel(
            "El analizador de espectro FFT muestra en tiempo real la intensidad de cada grupo de frecuencias "
            "del sonido (graves a la izquierda, medios en el centro y agudos a la derecha)."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet("color: #d6b89c; font-size: 11px;")
        layout.addWidget(desc)

        self.spectrum_widget = SpectrumAnalyzerWidget(num_bars=32, parent=widget)
        layout.addWidget(self.spectrum_widget, 1)
        return widget

    def load_media_for_fft(self, media_path: str):
        if hasattr(self, "spectrum_widget"):
            self.spectrum_widget.load_media(media_path)

    def set_fft_eq_bands(self, bands: list):
        if hasattr(self, "spectrum_widget"):
            self.spectrum_widget.set_eq_bands(bands)

    def show_fft_tab(self):
        self.tabs.setCurrentIndex(2)
        self.show()
        self.raise_()

    def create_ab_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)

        grp = QGroupBox("Control de Bucle A-B (Repetición continua de fragmento)")
        v_box = QVBoxLayout(grp)

        self.lbl_ab_status = QLabel("Estado: Bucle inactivo (reproducción normal)")
        self.lbl_ab_status.setStyleSheet("font-size: 13px; color: #fef3c7; font-weight: bold; padding: 6px 0;")
        v_box.addWidget(self.lbl_ab_status)

        self.lbl_points = QLabel("Punto [A]: --:-- | Punto [B]: --:--")
        self.lbl_points.setStyleSheet("font-family: monospace; font-size: 14px; color: #fb923c; padding: 4px 0;")
        v_box.addWidget(self.lbl_points)

        btn_box = QHBoxLayout()
        self.btn_set_a = QPushButton("Fijar Punto [A] (Inicio)")
        self.btn_set_a.clicked.connect(self.set_a)
        btn_box.addWidget(self.btn_set_a)

        self.btn_set_b = QPushButton("Fijar Punto [B] (Fin)")
        self.btn_set_b.clicked.connect(self.set_b)
        btn_box.addWidget(self.btn_set_b)

        self.btn_clear_ab = QPushButton("Borrar Bucle")
        self.btn_clear_ab.clicked.connect(self.clear_ab)
        btn_box.addWidget(self.btn_clear_ab)

        v_box.addLayout(btn_box)
        layout.addWidget(grp)

        info = QLabel(
            "<b>Atajos de teclado para repetición:</b><br>"
            "• Tecla <b>[</b>: Fijar punto de inicio A<br>"
            "• Tecla <b>]</b>: Fijar punto final B y activar repetición<br>"
            "• Tecla <b>\\</b> (o Retroceso): Restablecer repetición A-B"
        )
        info.setStyleSheet("color: #d6b89c; font-size: 11px; padding: 8px;")
        layout.addWidget(info)
        layout.addStretch()
        return widget

    def update_player_pos(self, pos_ms: int, is_playing: bool = False, playback_rate: float = 1.0):
        self.current_player_pos_ms = pos_ms
        if hasattr(self, "spectrum_widget"):
            self.spectrum_widget.update_position(pos_ms, is_playing, playback_rate)

    def set_a(self):
        self.point_a_ms = self.current_player_pos_ms
        self._update_ab_ui()
        self.osd_requested.emit(f"Punto A fijado: {self._format_time(self.point_a_ms)}")

    def set_b(self):
        if self.point_a_ms < 0:
            self.point_a_ms = 0
        if self.current_player_pos_ms > self.point_a_ms:
            self.point_b_ms = self.current_player_pos_ms
            self._update_ab_ui()
            self.ab_repeat_changed.emit(self.point_a_ms, self.point_b_ms)
            self.osd_requested.emit(f"Bucle A-B activo ({self._format_time(self.point_a_ms)} -> {self._format_time(self.point_b_ms)})")

    def clear_ab(self):
        self.point_a_ms = -1
        self.point_b_ms = -1
        self._update_ab_ui()
        self.ab_repeat_changed.emit(-1, -1)
        self.osd_requested.emit("Bucle A-B desactivado")

    def _update_ab_ui(self):
        a_str = self._format_time(self.point_a_ms) if self.point_a_ms >= 0 else "--:--"
        b_str = self._format_time(self.point_b_ms) if self.point_b_ms >= 0 else "--:--"
        self.lbl_points.setText(f"Punto [A]: {a_str} | Punto [B]: {b_str}")
        if self.point_a_ms >= 0 and self.point_b_ms >= 0:
            self.lbl_ab_status.setText("Estado: ¡Bucle A-B ACTIVO!")
            self.lbl_ab_status.setStyleSheet("color: #4ade80; font-weight: bold; font-size: 13px;")
        elif self.point_a_ms >= 0:
            self.lbl_ab_status.setText("Estado: Punto A fijado. Esperando fijar punto B...")
            self.lbl_ab_status.setStyleSheet("color: #fb923c; font-weight: bold; font-size: 13px;")
        else:
            self.lbl_ab_status.setText("Estado: Bucle inactivo (reproducción normal)")
            self.lbl_ab_status.setStyleSheet("color: #fef3c7; font-weight: bold; font-size: 13px;")

    def _format_time(self, ms: int) -> str:
        s = ms // 1000
        m = s // 60
        s = s % 60
        h = m // 60
        m = m % 60
        if h > 0:
            return f"{h:02d}:{m:02d}:{s:02d}"
        return f"{m:02d}:{s:02d}"

    def reset_video_adjustments(self):
        self.slider_bright.setValue(0)
        self.slider_contrast.setValue(0)
        self.slider_sat.setValue(0)
        self.slider_hue.setValue(0)
        self._emit_video()
        self.osd_requested.emit("Filtros de vídeo restablecidos")

    def apply_preset(self, name: str):
        if name in EQUALIZER_PRESETS:
            vals = EQUALIZER_PRESETS[name]
            for slider, val in zip(self.band_sliders, vals):
                slider.setValue(val)
            self._emit_audio()
            self.osd_requested.emit(f"Ecualizador: {name}")

    def _emit_video(self):
        data = {
            'brightness': self.slider_bright.value(),
            'contrast': self.slider_contrast.value(),
            'saturation': self.slider_sat.value(),
            'hue': self.slider_hue.value()
        }
        self.video_adjustments_changed.emit(data)

    def _emit_audio(self):
        bands = [s.value() for s in self.band_sliders]
        self.equalizer_changed.emit(bands, 0)
