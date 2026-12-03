"""
Barra inferior de controles multimedia de SquirrelMedia.
Iconografía vectorial pura de alta fidelidad, diseño angular moderno y paleta Ardilla (naranja, marrón y verde).
"""
from typing import Optional
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QSlider, QLabel,
    QComboBox, QToolTip
)
from PyQt6.QtCore import Qt, pyqtSignal, QPoint, QSize
from PyQt6.QtGui import QMouseEvent

from .icon_factory import (
    get_play_icon, get_pause_icon, get_stop_icon, get_prev_icon, get_next_icon,
    get_seek_back_icon, get_seek_fwd_icon, get_step_back_icon, get_step_fwd_icon,
    get_volume_icon, get_fullscreen_icon,
    get_camera_icon, get_equalizer_icon, get_compressor_icon, get_sidebar_icon,
    get_subtitles_icon
)

class SeekSlider(QSlider):
    """Slider de navegación con previsualización temporal en tooltip."""
    seek_requested = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(Qt.Orientation.Horizontal, parent)
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._is_dragging = False

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self._is_dragging = True
            self.setSliderDown(True)
            val = self._pos_to_val(event.position().x())
            self.setValue(val)
            self.seek_requested.emit(val)
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent):
        val = self._pos_to_val(event.position().x())
        time_str = self._format_ms(val)
        global_pos = self.mapToGlobal(QPoint(int(event.position().x()), -24))
        QToolTip.showText(global_pos, time_str, self)
        if self._is_dragging and (event.buttons() & Qt.MouseButton.LeftButton):
            self.setValue(val)
            self.seek_requested.emit(val)
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton and self._is_dragging:
            self._is_dragging = False
            val = self._pos_to_val(event.position().x())
            self.setValue(val)
            self.setSliderDown(False)
            event.accept()
        else:
            super().mouseReleaseEvent(event)

    def _pos_to_val(self, x: float) -> int:
        ratio = max(0.0, min(1.0, x / max(1, self.width())))
        return int(self.minimum() + ratio * (self.maximum() - self.minimum()))

    def _format_ms(self, ms: int) -> str:
        s = ms // 1000
        m = s // 60
        s = s % 60
        h = m // 60
        m = m % 60
        if h > 0:
            return f"{h:02d}:{m:02d}:{s:02d}"
        return f"{m:02d}:{s:02d}"


class VolumeSlider(QSlider):
    """Slider de volumen que sube y baja siempre de 5 en 5 con la rueda del ratón."""
    def __init__(self, parent=None):
        super().__init__(Qt.Orientation.Horizontal, parent)
        self.setSingleStep(5)
        self.setPageStep(5)

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        if delta != 0:
            step = 5 if delta > 0 else -5
            new_val = max(self.minimum(), min(self.maximum(), int(round((self.value() + step) / 5.0)) * 5))
            self.setValue(new_val)
            event.accept()
        else:
            super().wheelEvent(event)


