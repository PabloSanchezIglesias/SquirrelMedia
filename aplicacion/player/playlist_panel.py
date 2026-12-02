"""
Panel lateral derecho retráctil (F8).
3 Pestañas especializadas de escritorio:
1. Cola de Reproducción (gestión de pistas, orden, repetición y aleatorio).
2. Metadatos y análisis de Códecs (inspección técnica de contenedores y flujos).
3. Subtítulos (carga de ficheros .srt/.vtt, desfase de sincronización +/- ms y tamaño tipográfico).
"""
import os
import subprocess
from typing import List, Dict, Any, Optional
import imageio_ffmpeg
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTabWidget, QListWidget, QListWidgetItem,
    QPushButton, QLabel, QFileDialog, QMessageBox, QCheckBox, QSlider, QTextEdit,
    QGroupBox, QGridLayout, QComboBox, QProgressBar
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap

class PlaylistPanel(QWidget):
    item_double_clicked = pyqtSignal(int)          # índice del elemento
    subtitle_loaded = pyqtSignal(str)             # ruta del srt
    subtitle_toggled = pyqtSignal(bool)
    subtitle_sync_adjusted = pyqtSignal(int)      # delta ms
    subtitle_font_changed = pyqtSignal(int)       # font size
    auto_subtitle_requested = pyqtSignal(str, str)  # (código de idioma, tamaño de modelo)
    auto_subtitle_cancel_requested = pyqtSignal()
    osd_requested = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("PlaylistPanel")
        self.setFixedWidth(340)
        self.setStyleSheet("#PlaylistPanel { background-color: #0e0e0e; border-left: 1px solid #7c4a26; }")

        self.playlist_items: List[Dict[str, Any]] = []
        self.current_index: int = -1
        self.repeat_mode: str = "none" # "none", "all", "one"
        self.is_shuffle: bool = False

        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(6)

        # Barra de cabecera del panel con logo de SquirrelMedia
        title_box = QHBoxLayout()
        title_box.setContentsMargins(2, 2, 2, 2)
        title_box.setSpacing(8)
        logo_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "squirrelmedia_logo.png")
        if os.path.exists(logo_path):
            logo_lbl = QLabel()
            logo_lbl.setStyleSheet("border: none; background: transparent;")
            logo_lbl.setPixmap(QPixmap(logo_path).scaled(22, 22, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            logo_lbl.setFixedSize(22, 22)
            title_box.addWidget(logo_lbl)
        title_lbl = QLabel("SQUIRRELMEDIA")
        title_lbl.setStyleSheet("border: none; background: transparent; font-weight: 700; color: #4ade80; font-size: 11px; letter-spacing: 1.4px; padding-left: 2px;")
        title_box.addWidget(title_lbl)
        title_box.addStretch()

        close_btn = QPushButton("✕")
        close_btn.setFixedSize(24, 24)
        close_btn.setStyleSheet(
            "QPushButton { padding: 0px; border: 1px solid #7c4a26; color: #f5f5f5; "
            "background-color: #161616; font-weight: bold; border-radius: 3px; }"
            "QPushButton:hover { border-color: #f97316; color: #fb923c; }"
        )
        close_btn.clicked.connect(self.hide)
        title_box.addWidget(close_btn)
        main_layout.addLayout(title_box)

        # Pestañas de escritorio
        self.tabs = QTabWidget()
        self.tabs.addTab(self._create_playlist_tab(), "Cola")
        self.tabs.addTab(self._create_metadata_tab(), "Códecs")
        self.tabs.addTab(self._create_subtitles_tab(), "Subtítulos")
        main_layout.addWidget(self.tabs)

    def _create_playlist_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(4, 6, 4, 4)

        # Lista de pistas
        self.list_widget = QListWidget()
        self.list_widget.itemDoubleClicked.connect(self._on_item_double_clicked)
        layout.addWidget(self.list_widget)

        # Fila de modos (Repetir / Aleatorio)
        modes_box = QHBoxLayout()
        self.btn_repeat = QPushButton("Repetir: Off")
        self.btn_repeat.clicked.connect(self._cycle_repeat_mode)
        modes_box.addWidget(self.btn_repeat)

        self.btn_shuffle = QPushButton("Aleatorio: Off")
        self.btn_shuffle.clicked.connect(self._toggle_shuffle)
        modes_box.addWidget(self.btn_shuffle)
        layout.addLayout(modes_box)

        # Botones de gestión de pistas
        btn_grid = QGridLayout()
        btn_add_file = QPushButton("+ Archivo(s)")
        btn_add_file.clicked.connect(self.add_files_dialog)
        btn_grid.addWidget(btn_add_file, 0, 0)

        btn_add_folder = QPushButton("+ Carpeta")
        btn_add_folder.clicked.connect(self.add_folder_dialog)
        btn_grid.addWidget(btn_add_folder, 0, 1)

        btn_remove = QPushButton("Eliminar")
        btn_remove.clicked.connect(self.remove_selected)
        btn_grid.addWidget(btn_remove, 1, 0)

        btn_clear = QPushButton("Limpiar Todo")
        btn_clear.clicked.connect(self.clear_playlist)
        btn_grid.addWidget(btn_clear, 1, 1)

        layout.addLayout(btn_grid)
        return widget

    def _create_metadata_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(4, 6, 4, 4)

        lbl = QLabel("Inspección de Flujos y Parámetros Técnicos")
        lbl.setStyleSheet("color: #fb923c; font-weight: 600;")
        layout.addWidget(lbl)

        self.txt_metadata = QTextEdit()
        self.txt_metadata.setReadOnly(True)
        self.txt_metadata.setPlaceholderText("Reproduce un archivo multimedia para ver códecs, resolución, bitrate y muestras de audio...")
        layout.addWidget(self.txt_metadata)

        btn_refresh = QPushButton("Reinspeccionar Medio")
        btn_refresh.clicked.connect(self.refresh_current_metadata)
        layout.addWidget(btn_refresh)
        return widget

    def _create_subtitles_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(4, 6, 4, 4)

        self.chk_sub_enable = QCheckBox("Activar visualización de subtítulos")
        self.chk_sub_enable.setChecked(True)
        self.chk_sub_enable.toggled.connect(self.subtitle_toggled.emit)
        layout.addWidget(self.chk_sub_enable)

        btn_load_sub = QPushButton("Cargar Subtítulo Externo (.srt, .vtt)")
        btn_load_sub.clicked.connect(self.load_subtitle_dialog)
        layout.addWidget(btn_load_sub)

        self.lbl_current_sub = QLabel("Subtítulo: Ninguno cargado")
        self.lbl_current_sub.setWordWrap(True)
        self.lbl_current_sub.setStyleSheet("color: #d6b89c; font-size: 11px; padding: 4px 0;")
        layout.addWidget(self.lbl_current_sub)

        # Generación automática de subtítulos bajo demanda
        auto_grp = QGroupBox("Generación Automática de Subtítulos")
        auto_layout = QVBoxLayout(auto_grp)
        auto_layout.setSpacing(6)

        lang_row = QHBoxLayout()
        lang_row.addWidget(QLabel("Idioma:"))
        self.combo_sub_lang = QComboBox()
        self.combo_sub_lang.addItems([
            "Auto-detectar",
            "Español (es)",
            "Inglés (en)",
            "Francés (fr)",
            "Alemán (de)"
        ])
        lang_row.addWidget(self.combo_sub_lang, 1)
        auto_layout.addLayout(lang_row)

        model_row = QHBoxLayout()
        model_row.addWidget(QLabel("Calidad:"))
        self.combo_sub_model = QComboBox()
        self.combo_sub_model.addItems([
            "Alta precisión (small)",
            "Equilibrado (base)",
            "Rápido (tiny)",
            "Máxima precisión (medium)"
        ])
        self.combo_sub_model.setToolTip("small ofrece muy buena precisión en español; base/tiny son más rápidos")
        model_row.addWidget(self.combo_sub_model, 1)
        auto_layout.addLayout(model_row)

        btn_auto_row = QHBoxLayout()
        self.btn_auto_sub = QPushButton("Generar Subtítulos Automáticos")
        self.btn_auto_sub.setProperty("class", "green-btn")
        self.btn_auto_sub.setToolTip("Transcribe automáticamente el audio del vídeo actual y carga los subtítulos")
        self.btn_auto_sub.clicked.connect(self._emit_auto_sub_request)
        btn_auto_row.addWidget(self.btn_auto_sub, 1)

        self.btn_cancel_auto_sub = QPushButton("Cancelar")
        self.btn_cancel_auto_sub.setVisible(False)
        self.btn_cancel_auto_sub.clicked.connect(self.auto_subtitle_cancel_requested.emit)
        btn_auto_row.addWidget(self.btn_cancel_auto_sub)
        auto_layout.addLayout(btn_auto_row)

        self.progress_auto_sub = QProgressBar()
        self.progress_auto_sub.setRange(0, 100)
        self.progress_auto_sub.setValue(0)
        self.progress_auto_sub.setVisible(False)
        auto_layout.addWidget(self.progress_auto_sub)

        self.lbl_auto_sub_status = QLabel("")
        self.lbl_auto_sub_status.setWordWrap(True)
        self.lbl_auto_sub_status.setStyleSheet("color: #4ade80; font-size: 11px;")
        self.lbl_auto_sub_status.setVisible(False)
        auto_layout.addWidget(self.lbl_auto_sub_status)
        layout.addWidget(auto_grp)

        # Ajuste de sincronización (cuadrícula 2x2 para que los textos nunca se corten)
        sync_grp = QGroupBox("Sincronización Fina (+/- ms)")
        sync_layout = QVBoxLayout(sync_grp)

        self.lbl_sync_val = QLabel("Desfase actual: 0 ms")
        self.lbl_sync_val.setStyleSheet("font-family: monospace; color: #4ade80; font-weight: bold;")
        sync_layout.addWidget(self.lbl_sync_val)

        sync_grid = QGridLayout()
        sync_grid.setSpacing(6)
        btn_m500 = QPushButton("-500 ms")
        btn_m500.clicked.connect(lambda: self._adjust_sub_sync(-500))
        sync_grid.addWidget(btn_m500, 0, 0)

        btn_m100 = QPushButton("-100 ms")
        btn_m100.clicked.connect(lambda: self._adjust_sub_sync(-100))
        sync_grid.addWidget(btn_m100, 0, 1)

        btn_p100 = QPushButton("+100 ms")
        btn_p100.clicked.connect(lambda: self._adjust_sub_sync(100))
        sync_grid.addWidget(btn_p100, 1, 0)

        btn_p500 = QPushButton("+500 ms")
        btn_p500.clicked.connect(lambda: self._adjust_sub_sync(500))
        sync_grid.addWidget(btn_p500, 1, 1)
        sync_layout.addLayout(sync_grid)

        btn_reset_sync = QPushButton("Restablecer Desfase a 0 ms")
        btn_reset_sync.clicked.connect(lambda: self._adjust_sub_sync(0, reset=True))
        sync_layout.addWidget(btn_reset_sync)
        layout.addWidget(sync_grp)

        # Tamaño de fuente
        font_grp = QGroupBox("Tamaño de Fuente del Subtítulo")
        font_layout = QHBoxLayout(font_grp)
        self.slider_sub_font = QSlider(Qt.Orientation.Horizontal)
        self.slider_sub_font.setRange(14, 48)
        self.slider_sub_font.setValue(24)
        self.lbl_font_size = QLabel("24 px")
        self.slider_sub_font.valueChanged.connect(lambda v: (self.lbl_font_size.setText(f"{v} px"), self.subtitle_font_changed.emit(v)))
        font_layout.addWidget(self.slider_sub_font)
        font_layout.addWidget(self.lbl_font_size)
        layout.addWidget(font_grp)

        layout.addStretch()
        return widget

    # --- Operaciones de la lista ---
    def add_media(self, file_path: str, title: str = "", play_now: bool = False):
        if not title:
            title = os.path.basename(file_path)

        ext = os.path.splitext(file_path)[1].upper().replace(".", "")
        item_data = {
            'path': file_path,
            'title': title,
            'format': ext
        }
        self.playlist_items.append(item_data)
        item_widget = QListWidgetItem(f"[{ext}] {title}")
        self.list_widget.addItem(item_widget)

        if play_now or len(self.playlist_items) == 1:
            self.play_index(len(self.playlist_items) - 1)

    def add_files_dialog(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "Añadir Archivos Multimedia", "",
            "Archivos Multimedia (*.mp4 *.mkv *.avi *.mov *.wmv *.mp3 *.wav *.aac *.flac *.webm);;Todos los archivos (*.*)"
        )
        for f in files:
            self.add_media(f)

    def add_folder_dialog(self):
        folder = QFileDialog.getExistingDirectory(self, "Seleccionar Carpeta Multimedia")
        if folder:
            valid_exts = {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".mp3", ".wav", ".aac", ".flac", ".webm"}
            for root, _, files in os.walk(folder):
                for f in sorted(files):
                    if os.path.splitext(f)[1].lower() in valid_exts:
                        self.add_media(os.path.join(root, f))

    def remove_selected(self):
        row = self.list_widget.currentRow()
        if 0 <= row < len(self.playlist_items):
            self.playlist_items.pop(row)
            self.list_widget.takeItem(row)
            if self.current_index == row:
                self.current_index = -1

    def clear_playlist(self):
        self.playlist_items.clear()
        self.list_widget.clear()
        self.current_index = -1

    def _cycle_repeat_mode(self):
        if self.repeat_mode == "none":
            self.repeat_mode = "all"
            self.btn_repeat.setText("Repetir: Todo")
            self.osd_requested.emit("Modo Repetición: Toda la Lista")
        elif self.repeat_mode == "all":
            self.repeat_mode = "one"
            self.btn_repeat.setText("Repetir: Pista")
            self.osd_requested.emit("Modo Repetición: Pista Actual")
        else:
            self.repeat_mode = "none"
            self.btn_repeat.setText("Repetir: Off")
            self.osd_requested.emit("Modo Repetición: Desactivado")

    def _toggle_shuffle(self):
        self.is_shuffle = not self.is_shuffle
        self.btn_shuffle.setText("Aleatorio: On" if self.is_shuffle else "Aleatorio: Off")
        self.osd_requested.emit("Modo Aleatorio: Activado" if self.is_shuffle else "Modo Aleatorio: Desactivado")

    def _on_item_double_clicked(self, item: QListWidgetItem):
        row = self.list_widget.row(item)
        self.play_index(row)

    def play_index(self, index: int):
        if 0 <= index < len(self.playlist_items):
            self.current_index = index
            self.list_widget.setCurrentRow(index)
            self.item_double_clicked.emit(index)
            self.inspect_file(self.playlist_items[index]['path'])

    def get_current_item(self) -> Optional[Dict[str, Any]]:
        if 0 <= self.current_index < len(self.playlist_items):
            return self.playlist_items[self.current_index]
        return None

    def get_next_index(self) -> int:
        if not self.playlist_items:
            return -1
        if self.repeat_mode == "one":
            return self.current_index

        if self.is_shuffle:
            import random
            if len(self.playlist_items) > 1:
                choices = [i for i in range(len(self.playlist_items)) if i != self.current_index]
                return random.choice(choices)
            return 0

        next_idx = self.current_index + 1
        if next_idx >= len(self.playlist_items):
            return 0 if self.repeat_mode == "all" else -1
        return next_idx

    def get_prev_index(self) -> int:
        if not self.playlist_items:
            return -1
        prev_idx = self.current_index - 1
        if prev_idx < 0:
            return len(self.playlist_items) - 1 if self.repeat_mode == "all" else 0
        return prev_idx

    # --- Metadatos y códecs ---
    def inspect_file(self, path: str):
        if not os.path.exists(path):
            self.txt_metadata.setPlainText(f"Archivo o medio:\n{path}")
            return

        try:
            ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
            cmd = [ffmpeg_exe, '-i', path]
            p = subprocess.Popen(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                universal_newlines=True, encoding='utf-8', errors='replace',
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            )
            _, err = p.communicate()

            size_mb = os.path.getsize(path) / (1024 * 1024)
            info_str = (
                f"=== METADATOS TÉCNICOS DEL CONTENEDOR ===\n"
                f"• Nombre: {os.path.basename(path)}\n"
                f"• Tamaño en disco: {size_mb:.2f} MB\n"
                f"• Ubicación: {path}\n\n"
                f"=== ANÁLISIS DE FLUJOS MULTIMEDIA (FFMPEG) ===\n"
                f"{err.strip()}"
            )
            self.txt_metadata.setPlainText(info_str)
        except Exception as e:
            self.txt_metadata.setPlainText(f"Error inspeccionando archivo: {e}")

    def refresh_current_metadata(self):
        item = self.get_current_item()
        if item:
            self.inspect_file(item['path'])

    # --- Subtítulos ---
    def load_subtitle_dialog(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Cargar Archivo de Subtítulos", "",
            "Archivos de Subtítulos (*.srt *.vtt);;Todos los archivos (*.*)"
        )
        if path:
            self.lbl_current_sub.setText(f"Subtítulo: {os.path.basename(path)}")
            self.subtitle_loaded.emit(path)

    def _adjust_sub_sync(self, delta: int, reset: bool = False):
        if reset:
            self.lbl_sync_val.setText("Desfase actual: 0 ms")
            self.subtitle_sync_adjusted.emit(-999999)
            self.osd_requested.emit("Sincronización subtítulos: 0 ms")
        else:
            self.subtitle_sync_adjusted.emit(delta)

    def set_sync_label(self, total_offset_ms: int):
        self.lbl_sync_val.setText(f"Desfase actual: {total_offset_ms:+d} ms")
        self.osd_requested.emit(f"Subtítulos: {total_offset_ms:+d} ms")

    def _emit_auto_sub_request(self):
        lang_map = {
            "Auto-detectar": "auto",
            "Español (es)": "es",
            "Inglés (en)": "en",
            "Francés (fr)": "fr",
            "Alemán (de)": "de",
        }
        model_map = {
            "Alta precisión (small)": "small",
            "Equilibrado (base)": "base",
            "Rápido (tiny)": "tiny",
            "Máxima precisión (medium)": "medium",
        }
        code = lang_map.get(self.combo_sub_lang.currentText(), "auto")
        model_size = model_map.get(self.combo_sub_model.currentText(), "small")
        self.auto_subtitle_requested.emit(code, model_size)

    def set_auto_sub_running(self, running: bool):
        self.btn_auto_sub.setEnabled(not running)
        self.combo_sub_lang.setEnabled(not running)
        self.combo_sub_model.setEnabled(not running)
        self.btn_cancel_auto_sub.setVisible(running)
        self.btn_cancel_auto_sub.setEnabled(running)
        self.btn_auto_sub.setText("Generando..." if running else "Generar Subtítulos Automáticos")
        self.progress_auto_sub.setVisible(running)
        self.lbl_auto_sub_status.setVisible(running)
        if running:
            self.progress_auto_sub.setRange(0, 100)
            self.progress_auto_sub.setValue(0)
            self.lbl_auto_sub_status.setText("Preparando extracción de audio...")

    def set_auto_sub_progress(self, pct: int, msg: str):
        self.progress_auto_sub.setVisible(True)
        self.lbl_auto_sub_status.setVisible(True)
        if pct < 0:
            self.progress_auto_sub.setRange(0, 0)  # Barra animada mientras carga/descarga modelo
        else:
            if self.progress_auto_sub.maximum() == 0:
                self.progress_auto_sub.setRange(0, 100)
            self.progress_auto_sub.setValue(pct)
        self.lbl_auto_sub_status.setText(msg)
