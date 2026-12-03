"""
Ventana Principal de SquirrelMedia.
Aplicación nativa de escritorio en Python y PyQt6 con aceleración por hardware.
Paleta SquirrelMedia: fondo negro, barras y detalles verdes, líneas naranja y marrón.
"""
import os
import sys
from typing import Optional
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QFileDialog,
    QMessageBox, QMenuBar, QMenu, QStatusBar, QApplication
)
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtCore import QUrl, Qt
from PyQt6.QtGui import QAction, QKeySequence, QIcon, QDesktopServices

from .styles import SQUIRRELMEDIA_THEME, register_style_assets
from .video_widget import VideoDisplayWidget
from .controls_bar import ControlsBar
from .playlist_panel import PlaylistPanel
from .control_center_dialog import ControlCenterDialog
from .compression_dialog import CompressionDialog
from .subtitle_manager import SubtitleManager, AutoSubtitleWorker
from .shortcuts_dialog import ShortcutsHelpDialog
from .stream_manager import StreamDownloadDialog, find_matching_subtitle
from .updater import UpdateCheckerDialog, StartupUpdateWorker, check_dependencies, CURRENT_VERSION
from .web_remote_server import WebRemoteServer
from .audio_equalizer import RealtimeEqualizerEngine

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        register_style_assets()
        self.setWindowTitle("SquirrelMedia")
        self.resize(1180, 720)
        self.setStyleSheet(SQUIRRELMEDIA_THEME)
        logo_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "squirrelmedia_logo.png")
        if os.path.exists(logo_path):
            self.setWindowIcon(QIcon(logo_path))
        self.setAcceptDrops(True)

        # 1. Componentes de Reproducción QtMultimedia + Ecualizador real de 10 bandas
        self.player = QMediaPlayer(self)
        self.audio_output = QAudioOutput(self)
        self.player.setAudioOutput(self.audio_output)
        self.audio_output.setVolume(0.8)
        self._user_muted = False

        self.eq_engine = RealtimeEqualizerEngine(self)
        self.eq_engine.set_volume(0.8)
        self.eq_engine.ready_changed.connect(lambda _: self._update_audio_routing())

        # 2. Gestor de Subtítulos, generador automático, servidor remoto web y comprobador de actualizaciones
        self.subtitle_manager = SubtitleManager()
        self.auto_sub_worker: Optional[AutoSubtitleWorker] = None
        self.web_remote: Optional[WebRemoteServer] = None
        self.startup_update_worker: Optional[StartupUpdateWorker] = None

        # 3. Estado de repetición A-B
        self.ab_start_ms = -1
        self.ab_end_ms = -1

        # 4. Interfaz de Usuario
        self.init_ui()
        self.setup_menu_bar()
        self.setup_shortcuts()
        self.setup_player_connections()

        # 5. Cargar muestras iniciales si existen
        self._load_initial_samples()

        # 6. Buscar actualizaciones en segundo plano al iniciar
        self._start_background_update_check()

    def init_ui(self):
        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)

        root_vbox = QVBoxLayout(central_widget)
        root_vbox.setContentsMargins(0, 0, 0, 0)
        root_vbox.setSpacing(0)

        # Contenedor horizontal: Pantalla de vídeo + Panel lateral derecho
        content_hbox = QHBoxLayout()
        content_hbox.setContentsMargins(0, 0, 0, 0)
        content_hbox.setSpacing(0)

        # Área de vídeo y OSD (conectada al QVideoSink para filtros de imagen en tiempo real)
        self.video_display = VideoDisplayWidget(self)
        self.player.setVideoSink(self.video_display.video_sink)
        content_hbox.addWidget(self.video_display, 1)

        # Panel lateral F8 (Cola de pistas, Códecs y Subtítulos)
        self.playlist_panel = PlaylistPanel(self)
        content_hbox.addWidget(self.playlist_panel)
        root_vbox.addLayout(content_hbox, 1)

        # Barra de Controles Inferior
        self.controls_bar = ControlsBar(self)
        root_vbox.addWidget(self.controls_bar)

        # Barra de estado inferior
        self.status_bar = QStatusBar(self)
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("SquirrelMedia Listo. Arrastra archivos o pulsa Ctrl+O para abrir medios.")

        # Diálogos especializados
        self.control_center_dialog = ControlCenterDialog(self)
        self.control_center_dialog.video_adjustments_changed.connect(self._on_video_adjustments)
        self.control_center_dialog.equalizer_changed.connect(self._on_equalizer_changed)
        self.control_center_dialog.ab_repeat_changed.connect(self._on_ab_repeat_changed)
        self.control_center_dialog.osd_requested.connect(self.video_display.show_osd)

        # Conexiones del panel lateral
        self.playlist_panel.item_double_clicked.connect(self.play_playlist_index)
        self.playlist_panel.subtitle_loaded.connect(self.load_subtitle_file)
        self.playlist_panel.subtitle_toggled.connect(self.toggle_subtitles)
        self.playlist_panel.subtitle_sync_adjusted.connect(self.adjust_subtitle_sync)
        self.playlist_panel.subtitle_font_changed.connect(self.set_subtitle_font_size)
        self.playlist_panel.auto_subtitle_requested.connect(self.generate_auto_subtitles)
        self.playlist_panel.auto_subtitle_cancel_requested.connect(self.cancel_auto_subtitles)
        self.playlist_panel.osd_requested.connect(self.video_display.show_osd)

        # Conexiones de la barra de controles
        self.controls_bar.play_pause_clicked.connect(self.toggle_play_pause)
        self.controls_bar.stop_clicked.connect(self.stop_playback)
        self.controls_bar.prev_clicked.connect(self.play_previous)
        self.controls_bar.next_clicked.connect(self.play_next)
        self.controls_bar.seek_delta_clicked.connect(self.seek_delta)
        self.controls_bar.step_frame_clicked.connect(self.step_frame)
        self.controls_bar.seek_position_requested.connect(self.seek_position)
        self.controls_bar.volume_changed.connect(self.set_volume)
        self.controls_bar.mute_toggled.connect(self.toggle_mute)
        self.controls_bar.speed_changed.connect(self.set_playback_speed)
        self.controls_bar.aspect_ratio_changed.connect(self.set_aspect_ratio)
        self.controls_bar.control_center_clicked.connect(self.toggle_control_center)
        self.controls_bar.compression_clicked.connect(self.open_compression_studio)
        self.controls_bar.snapshot_clicked.connect(self.take_snapshot)
        self.controls_bar.subtitles_toggled.connect(lambda: self.toggle_subtitles(not self.subtitle_manager.is_enabled))
        self.controls_bar.playlist_toggled.connect(self.toggle_playlist_panel)
        self.controls_bar.fullscreen_toggled.connect(self.toggle_fullscreen)

        # Eventos sobre el área de vídeo
        self.video_display.play_pause_toggle_requested.connect(self.toggle_play_pause)
        self.video_display.fullscreen_toggle_requested.connect(self.toggle_fullscreen)
        self.video_display.volume_delta_requested.connect(self.delta_volume)
        self.video_display.mute_toggle_requested.connect(self.toggle_mute)
        self.video_display.file_dropped.connect(self.handle_dropped_file)
        self.video_display.action_triggered.connect(self.handle_video_action)

    def setup_player_connections(self):
        self.player.positionChanged.connect(self._on_player_position_changed)
        self.player.durationChanged.connect(self._on_player_duration_changed)
        self.player.playbackStateChanged.connect(self._on_playback_state_changed)
        self.player.mediaStatusChanged.connect(self._on_media_status_changed)
        self.player.errorOccurred.connect(self._on_player_error)

    def setup_menu_bar(self):
        mb = self.menuBar()

        # Menú Archivo
        menu_file = mb.addMenu("&Archivo")
        act_open = menu_file.addAction("Abrir &Archivo... (Ctrl+O)")
        act_open.triggered.connect(self.open_file_dialog)
        act_open_folder = menu_file.addAction("Abrir &Carpeta...")
        act_open_folder.triggered.connect(self.playlist_panel.add_folder_dialog)
        act_open_url = menu_file.addAction("&Descargar / Abrir URL (YouTube)... (Ctrl+U)")
        act_open_url.triggered.connect(self.open_stream_download_dialog)
        menu_file.addSeparator()
        act_snap = menu_file.addAction("Capturar &Fotograma (Ctrl+E)")
        act_snap.triggered.connect(self.take_snapshot)
        menu_file.addSeparator()
        act_exit = menu_file.addAction("&Salir (Alt+F4)")
        act_exit.triggered.connect(self.close)

        # Menú Reproducción
        menu_play = mb.addMenu("&Reproducción")
        menu_play.addAction("Reproducir / &Pausa (Espacio)").triggered.connect(self.toggle_play_pause)
        menu_play.addAction("&Detener (Retroceso)").triggered.connect(self.stop_playback)
        menu_play.addSeparator()
        menu_play.addAction("Avanzar 1 &Fotograma (.)").triggered.connect(lambda: self.step_frame(1))
        menu_play.addAction("Retroceder 1 F&otograma (,)").triggered.connect(lambda: self.step_frame(-1))
        menu_play.addSeparator()
        menu_play.addAction("Pista &Anterior (RePág)").triggered.connect(self.play_previous)
        menu_play.addAction("Pista &Siguiente (AvPág)").triggered.connect(self.play_next)
        menu_play.addSeparator()
        menu_play.addAction("Retroceder 5 segundos (Flecha Izq)").triggered.connect(lambda: self.seek_delta(-5000))
        menu_play.addAction("Avanzar 5 segundos (Flecha Der)").triggered.connect(lambda: self.seek_delta(5000))
        menu_play.addAction("Retroceder 30 segundos (Ctrl+Izq)").triggered.connect(lambda: self.seek_delta(-30000))
        menu_play.addAction("Avanzar 30 segundos (Ctrl+Der)").triggered.connect(lambda: self.seek_delta(30000))

        # Menú Vídeo
        menu_video = mb.addMenu("&Vídeo")
        menu_video.addAction("Pantalla &Completa (Enter / F)").triggered.connect(self.toggle_fullscreen)
        menu_aspect = menu_video.addMenu("&Relación de Aspecto")
        menu_aspect.addAction("Automático (1)").triggered.connect(lambda: self.set_aspect_ratio("Auto"))
        menu_aspect.addAction("16:9 Panorámico (2)").triggered.connect(lambda: self.set_aspect_ratio("16:9"))
        menu_aspect.addAction("4:3 Clásico con Pillarbox (3)").triggered.connect(lambda: self.set_aspect_ratio("4:3"))
        menu_aspect.addAction("21:9 Ultra-Panorámico (4)").triggered.connect(lambda: self.set_aspect_ratio("21:9"))
        menu_aspect.addAction("Expandir / Rellenar (5)").triggered.connect(lambda: self.set_aspect_ratio("Expandir"))

        # Menú Audio
        menu_audio = mb.addMenu("A&udio")
        menu_audio.addAction("Subir Volumen (Flecha Arriba)").triggered.connect(lambda: self.delta_volume(5))
        menu_audio.addAction("Bajar Volumen (Flecha Abajo)").triggered.connect(lambda: self.delta_volume(-5))
        menu_audio.addAction("&Silenciar / Activar (M)").triggered.connect(self.toggle_mute)
        menu_audio.addSeparator()
        menu_audio.addAction("&Centro de Control y Ecualizador (F7)").triggered.connect(self.toggle_control_center)
        menu_audio.addAction("Analizador de Espectro &FFT (F7)").triggered.connect(self.control_center_dialog.show_fft_tab)

        # Menú Subtítulos
        menu_sub = mb.addMenu("&Subtítulos")
        menu_sub.addAction("&Cargar Subtítulo Externo...").triggered.connect(self.playlist_panel.load_subtitle_dialog)
        menu_sub.addAction("&Generar Subtítulos Automáticamente...").triggered.connect(lambda: self.generate_auto_subtitles("auto", "small"))
        menu_sub.addAction("&Activar / Desactivar Subtítulos (S / Alt+S)").triggered.connect(lambda: self.toggle_subtitles(not self.subtitle_manager.is_enabled))
        menu_sub.addSeparator()
        menu_sub.addAction("Adelantar Subtítulos 100 ms").triggered.connect(lambda: self.adjust_subtitle_sync(100))
        menu_sub.addAction("Retrasar Subtítulos 100 ms").triggered.connect(lambda: self.adjust_subtitle_sync(-100))

        # Menú Herramientas
        menu_tools = mb.addMenu("&Herramientas")
        menu_tools.addAction("&Estudio de Compresión y Transcodificación... (Ctrl+K)").triggered.connect(self.open_compression_studio)
        menu_tools.addAction("&Descargar Vídeo / Audio de YouTube o Web... (Ctrl+U)").triggered.connect(self.open_stream_download_dialog)
        menu_tools.addAction("Control &Remoto Web (Móvil)...").triggered.connect(self.open_web_remote_dialog)
        menu_tools.addSeparator()
        menu_tools.addAction("&Panel Lateral de Pistas y Códecs (F8)").triggered.connect(self.toggle_playlist_panel)

        # Menú Ayuda
        menu_help = mb.addMenu("A&yuda")
        menu_help.addAction("&Atajos de Teclado (F1)").triggered.connect(self.show_shortcuts_help)
        menu_help.addAction("&Comprobar Actualizaciones y Componentes...").triggered.connect(self.show_update_checker)
        menu_help.addAction("&Acerca de SquirrelMedia").triggered.connect(self.show_about_dialog)

    def setup_shortcuts(self):
        """Asigna atajos globales para la aplicación con registro directo en el QMainWindow."""
        def _bind(name: str, key_seq, callback):
            act = QAction(name, self)
            act.setShortcut(key_seq)
            act.triggered.connect(callback)
            self.addAction(act)
            return act

        # 1. Reproducción y Cuadro a Cuadro
        _bind("PlayPause", QKeySequence(Qt.Key.Key_Space), self.toggle_play_pause)
        _bind("Stop", QKeySequence(Qt.Key.Key_Backspace), self.stop_playback)
        _bind("StepForwardDot", QKeySequence(Qt.Key.Key_Period), lambda: self.step_frame(1))
        _bind("StepForwardD", QKeySequence(Qt.Key.Key_D), lambda: self.step_frame(1))
        _bind("StepForwardShift", QKeySequence(Qt.Modifier.SHIFT | Qt.Key.Key_Right), lambda: self.step_frame(1))
        _bind("StepBackwardComma", QKeySequence(Qt.Key.Key_Comma), lambda: self.step_frame(-1))
        _bind("StepBackwardShift", QKeySequence(Qt.Modifier.SHIFT | Qt.Key.Key_Left), lambda: self.step_frame(-1))
        _bind("SeekHome", QKeySequence(Qt.Key.Key_Home), lambda: self.seek_position(0))

        # 2. Saltos de búsqueda temporal
        _bind("SeekBack5", QKeySequence(Qt.Key.Key_Left), lambda: self.seek_delta(-5000))
        _bind("SeekFwd5", QKeySequence(Qt.Key.Key_Right), lambda: self.seek_delta(5000))
        _bind("SeekBack30", QKeySequence(Qt.Modifier.CTRL | Qt.Key.Key_Left), lambda: self.seek_delta(-30000))
        _bind("SeekFwd30", QKeySequence(Qt.Modifier.CTRL | Qt.Key.Key_Right), lambda: self.seek_delta(30000))

        # 3. Pistas de lista de reproducción
        _bind("PrevTrack", QKeySequence(Qt.Key.Key_PageUp), self.play_previous)
        _bind("NextTrack", QKeySequence(Qt.Key.Key_PageDown), self.play_next)

        # 4. Audio y Volumen
        _bind("VolUp", QKeySequence(Qt.Key.Key_Up), lambda: self.delta_volume(5))
        _bind("VolDown", QKeySequence(Qt.Key.Key_Down), lambda: self.delta_volume(-5))
        _bind("Mute", QKeySequence(Qt.Key.Key_M), self.toggle_mute)

        # 5. Visualización y Relación de Aspecto
        _bind("FullscreenF", QKeySequence(Qt.Key.Key_F), self.toggle_fullscreen)
        _bind("FullscreenEnter", QKeySequence(Qt.Key.Key_Return), self.toggle_fullscreen)
        _bind("ExitFullscreenEsc", QKeySequence(Qt.Key.Key_Escape), lambda: (self.isFullScreen() and self.toggle_fullscreen()))
        _bind("AspectAuto", QKeySequence(Qt.Key.Key_1), lambda: self.set_aspect_ratio("Auto"))
        _bind("Aspect169", QKeySequence(Qt.Key.Key_2), lambda: self.set_aspect_ratio("16:9"))
        _bind("Aspect43", QKeySequence(Qt.Key.Key_3), lambda: self.set_aspect_ratio("4:3"))
        _bind("Aspect219", QKeySequence(Qt.Key.Key_4), lambda: self.set_aspect_ratio("21:9"))
        _bind("AspectExpand", QKeySequence(Qt.Key.Key_5), lambda: self.set_aspect_ratio("Expandir"))

        # 6. Velocidad de reproducción
        _bind("SpeedUp", QKeySequence(Qt.Key.Key_C), lambda: self.delta_speed(0.1))
        _bind("SpeedDown", QKeySequence(Qt.Key.Key_X), lambda: self.delta_speed(-0.1))
        _bind("SpeedReset", QKeySequence(Qt.Key.Key_Z), lambda: self.set_playback_speed(1.0))

        # 7. Diálogos y Paneles
        _bind("ControlCenter", QKeySequence(Qt.Key.Key_F7), self.toggle_control_center)
        _bind("PlaylistToggle", QKeySequence(Qt.Key.Key_F8), self.toggle_playlist_panel)
        _bind("CompressionStudio", QKeySequence(Qt.Modifier.CTRL | Qt.Key.Key_K), self.open_compression_studio)
        _bind("Snapshot", QKeySequence(Qt.Modifier.CTRL | Qt.Key.Key_E), self.take_snapshot)
        _bind("OpenFile", QKeySequence(Qt.Modifier.CTRL | Qt.Key.Key_O), self.open_file_dialog)
        _bind("OpenUrl", QKeySequence(Qt.Modifier.CTRL | Qt.Key.Key_U), self.open_stream_download_dialog)
        _bind("HelpShortcuts", QKeySequence(Qt.Key.Key_F1), self.show_shortcuts_help)
        _bind("SubToggleAlt", QKeySequence(Qt.Modifier.ALT | Qt.Key.Key_S), lambda: self.toggle_subtitles(not self.subtitle_manager.is_enabled))
        _bind("SubToggleS", QKeySequence(Qt.Key.Key_S), lambda: self.toggle_subtitles(not self.subtitle_manager.is_enabled))

        # 8. Bucle A-B
        _bind("AB_A", QKeySequence(Qt.Key.Key_BracketLeft), self.control_center_dialog.set_a)
        _bind("AB_B", QKeySequence(Qt.Key.Key_BracketRight), self.control_center_dialog.set_b)
        _bind("AB_Clear", QKeySequence(Qt.Key.Key_Backslash), self.control_center_dialog.clear_ab)

    def _load_initial_samples(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        sample_dir = os.path.join(os.path.dirname(base_dir), "assets", "sample_media")

        sample_vid = os.path.join(sample_dir, "muestra_video_esi.mp4")
        sample_aud = os.path.join(sample_dir, "muestra_audio.mp3")

        if os.path.exists(sample_vid):
            self.playlist_panel.add_media(sample_vid, title="[DEMO] Vídeo de Muestra (H.264 / AAC)")
        if os.path.exists(sample_aud):
            self.playlist_panel.add_media(sample_aud, title="[DEMO] Tono de Audio Sintético (MP3 192k)")

    def _start_background_update_check(self):
        """Comprueba actualizaciones en segundo plano al arrancar sin bloquear la interfaz."""
        self.startup_update_worker = StartupUpdateWorker(self)
        self.startup_update_worker.result_signal.connect(self._on_startup_update_result)
        self.startup_update_worker.start()

    def _on_startup_update_result(self, ok_net: bool, has_update: bool, latest_tag: str, msg: str):
        all_ok, _, _ = check_dependencies()
        libs_txt = "Librerías OK" if all_ok else "Revisar librerías"
        if has_update:
            self.status_bar.showMessage(f"SquirrelMedia · {msg} · {libs_txt}", 8000)
            QMessageBox.information(
                self,
                "Actualización disponible - SquirrelMedia",
                f"Hay una nueva versión de SquirrelMedia disponible en GitHub:\n\n"
                f"• Versión instalada: v{CURRENT_VERSION}\n"
                f"• Nueva versión: {latest_tag}\n\n"
                f"Puedes consultarla desde Ayuda → Comprobar Actualizaciones y Componentes."
            )
        elif ok_net:
            self.status_bar.showMessage(f"SquirrelMedia · {msg} · {libs_txt}", 6000)

    # --- Control de Reproducción ---
    def play_playlist_index(self, index: int):
        items = self.playlist_panel.playlist_items
        if 0 <= index < len(items):
            path = items[index]['path']
            title = items[index]['title']
            url = QUrl.fromLocalFile(path)

            # Limpiar subtítulos del vídeo anterior para no mostrar subtítulos que no corresponden
            self.subtitle_manager.clear()
            self.video_display.set_subtitle("")
            self.playlist_panel.lbl_current_sub.setText("Subtítulo: Ninguno cargado")

            self.player.setSource(url)
            self.player.play()
            self.control_center_dialog.load_media_for_fft(path)
            self.eq_engine.load_media(path)
            self.status_bar.showMessage(f"Reproduciendo: {title}")

            sub_candidate = find_matching_subtitle(path)
            if sub_candidate:
                # Carga silenciosa: si un subtítulo externo/web estuviera dañado, nunca bloquea el vídeo
                self.load_subtitle_file(sub_candidate, silent=True)

    def toggle_play_pause(self):
        if self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.player.pause()
            self.video_display.show_osd("Pausa")
            self.status_bar.showMessage("Pausado")
        else:
            if self.player.source().isEmpty() and self.playlist_panel.playlist_items:
                self.playlist_panel.play_index(0)
            else:
                self.player.play()
                self.video_display.show_osd("Reproduciendo")
                self.status_bar.showMessage("Reproduciendo")

    def stop_playback(self):
        self.eq_engine.stop_output()
        self.player.stop()
        self.video_display.show_osd("Detenido")
        self.video_display.set_subtitle("")
        self.status_bar.showMessage("Detenido")

    def play_next(self):
        next_idx = self.playlist_panel.get_next_index()
        if next_idx >= 0:
            self.playlist_panel.play_index(next_idx)

    def play_previous(self):
        prev_idx = self.playlist_panel.get_prev_index()
        if prev_idx >= 0:
            self.playlist_panel.play_index(prev_idx)

    def seek_delta(self, delta_ms: int):
        cur = self.player.position()
        dur = self.player.duration()
        new_pos = max(0, min(dur, cur + delta_ms))
        self.player.setPosition(new_pos)
        self.eq_engine.sync_position(new_pos, force=True)
        sign = "+" if delta_ms > 0 else ""
        self.video_display.show_osd(f"Saltar {sign}{delta_ms//1000}s ({self._format_ms(new_pos)})")

    def seek_position(self, pos_ms: int):
        self.player.setPosition(pos_ms)
        self.eq_engine.sync_position(pos_ms, force=True)

    def set_volume(self, vol: int):
        self.audio_output.setVolume(vol / 100.0)
        self.eq_engine.set_volume(vol / 100.0)
        self.controls_bar.update_volume_ui(vol, self._user_muted)
        self.video_display.show_osd(f"Volumen: {vol}%")

    def delta_volume(self, delta: int):
        cur_vol = int(round(self.audio_output.volume() * 100))
        new_vol = max(0, min(100, int(round((cur_vol + delta) / 5.0)) * 5))
        self.set_volume(new_vol)

    def toggle_mute(self):
        self._user_muted = not self._user_muted
        self.eq_engine.set_muted(self._user_muted)
        self._update_audio_routing()
        vol = int(self.audio_output.volume() * 100)
        self.controls_bar.update_volume_ui(vol, self._user_muted)
        self.video_display.show_osd("Silencio: ACTIVADO" if self._user_muted else f"Volumen: {vol}%")

    def set_playback_speed(self, rate: float):
        rate = max(0.25, min(4.0, rate))
        self.player.setPlaybackRate(rate)
        self.eq_engine.set_playback_rate(rate)
        self.controls_bar.combo_speed.blockSignals(True)
        self.controls_bar.combo_speed.setCurrentText(f"{rate:.2f}".rstrip('0').rstrip('.') + "x")
        self.controls_bar.combo_speed.blockSignals(False)
        self.video_display.show_osd(f"Velocidad: {rate:.2f}x")

    def delta_speed(self, delta: float):
        cur_rate = self.player.playbackRate()
        self.set_playback_speed(round(cur_rate + delta, 2))

    def set_aspect_ratio(self, mode: str):
        self.video_display.set_aspect_ratio(mode)
        self.controls_bar.combo_aspect.blockSignals(True)
        self.controls_bar.combo_aspect.setCurrentText(mode)
        self.controls_bar.combo_aspect.blockSignals(False)
        self.status_bar.showMessage(f"Relación de Aspecto fijada a: {mode}", 3000)

    def step_frame(self, direction: int = 1):
        """Avanza (+1) o retrocede (-1) exactamente un fotograma."""
        if self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.player.pause()

        # ~33 ms por fotograma estándar a ~30 fps
        frame_ms = 33
        cur_pos = self.player.position()
        dur = self.player.duration()
        new_pos = max(0, min(dur if dur > 0 else 99999999, cur_pos + direction * frame_ms))
        self.player.setPosition(new_pos)

        sign_str = "+1" if direction > 0 else "-1"
        self.video_display.show_osd(f"Fotograma {sign_str} ({self._format_ms(new_pos)})")
        self.status_bar.showMessage(f"Cuadro por cuadro: {sign_str} | Posición: {self._format_ms(new_pos)}", 3000)

    def toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
            self.menuBar().show()
            self.status_bar.show()
            self.video_display.show_osd("Modo Ventana")
        else:
            self.showFullScreen()
            self.menuBar().hide()
            self.status_bar.hide()
            self.video_display.show_osd("Pantalla Completa")

    def toggle_playlist_panel(self):
        self.playlist_panel.setVisible(not self.playlist_panel.isVisible())

    def toggle_control_center(self):
        if self.control_center_dialog.isVisible():
            self.control_center_dialog.hide()
        else:
            self.control_center_dialog.show()

    def open_compression_studio(self):
        cur_item = self.playlist_panel.get_current_item()
        cur_path = cur_item['path'] if cur_item else ""
        dlg = CompressionDialog(current_file=cur_path, parent=self)
        dlg.play_file_requested.connect(lambda p: (self.playlist_panel.add_media(p, play_now=True)))
        dlg.exec()

    def open_stream_download_dialog(self):
        dlg = StreamDownloadDialog(self)
        dlg.file_downloaded.connect(self._on_web_file_downloaded)
        dlg.stream_resolved.connect(self.play_stream_url)
        dlg.exec()

    def _on_web_file_downloaded(self, path: str, auto_gen_subs: bool, sub_notice: str):
        self.playlist_panel.add_media(path, play_now=True)
        if auto_gen_subs and not find_matching_subtitle(path):
            self.status_bar.showMessage(
                f"Reproduciendo {os.path.basename(path)} · Generando subtítulos automáticos...", 6000
            )
            self.generate_auto_subtitles("auto", "small")
        elif sub_notice:
            self.status_bar.showMessage(f"Reproduciendo: {os.path.basename(path)} · {sub_notice}", 6000)

    def _on_player_error(self, error, error_string: str):
        if error_string:
            self.status_bar.showMessage(f"Aviso de reproducción: {error_string}", 8000)

    def play_stream_url(self, stream_url: str, title: str):
        self.eq_engine.load_media("")
        self._update_audio_routing()
        self.player.setSource(QUrl(stream_url))
        self.player.play()
        self.status_bar.showMessage(f"Reproduciendo stream: {title}")

    def show_update_checker(self):
        dlg = UpdateCheckerDialog(self)
        dlg.exec()

    def open_web_remote_dialog(self):
        if self.web_remote is None:
            self.web_remote = WebRemoteServer(port=8080)
            self.web_remote.set_status_provider(self._get_remote_status)
            self.web_remote.signals.command_received.connect(self._handle_remote_command)
            self.web_remote.signals.volume_received.connect(self.set_volume)
            if not self.web_remote.start():
                QMessageBox.warning(self, "Control Remoto Web", "No se pudo iniciar el servidor en el puerto 8080.")
                self.web_remote = None
                return

        ip = self.web_remote.get_local_ip()
        url = f"http://{ip}:{self.web_remote.port}"
        box = QMessageBox(self)
        box.setWindowTitle("Control Remoto Web - SquirrelMedia")
        box.setText(
            f"<b>Servidor de Control Remoto activo</b><br><br>"
            f"Abre esta dirección desde tu móvil o navegador (en la misma red Wi-Fi):<br>"
            f"<a href='{url}' style='color:#4ade80;'>{url}</a>"
        )
        btn_open = box.addButton("Abrir en Navegador", QMessageBox.ButtonRole.ActionRole)
        box.addButton("Cerrar", QMessageBox.ButtonRole.AcceptRole)
        box.exec()
        if box.clickedButton() == btn_open:
            QDesktopServices.openUrl(QUrl(url))

    def _get_remote_status(self) -> dict:
        cur = self.playlist_panel.get_current_item()
        is_playing = (self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState)
        return {
            "title": cur["title"] if cur else "Sin reproducción activa",
            "state": "Reproduciendo" if is_playing else "Pausado / Detenido",
            "is_playing": is_playing,
            "position_ms": self.player.position(),
            "duration_ms": self.player.duration(),
            "volume": int(self.audio_output.volume() * 100),
        }

    def _handle_remote_command(self, cmd: str):
        if cmd == "playpause":
            self.toggle_play_pause()
        elif cmd == "stop":
            self.stop_playback()
        elif cmd == "prev":
            self.play_previous()
        elif cmd == "next":
            self.play_next()
        elif cmd == "seek_back":
            self.seek_delta(-10000)
        elif cmd == "seek_fwd":
            self.seek_delta(10000)
        elif cmd == "mute":
            self.toggle_mute()
        elif cmd == "fullscreen":
            self.toggle_fullscreen()
        elif cmd == "snapshot":
            self.take_snapshot()

    def take_snapshot(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        snaps_dir = os.path.join(os.path.dirname(base_dir), "capturas")
        path = self.video_display.capture_frame(snaps_dir)
        if path:
            self.status_bar.showMessage(f"Captura guardada en: {path}", 5000)

    # --- Callbacks del Player QtMultimedia ---
    def _update_audio_routing(self):
        """Enruta el audio por el ecualizador real (QAudioSink) cuando hay bandas activas,
        o por QMediaPlayer nativo cuando el ecualizador está plano (0 dB)."""
        is_playing = (self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState)
        if is_playing and self.eq_engine.is_active_output():
            self.audio_output.setMuted(True)
            self.eq_engine.set_volume(self.audio_output.volume())
            self.eq_engine.set_muted(self._user_muted)
            self.eq_engine.set_playback_rate(self.player.playbackRate())
            if not self.eq_engine.is_playing:
                self.eq_engine.start_output(self.player.position())
        else:
            self.eq_engine.stop_output()
            self.audio_output.setMuted(self._user_muted)

    def _on_player_position_changed(self, pos_ms: int):
        dur = self.player.duration()
        is_playing = (self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState)
        self.controls_bar.update_time(pos_ms, dur)
        self.control_center_dialog.update_player_pos(pos_ms, is_playing, self.player.playbackRate())
        if is_playing and self.eq_engine.is_playing:
            self.eq_engine.sync_position(pos_ms, force=False)

        if self.ab_start_ms >= 0 and self.ab_end_ms > self.ab_start_ms:
            if pos_ms >= self.ab_end_ms:
                self.player.setPosition(self.ab_start_ms)
                self.eq_engine.sync_position(self.ab_start_ms, force=True)

        if self.subtitle_manager.is_enabled:
            sub_text = self.subtitle_manager.get_text_at(pos_ms)
            self.video_display.set_subtitle(sub_text, self.subtitle_manager.font_size)
        else:
            self.video_display.set_subtitle("")

    def _on_player_duration_changed(self, dur_ms: int):
        self.controls_bar.update_time(self.player.position(), dur_ms)

    def _on_playback_state_changed(self, state: QMediaPlayer.PlaybackState):
        is_playing = (state == QMediaPlayer.PlaybackState.PlayingState)
        self.controls_bar.set_playing_state(is_playing)
        self.control_center_dialog.update_player_pos(self.player.position(), is_playing, self.player.playbackRate())
        self._update_audio_routing()

    def _on_media_status_changed(self, status: QMediaPlayer.MediaStatus):
        if status == QMediaPlayer.MediaStatus.EndOfMedia:
            self.play_next()

    # --- Subtítulos ---
    def _refresh_current_subtitle(self):
        if self.subtitle_manager.is_enabled:
            sub_text = self.subtitle_manager.get_text_at(self.player.position())
            self.video_display.set_subtitle(sub_text, self.subtitle_manager.font_size)
        else:
            self.video_display.set_subtitle("")

    def load_subtitle_file(self, path: str, silent: bool = False):
        if self.subtitle_manager.load_file(path):
            self.subtitle_manager.set_enabled(True)
            self.playlist_panel.chk_sub_enable.blockSignals(True)
            self.playlist_panel.chk_sub_enable.setChecked(True)
            self.playlist_panel.chk_sub_enable.blockSignals(False)
            self.controls_bar.set_subtitles_state(True)
            self.playlist_panel.lbl_current_sub.setText(
                f"Subtítulo: {os.path.basename(path)} ({len(self.subtitle_manager.items)} líneas)"
            )
            self.status_bar.showMessage(f"Subtítulos cargados: {os.path.basename(path)} ({len(self.subtitle_manager.items)} líneas)", 5000)
            self._refresh_current_subtitle()
        elif not silent:
            QMessageBox.warning(
                self, "Subtítulos",
                f"No se pudieron leer subtítulos válidos en:\n{path}"
            )

    def toggle_subtitles(self, enabled: bool):
        self.subtitle_manager.set_enabled(enabled)
        self.playlist_panel.chk_sub_enable.blockSignals(True)
        self.playlist_panel.chk_sub_enable.setChecked(enabled)
        self.playlist_panel.chk_sub_enable.blockSignals(False)
        self.controls_bar.set_subtitles_state(enabled)
        self.video_display.show_osd("Subtítulos: ACTIVADOS" if enabled else "Subtítulos: DESACTIVADOS")
        self._refresh_current_subtitle()

    def adjust_subtitle_sync(self, delta_ms: int):
        if delta_ms == -999999:
            self.subtitle_manager.offset_ms = 0
        else:
            self.subtitle_manager.adjust_sync(delta_ms)
        self.playlist_panel.set_sync_label(self.subtitle_manager.offset_ms)
        self._refresh_current_subtitle()

    def set_subtitle_font_size(self, size: int):
        self.subtitle_manager.set_font_size(size)
        self._refresh_current_subtitle()

    def generate_auto_subtitles(self, language: str = "auto", model_size: str = "small"):
        """Inicia la generación automática de subtítulos para el archivo actual en un hilo secundario."""
        if self.auto_sub_worker and self.auto_sub_worker.isRunning():
            self.status_bar.showMessage("Ya se están generando subtítulos...", 3000)
            return

        cur_item = self.playlist_panel.get_current_item()
        if not cur_item or not os.path.exists(cur_item.get("path", "")):
            QMessageBox.information(
                self, "Sin archivo activo",
                "Reproduce o selecciona primero un vídeo o audio local para generar subtítulos automáticos."
            )
            return

        media_path = cur_item["path"]
        self.playlist_panel.setVisible(True)
        self.playlist_panel.tabs.setCurrentIndex(2)
        self.playlist_panel.set_auto_sub_running(True)
        self.status_bar.showMessage(f"Generando subtítulos automáticos (modelo {model_size}) en segundo plano...")

        self.auto_sub_worker = AutoSubtitleWorker(media_path, language=language, model_size=model_size)
        self.auto_sub_worker.progress_signal.connect(self._on_auto_sub_progress)
        self.auto_sub_worker.finished_signal.connect(self._on_auto_sub_finished)
        self.auto_sub_worker.start()

    def _on_auto_sub_progress(self, pct: int, msg: str):
        self.playlist_panel.set_auto_sub_progress(pct, msg)
        if pct < 0:
            self.status_bar.showMessage(f"Subtítulos automáticos: {msg}")
        else:
            self.status_bar.showMessage(f"Subtítulos automáticos ({pct}%): {msg}")

    def cancel_auto_subtitles(self):
        if self.auto_sub_worker and self.auto_sub_worker.isRunning():
            self.auto_sub_worker.cancel()
            self.playlist_panel.btn_cancel_auto_sub.setEnabled(False)
            self.playlist_panel.lbl_auto_sub_status.setText("Cancelando generación...")
            self.status_bar.showMessage("Cancelando generación de subtítulos...")

    def _on_auto_sub_finished(self, success: bool, path_or_err: str):
        self.playlist_panel.set_auto_sub_running(False)
        if success:
            self.subtitle_manager.set_enabled(True)
            self.playlist_panel.chk_sub_enable.setChecked(True)
            self.load_subtitle_file(path_or_err)
            self.status_bar.showMessage(f"Subtítulos automáticos guardados y cargados: {os.path.basename(path_or_err)}", 6000)
        else:
            self.status_bar.showMessage(path_or_err, 5000)
            if "cancelada" not in path_or_err.lower():
                QMessageBox.warning(self, "Subtítulos Automáticos", path_or_err)

    # --- Ajustes F7 ---
    def _on_video_adjustments(self, data: dict):
        b = data.get('brightness', 0)
        c = data.get('contrast', 0)
        s = data.get('saturation', 0)
        h = data.get('hue', 0)
        self.video_display.set_video_adjustments(b, c, s, h)
        self.status_bar.showMessage(f"Filtro Vídeo -> Brillo: {b:+d} | Contraste: {c:+d} | Saturación: {s:+d} | Tono: {h}°")

    def _on_equalizer_changed(self, bands: list, preamp: int):
        self.eq_engine.set_bands(bands)
        self.control_center_dialog.set_fft_eq_bands(bands)
        self._update_audio_routing()
        active = any(b != 0 for b in bands)
        self.status_bar.showMessage("Ecualizador de 10 bandas activo en tiempo real." if active else "Ecualizador en modo Plano (0 dB).")

    def _on_ab_repeat_changed(self, start_ms: int, end_ms: int):
        self.ab_start_ms = start_ms
        self.ab_end_ms = end_ms

    # --- Drag and drop & Diálogos auxiliares ---
    def handle_dropped_file(self, path: str):
        ext = os.path.splitext(path)[1].lower()
        if ext in [".srt", ".vtt"]:
            self.load_subtitle_file(path)
        else:
            self.playlist_panel.add_media(path, play_now=True)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        for url in event.mimeData().urls():
            local_path = url.toLocalFile()
            if local_path:
                self.handle_dropped_file(local_path)

    def handle_video_action(self, action: str):
        if action == "stop":
            self.stop_playback()
        elif action == "step_fwd":
            self.step_frame(1)
        elif action == "step_back":
            self.step_frame(-1)
        elif action.startswith("aspect_"):
            mode = action.split("_", 1)[1]
            self.set_aspect_ratio(mode)
        elif action == "snapshot":
            self.take_snapshot()
        elif action == "control_center":
            self.toggle_control_center()
        elif action == "compression":
            self.open_compression_studio()
        elif action == "toggle_playlist":
            self.toggle_playlist_panel()
        elif action == "shortcuts_help":
            self.show_shortcuts_help()

    def open_file_dialog(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "Abrir Archivos Multimedia", "",
            "Archivos Multimedia (*.mp4 *.mkv *.avi *.mov *.wmv *.mp3 *.wav *.aac *.flac *.webm);;Todos los archivos (*.*)"
        )
        for i, f in enumerate(files):
            self.playlist_panel.add_media(f, play_now=(i == 0))

    def show_shortcuts_help(self):
        dlg = ShortcutsHelpDialog(self)
        dlg.exec()

    def show_about_dialog(self):
        logo_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "squirrelmedia_logo.png").replace("\\", "/")
        logo_html = f'<p align="center"><img src="{logo_path}" width="96" height="96"></p>' if os.path.exists(logo_path) else ""
        msg = (
            f"{logo_html}"
            "<h3>SquirrelMedia</h3>"
            "<p><b>Reproductor Multimedia de Escritorio</b></p>"
            "<hr>"
            "<p><b>Características del Sistema:</b></p>"
            "<ul>"
            "<li>Aplicación de escritorio nativa en Python y PyQt6.</li>"
            "<li>Visualización y decodificación acelerada por hardware de GPU.</li>"
            "<li>Generación automática de subtítulos y descarga de subtítulos web.</li>"
            "<li>Estudio de Compresión y Transcodificación con métricas de ahorro (%) y ratio.</li>"
            "<li>Centro de control F7 con ecualizador de 10 bandas, analizador de espectro FFT y filtros de vídeo.</li>"
            "</ul>"
        )
        QMessageBox.about(self, "Acerca de SquirrelMedia", msg)

    def closeEvent(self, event):
        if self.auto_sub_worker and self.auto_sub_worker.isRunning():
            self.auto_sub_worker.cancel()
            self.auto_sub_worker.wait(1500)
        if self.web_remote:
            self.web_remote.stop()
        self.eq_engine.stop_output()
        self.player.stop()
        super().closeEvent(event)

    def _format_ms(self, ms: int) -> str:
        s = ms // 1000
        m = s // 60
        s = s % 60
        h = m // 60
        m = m % 60
        return f"{h:02d}:{m:02d}:{s:02d}"