class ControlsBar(QWidget):
    play_pause_clicked = pyqtSignal()
    stop_clicked = pyqtSignal()
    prev_clicked = pyqtSignal()
    next_clicked = pyqtSignal()
    seek_delta_clicked = pyqtSignal(int)
    step_frame_clicked = pyqtSignal(int)
    seek_position_requested = pyqtSignal(int)
    volume_changed = pyqtSignal(int)
    mute_toggled = pyqtSignal()
    speed_changed = pyqtSignal(float)
    aspect_ratio_changed = pyqtSignal(str)
    control_center_clicked = pyqtSignal()
    compression_clicked = pyqtSignal()
    snapshot_clicked = pyqtSignal()
    subtitles_toggled = pyqtSignal()
    playlist_toggled = pyqtSignal()
    fullscreen_toggled = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("ControlsBar")
        self.setStyleSheet("#ControlsBar { background-color: #0e0e0e; border-top: 1px solid #7c4a26; padding: 4px; }")
        self.is_seeking = False
        self.is_playing = False
        self.is_muted = False
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 4, 10, 6)
        main_layout.setSpacing(4)

        # 1. Barra de progreso superior
        self.slider_seek = SeekSlider(self)
        self.slider_seek.setRange(0, 1000)
        self.slider_seek.sliderPressed.connect(self._on_seek_pressed)
        self.slider_seek.sliderReleased.connect(self._on_seek_released)
        self.slider_seek.seek_requested.connect(self.seek_position_requested.emit)
        main_layout.addWidget(self.slider_seek)

        # 2. Controles inferiores
        controls_layout = QHBoxLayout()
        controls_layout.setContentsMargins(0, 0, 0, 0)
        controls_layout.setSpacing(6)

        # Botón Play / Pause Principal
        self.btn_playpause = QPushButton()
        self.btn_playpause.setIcon(get_play_icon("#ffffff", 20))
        self.btn_playpause.setIconSize(QSize(20, 20))
        self.btn_playpause.setProperty("class", "player-btn-main")
        self.btn_playpause.setToolTip("Reproducir / Pausar (Espacio)")
        self.btn_playpause.clicked.connect(self.play_pause_clicked.emit)
        controls_layout.addWidget(self.btn_playpause)

        # Botón Stop
        self.btn_stop = QPushButton()
        self.btn_stop.setIcon(get_stop_icon("#fef3c7", 16))
        self.btn_stop.setIconSize(QSize(16, 16))
        self.btn_stop.setProperty("class", "player-btn")
        self.btn_stop.setToolTip("Detener reproducción")
        self.btn_stop.clicked.connect(self.stop_clicked.emit)
        controls_layout.addWidget(self.btn_stop)

        # Salto atrás 5s
        self.btn_jump_back = QPushButton()
        self.btn_jump_back.setIcon(get_seek_back_icon("#fef3c7", 16))
        self.btn_jump_back.setIconSize(QSize(16, 16))
        self.btn_jump_back.setProperty("class", "player-btn")
        self.btn_jump_back.setToolTip("Retroceder 5s (Flecha Izq)")
        self.btn_jump_back.clicked.connect(lambda: self.seek_delta_clicked.emit(-5000))
        controls_layout.addWidget(self.btn_jump_back)

        # Salto adelante 5s
        self.btn_jump_fwd = QPushButton()
        self.btn_jump_fwd.setIcon(get_seek_fwd_icon("#fef3c7", 16))
        self.btn_jump_fwd.setIconSize(QSize(16, 16))
        self.btn_jump_fwd.setProperty("class", "player-btn")
        self.btn_jump_fwd.setToolTip("Avanzar 5s (Flecha Der)")
        self.btn_jump_fwd.clicked.connect(lambda: self.seek_delta_clicked.emit(5000))
        controls_layout.addWidget(self.btn_jump_fwd)

        # Paso de fotograma atrás (-1 frame)
        self.btn_step_back = QPushButton()
        self.btn_step_back.setIcon(get_step_back_icon("#fef3c7", 16))
        self.btn_step_back.setIconSize(QSize(16, 16))
        self.btn_step_back.setProperty("class", "player-btn")
        self.btn_step_back.setToolTip("Retroceder 1 Fotograma (, / Shift+Izq)")
        self.btn_step_back.clicked.connect(lambda: self.step_frame_clicked.emit(-1))
        controls_layout.addWidget(self.btn_step_back)

        # Paso de fotograma adelante (+1 frame)
        self.btn_step_fwd = QPushButton()
        self.btn_step_fwd.setIcon(get_step_fwd_icon("#fef3c7", 16))
        self.btn_step_fwd.setIconSize(QSize(16, 16))
        self.btn_step_fwd.setProperty("class", "player-btn")
        self.btn_step_fwd.setToolTip("Avanzar 1 Fotograma (. / Shift+Der / D)")
        self.btn_step_fwd.clicked.connect(lambda: self.step_frame_clicked.emit(1))
        controls_layout.addWidget(self.btn_step_fwd)

        # Pista anterior
        self.btn_prev = QPushButton()
        self.btn_prev.setIcon(get_prev_icon("#fef3c7", 16))
        self.btn_prev.setIconSize(QSize(16, 16))
        self.btn_prev.setProperty("class", "player-btn")
        self.btn_prev.setToolTip("Pista anterior (RePág)")
        self.btn_prev.clicked.connect(self.prev_clicked.emit)
        controls_layout.addWidget(self.btn_prev)

        # Pista siguiente
        self.btn_next = QPushButton()
        self.btn_next.setIcon(get_next_icon("#fef3c7", 16))
        self.btn_next.setIconSize(QSize(16, 16))
        self.btn_next.setProperty("class", "player-btn")
        self.btn_next.setToolTip("Pista siguiente (AvPág)")
        self.btn_next.clicked.connect(self.next_clicked.emit)
        controls_layout.addWidget(self.btn_next)

        # Indicador digital de tiempo
        self.lbl_time = QLabel("00:00:00 / 00:00:00")
        self.lbl_time.setProperty("class", "time-label")
        self.lbl_time.setStyleSheet("font-family: 'Consolas', monospace; font-size: 11px; color: #4ade80; margin: 0 10px; font-weight: bold;")
        controls_layout.addWidget(self.lbl_time)

        controls_layout.addStretch()

        # Control de Volumen con icono vectorial
        self.btn_mute = QPushButton()
        self.btn_mute.setIcon(get_volume_icon(is_muted=False, color="#fef3c7", size=18))
        self.btn_mute.setIconSize(QSize(18, 18))
        self.btn_mute.setProperty("class", "player-btn")
        self.btn_mute.setToolTip("Silenciar / Activar sonido (M)")
        self.btn_mute.clicked.connect(self.mute_toggled.emit)
        controls_layout.addWidget(self.btn_mute)

        self.slider_vol = VolumeSlider(self)
        self.slider_vol.setRange(0, 100)
        self.slider_vol.setValue(80)
        self.slider_vol.setFixedWidth(75)
        self.slider_vol.setToolTip("Control de volumen (Rueda del ratón o Flechas +/-5%)")
        self.slider_vol.valueChanged.connect(self._on_vol_changed)
        controls_layout.addWidget(self.slider_vol)

        self.lbl_vol = QLabel("80%")
        self.lbl_vol.setStyleSheet("font-size: 11px; color: #d6b89c; min-width: 32px;")
        controls_layout.addWidget(self.lbl_vol)

        # Selector de Velocidad
        self.combo_speed = QComboBox()
        self.combo_speed.addItems(["0.5x", "0.75x", "1.0x", "1.25x", "1.5x", "2.0x"])
        self.combo_speed.setCurrentText("1.0x")
        self.combo_speed.setMinimumWidth(72)
        self.combo_speed.setToolTip("Velocidad de reproducción (C: +0.1, X: -0.1, Z: 1.0x)")
        self.combo_speed.currentTextChanged.connect(self._on_speed_text_changed)
        controls_layout.addWidget(self.combo_speed)

        # Selector de Relación de Aspecto
        self.combo_aspect = QComboBox()
        self.combo_aspect.addItems(["Auto", "16:9", "4:3", "21:9", "Expandir"])
        self.combo_aspect.setMinimumWidth(94)
        self.combo_aspect.setToolTip("Relación de aspecto (1: Auto, 2: 16:9, 3: 4:3, 4: 21:9, 5: Expandir)")
        self.combo_aspect.currentTextChanged.connect(self.aspect_ratio_changed.emit)
        controls_layout.addWidget(self.combo_aspect)

        # Activar / Desactivar Subtítulos
        self.btn_subtitles = QPushButton()
        self.btn_subtitles.setIcon(get_subtitles_icon(is_enabled=True, color="#4ade80", size=18))
        self.btn_subtitles.setIconSize(QSize(18, 18))
        self.btn_subtitles.setProperty("class", "player-btn")
        self.btn_subtitles.setToolTip("Activar / Desactivar Subtítulos (S / Alt+S)")
        self.btn_subtitles.clicked.connect(self.subtitles_toggled.emit)
        controls_layout.addWidget(self.btn_subtitles)

        # Captura de pantalla
        self.btn_snap = QPushButton()
        self.btn_snap.setIcon(get_camera_icon("#fef3c7", 16))
        self.btn_snap.setIconSize(QSize(16, 16))
        self.btn_snap.setProperty("class", "player-btn")
        self.btn_snap.setToolTip("Captura de fotograma a PNG (Ctrl+E)")
        self.btn_snap.clicked.connect(self.snapshot_clicked.emit)
        controls_layout.addWidget(self.btn_snap)

        # Centro de Control / Ecualizador y FFT F7
        self.btn_f7 = QPushButton()
        self.btn_f7.setIcon(get_equalizer_icon("#4ade80", 16))
        self.btn_f7.setIconSize(QSize(16, 16))
        self.btn_f7.setProperty("class", "player-btn")
        self.btn_f7.setToolTip("Centro de Control, Ecualizador y Espectro FFT (F7)")
        self.btn_f7.clicked.connect(self.control_center_clicked.emit)
        controls_layout.addWidget(self.btn_f7)

        # Compresión Multimedia
        self.btn_compress = QPushButton(" Transcodificar")
        self.btn_compress.setIcon(get_compressor_icon("#ffffff", 16))
        self.btn_compress.setIconSize(QSize(16, 16))
        self.btn_compress.setProperty("class", "accent-btn")
        self.btn_compress.setMinimumWidth(122)
        self.btn_compress.setToolTip("Estudio de Compresión y Transcodificación")
        self.btn_compress.clicked.connect(self.compression_clicked.emit)
        controls_layout.addWidget(self.btn_compress)

        # Panel lateral F8
        self.btn_f8 = QPushButton()
        self.btn_f8.setIcon(get_sidebar_icon("#fef3c7", 16))
        self.btn_f8.setIconSize(QSize(16, 16))
        self.btn_f8.setProperty("class", "player-btn")
        self.btn_f8.setToolTip("Mostrar/Ocultar Panel Lateral (F8)")
        self.btn_f8.clicked.connect(self.playlist_toggled.emit)
        controls_layout.addWidget(self.btn_f8)

        # Pantalla completa
        self.btn_fullscreen = QPushButton()
        self.btn_fullscreen.setIcon(get_fullscreen_icon("#fef3c7", 16))
        self.btn_fullscreen.setIconSize(QSize(16, 16))
        self.btn_fullscreen.setProperty("class", "player-btn")
        self.btn_fullscreen.setToolTip("Pantalla completa (Enter / F)")
        self.btn_fullscreen.clicked.connect(self.fullscreen_toggled.emit)
        controls_layout.addWidget(self.btn_fullscreen)

        main_layout.addLayout(controls_layout)

    def set_playing_state(self, is_playing: bool):
        self.is_playing = is_playing
        if is_playing:
            self.btn_playpause.setIcon(get_pause_icon("#ffffff", 20))
        else:
            self.btn_playpause.setIcon(get_play_icon("#ffffff", 20))

    def update_time(self, current_ms: int, total_ms: int):
        if not self.is_seeking:
            self.slider_seek.setRange(0, max(1, total_ms))
            self.slider_seek.setValue(current_ms)

        cur_str = self._format_ms(current_ms)
        tot_str = self._format_ms(total_ms)
        self.lbl_time.setText(f"{cur_str} / {tot_str}")

    def update_volume_ui(self, vol: int, is_muted: bool):
        self.is_muted = is_muted
        self.slider_vol.blockSignals(True)
        self.slider_vol.setValue(vol)
        self.slider_vol.blockSignals(False)
        self.lbl_vol.setText(f"{vol}%")
        self.btn_mute.setIcon(get_volume_icon(is_muted=(is_muted or vol == 0), color="#fef3c7", size=18))

    def set_subtitles_state(self, enabled: bool):
        self.btn_subtitles.setIcon(get_subtitles_icon(is_enabled=enabled, color="#4ade80", size=18))
        state_txt = "ACTIVADOS" if enabled else "DESACTIVADOS"
        self.btn_subtitles.setToolTip(f"Subtítulos: {state_txt} (S / Alt+S)")

    def _on_vol_changed(self, val: int):
        self.lbl_vol.setText(f"{val}%")
        self.volume_changed.emit(val)

    def _on_speed_text_changed(self, text: str):
        try:
            val = float(text.replace("x", ""))
            self.speed_changed.emit(val)
        except ValueError:
            pass

    def _on_seek_pressed(self):
        self.is_seeking = True

    def _on_seek_released(self):
        self.is_seeking = False
        self.seek_position_requested.emit(self.slider_seek.value())

    def _format_ms(self, ms: int) -> str:
        s = ms // 1000
        m = s // 60
        s = s % 60
        h = m // 60
        m = m % 60
        return f"{h:02d}:{m:02d}:{s:02d}"
