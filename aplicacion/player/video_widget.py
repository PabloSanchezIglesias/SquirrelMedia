"""
Widget de visualización de vídeo avanzado de SquirrelMedia con soporte para OSD (On-Screen Display),
renderizado de subtítulos con contorno de alto contraste, captura de fotogramas e interactividad.
Paleta Ardilla: naranjas vivos, marrones cálidos y verdes bosque.
"""
import math
import os
from typing import Optional
import numpy as np
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QMenu, QGraphicsView, QGraphicsScene, QGraphicsPixmapItem
from PyQt6.QtMultimedia import QVideoSink, QVideoFrame
from PyQt6.QtMultimediaWidgets import QGraphicsVideoItem
from PyQt6.QtGui import QPainter, QColor, QFont, QPen, QBrush, QAction, QPixmap, QImage
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QRectF, QPoint, QSizeF

class OverlayWidget(QWidget):
    """Capa transparente superpuesta sobre el vídeo para OSD y Subtítulos."""
    double_clicked = pyqtSignal()
    single_clicked = pyqtSignal()
    wheel_scrolled = pyqtSignal(int)
    middle_clicked = pyqtSignal()
    file_dropped = pyqtSignal(str)
    context_menu_requested = pyqtSignal(QPoint)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAcceptDrops(True)
        self.setMouseTracking(True)

        self.osd_text: str = ""
        self.osd_opacity: float = 0.0
        self.osd_timer = QTimer(self)
        self.osd_timer.setInterval(40) # ~25 fps fade
        self.osd_timer.timeout.connect(self._fade_osd)
        self.osd_display_ticks = 0

        self.subtitle_text: str = ""
        self.subtitle_font_size: int = 24
        self.subtitle_color: QColor = QColor(255, 255, 255)

        self._click_timer = QTimer(self)
        self._click_timer.setSingleShot(True)
        self._click_timer.setInterval(220)
        self._click_timer.timeout.connect(self._emit_single_click)

    def show_osd(self, text: str):
        self.osd_text = text
        self.osd_opacity = 1.0
        self.osd_display_ticks = 40  # ~1.6 segundos visible antes de atenuar
        if not self.osd_timer.isActive():
            self.osd_timer.start()
        self.update()

    def _fade_osd(self):
        if self.osd_display_ticks > 0:
            self.osd_display_ticks -= 1
        else:
            self.osd_opacity -= 0.08
            if self.osd_opacity <= 0.0:
                self.osd_opacity = 0.0
                self.osd_timer.stop()
        self.update()

    def set_subtitle(self, text: str, font_size: int = 24):
        if self.subtitle_text != text or self.subtitle_font_size != font_size:
            self.subtitle_text = text
            self.subtitle_font_size = font_size
            self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        # 1. Notificación OSD (Insignia en paleta SquirrelMedia)
        if self.osd_opacity > 0.0 and self.osd_text:
            painter.save()
            font = QFont("Segoe UI", 11, QFont.Weight.DemiBold)
            painter.setFont(font)
            fm = painter.fontMetrics()
            max_osd_w = max(120, self.width() - 48)
            elided = fm.elidedText(self.osd_text, Qt.TextElideMode.ElideRight, max_osd_w - 26)
            text_w = min(max_osd_w, fm.horizontalAdvance(elided) + 26)
            text_h = fm.height() + 14

            rect = QRectF(24, 24, text_w, text_h)
            bg_color = QColor(10, 10, 10, int(225 * self.osd_opacity))
            painter.setPen(QPen(QColor(249, 115, 22, int(235 * self.osd_opacity)), 1.4))
            painter.setBrush(QBrush(bg_color))
            painter.drawRoundedRect(rect, 4, 4)

            text_color = QColor(74, 222, 128, int(250 * self.osd_opacity))
            painter.setPen(text_color)
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, elided)
            painter.restore()

        # 2. Subtítulos (con ajuste automático de líneas largas)
        if self.subtitle_text:
            painter.save()
            font = QFont("Segoe UI", self.subtitle_font_size, QFont.Weight.Bold)
            painter.setFont(font)
            fm = painter.fontMetrics()

            max_allowed_w = max(200, self.width() - 80)
            wrapped_lines = []
            for raw_line in self.subtitle_text.split('\n'):
                words = raw_line.split()
                if not words:
                    continue
                cur = words[0]
                for w_word in words[1:]:
                    cand = cur + " " + w_word
                    if fm.horizontalAdvance(cand) <= max_allowed_w:
                        cur = cand
                    else:
                        wrapped_lines.append(cur)
                        cur = w_word
                wrapped_lines.append(cur)

            if wrapped_lines:
                total_h = len(wrapped_lines) * (fm.height() + 4)
                max_w = min(max_allowed_w + 28, max(fm.horizontalAdvance(line) for line in wrapped_lines) + 28)

                x = (self.width() - max_w) / 2
                y = max(20, self.height() - total_h - 45)

                sub_rect = QRectF(x, y, max_w, total_h + 10)
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QColor(8, 10, 12, 195))
                painter.drawRoundedRect(sub_rect, 4, 4)

                cur_y = y + 6
                for line in wrapped_lines:
                    line_rect = QRectF(x, cur_y, max_w, fm.height() + 4)

                    # Sombra/contorno negro
                    painter.setPen(QColor(0, 0, 0, 235))
                    for dx, dy in [(-1, -1), (-1, 1), (1, -1), (1, 1), (0, 1), (0, -1), (1, 0), (-1, 0)]:
                        r_offset = QRectF(line_rect.x() + dx, line_rect.y() + dy, line_rect.width(), line_rect.height())
                        painter.drawText(r_offset, Qt.AlignmentFlag.AlignCenter, line)

                    # Texto blanco nítido
                    painter.setPen(self.subtitle_color)
                    painter.drawText(line_rect, Qt.AlignmentFlag.AlignCenter, line)
                    cur_y += fm.height() + 4

            painter.restore()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if not self._click_timer.isActive():
                self._click_timer.start()
        elif event.button() == Qt.MouseButton.MiddleButton:
            self.middle_clicked.emit()
        elif event.button() == Qt.MouseButton.RightButton:
            self.context_menu_requested.emit(event.globalPosition().toPoint())

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._click_timer.stop()
            self.double_clicked.emit()

    def _emit_single_click(self):
        self.single_clicked.emit()

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        self.wheel_scrolled.emit(delta)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        for url in event.mimeData().urls():
            local_path = url.toLocalFile()
            if local_path and os.path.exists(local_path):
                self.file_dropped.emit(local_path)
                break


class VideoDisplayWidget(QWidget):
    """Widget contenedor que aloja QVideoWidget y la capa OverlayWidget con soporte de relación de aspecto precisa."""
    play_pause_toggle_requested = pyqtSignal()
    fullscreen_toggle_requested = pyqtSignal()
    volume_delta_requested = pyqtSignal(int)
    mute_toggle_requested = pyqtSignal()
    file_dropped = pyqtSignal(str)
    action_triggered = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background-color: #050505;")
        self.setMinimumSize(320, 240)
        self.current_aspect_mode = "Auto"

        # Parámetros de filtros de vídeo en tiempo real (F7)
        self.brightness: int = 0   # -100 a +100
        self.contrast: int = 0     # -100 a +100
        self.saturation: int = 0   # -100 a +100
        self.hue: int = 0          # -180 a +180 grados
        self._last_video_frame: Optional[QVideoFrame] = None
        self._last_raw_image: Optional[QImage] = None
        self._target_box = (0, 0, 320, 240)

        # Escena Qt6 con QGraphicsVideoItem (modo directo) + QGraphicsPixmapItem (modo filtros activos)
        self.scene = QGraphicsScene(self)
        self.scene.setBackgroundBrush(QBrush(QColor("#050505")))

        self.video_widget = QGraphicsVideoItem()
        self.video_widget.setAspectRatioMode(Qt.AspectRatioMode.KeepAspectRatio)
        self.scene.addItem(self.video_widget)

        self.filtered_item = QGraphicsPixmapItem()
        self.filtered_item.setVisible(False)
        self.scene.addItem(self.filtered_item)

        # QVideoSink intermedio para interceptar frames y aplicar brillo/contraste/saturación/tono en tiempo real
        self.video_sink = QVideoSink(self)
        self.video_sink.videoFrameChanged.connect(self._on_video_frame)

        self.graphics_view = QGraphicsView(self.scene, self)
        self.graphics_view.setStyleSheet("background-color: #050505; border: none;")
        self.graphics_view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.graphics_view.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.graphics_view.setInteractive(False)
        self.graphics_view.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        # Capa de superposición para OSD y subtítulos
        self.overlay = OverlayWidget(self)
        self.overlay.single_clicked.connect(self.play_pause_toggle_requested.emit)
        self.overlay.double_clicked.connect(self.fullscreen_toggle_requested.emit)
        self.overlay.wheel_scrolled.connect(self._handle_wheel)
        self.overlay.middle_clicked.connect(self.mute_toggle_requested.emit)
        self.overlay.file_dropped.connect(self.file_dropped.emit)
        self.overlay.context_menu_requested.connect(self._show_context_menu)

    def _has_active_filters(self) -> bool:
        return (self.brightness != 0 or self.contrast != 0 or self.saturation != 0 or self.hue != 0)

    def set_video_adjustments(self, brightness: int, contrast: int, saturation: int, hue: int):
        """Aplica filtros de brillo, contraste, saturación y tono en tiempo real (incluso en pausa)."""
        self.brightness = int(brightness)
        self.contrast = int(contrast)
        self.saturation = int(saturation)
        self.hue = int(hue)

        if not self._has_active_filters():
            self.filtered_item.setVisible(False)
            self.video_widget.setVisible(True)
            if self._last_video_frame is not None and self._last_video_frame.isValid():
                self.video_widget.videoSink().setVideoFrame(self._last_video_frame)
        else:
            if (self._last_raw_image is None or self._last_raw_image.isNull()) and self._last_video_frame is not None:
                img = self._last_video_frame.toImage()
                if not img.isNull():
                    self._last_raw_image = img
            if self._last_raw_image is not None and not self._last_raw_image.isNull():
                self._render_filtered_image(self._last_raw_image)

    def _on_video_frame(self, frame: QVideoFrame):
        if not frame.isValid():
            return

        self._last_video_frame = QVideoFrame(frame)
        if not self._has_active_filters():
            if self.filtered_item.isVisible():
                self.filtered_item.setVisible(False)
                self.video_widget.setVisible(True)
            self._last_raw_image = None
            self.video_widget.videoSink().setVideoFrame(frame)
        else:
            img = frame.toImage()
            if not img.isNull():
                self._last_raw_image = img
                self._render_filtered_image(img)

    def _apply_filters_to_image(self, img: QImage) -> QImage:
        """Procesamiento vectorizado ultrarrápido con NumPy (LUT 256 para brillo/contraste y matriz 3x3 única)."""
        work_img = img
        if work_img.width() > 720:
            work_img = work_img.scaledToWidth(720, Qt.TransformationMode.FastTransformation)
        rgb = work_img.convertToFormat(QImage.Format.Format_RGB888)
        w, h = rgb.width(), rgb.height()
        bpl = rgb.bytesPerLine()
        ptr = rgb.constBits()
        ptr.setsize(h * bpl)
        raw = np.frombuffer(ptr, dtype=np.uint8).reshape((h, bpl))
        arr_u8 = raw[:, :w * 3].reshape((h, w, 3))

        c_factor = 1.0 + (self.contrast / 100.0) * (1.5 if self.contrast > 0 else 0.75)
        b_shift = (self.brightness / 100.0) * 128.0

        # Ruta rápida (<2 ms) cuando solo se ajustan brillo y/o contraste mediante tabla LUT de 256 valores
        if self.saturation == 0 and self.hue == 0:
            idx = np.arange(256, dtype=np.float32)
            lut = np.clip((idx - 128.0) * c_factor + 128.0 + b_shift, 0, 255).astype(np.uint8)
            out = np.ascontiguousarray(lut[arr_u8])
        else:
            # Combinar contraste + saturación + tono en una única matriz 3x3
            m = np.eye(3, dtype=np.float32)
            if self.saturation != 0:
                s = 1.0 + (self.saturation / 100.0)
                sr = (1.0 - s) * 0.299
                sg = (1.0 - s) * 0.587
                sb = (1.0 - s) * 0.114
                m_sat = np.array([
                    [sr + s, sg, sb],
                    [sr, sg + s, sb],
                    [sr, sg, sb + s],
                ], dtype=np.float32)
                m = m_sat @ m
            if self.hue != 0:
                rad = math.radians(self.hue)
                cos_a = math.cos(rad)
                sin_a = math.sin(rad)
                k = 1.0 / 3.0
                sq = math.sqrt(k)
                m_hue = np.array([
                    [cos_a + (1.0 - cos_a) * k, k * (1.0 - cos_a) - sq * sin_a, k * (1.0 - cos_a) + sq * sin_a],
                    [k * (1.0 - cos_a) + sq * sin_a, cos_a + k * (1.0 - cos_a), k * (1.0 - cos_a) - sq * sin_a],
                    [k * (1.0 - cos_a) - sq * sin_a, k * (1.0 - cos_a) + sq * sin_a, cos_a + k * (1.0 - cos_a)],
                ], dtype=np.float32)
                m = m_hue @ m

            m = m * c_factor
            offset = 128.0 * (1.0 - c_factor) + b_shift
            arr_f = arr_u8.astype(np.float32) @ m.T
            if offset != 0.0:
                arr_f += offset
            out = np.ascontiguousarray(np.clip(arr_f, 0, 255).astype(np.uint8))

        qimg = QImage(out.data, w, h, w * 3, QImage.Format.Format_RGB888)
        return qimg.copy()

    def _render_filtered_image(self, img: QImage):
        filtered = self._apply_filters_to_image(img)
        box_x, box_y, box_w, box_h = self._target_box
        if box_w <= 0 or box_h <= 0:
            return

        if self.current_aspect_mode == "Auto":
            pix = QPixmap.fromImage(filtered).scaled(
                box_w, box_h,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.FastTransformation
            )
            px = box_x + (box_w - pix.width()) // 2
            py = box_y + (box_h - pix.height()) // 2
        else:
            pix = QPixmap.fromImage(filtered).scaled(
                box_w, box_h,
                Qt.AspectRatioMode.IgnoreAspectRatio,
                Qt.TransformationMode.FastTransformation
            )
            px, py = box_x, box_y

        self.filtered_item.setPixmap(pix)
        self.filtered_item.setPos(px, py)
        if not self.filtered_item.isVisible():
            self.video_widget.setVisible(False)
            self.filtered_item.setVisible(True)

    def update_geometry(self):
        """Calcula el encuadre exacto del vídeo según la relación de aspecto seleccionada."""
        w = self.width()
        h = self.height()
        if w <= 0 or h <= 0:
            return

        self.graphics_view.setGeometry(0, 0, w, h)
        self.scene.setSceneRect(0, 0, w, h)

        mode = self.current_aspect_mode

        if mode == "Expandir":
            self.video_widget.setAspectRatioMode(Qt.AspectRatioMode.IgnoreAspectRatio)
            box_x, box_y, box_w, box_h = 0, 0, w, h
        elif mode in ("4:3", "16:9", "21:9"):
            self.video_widget.setAspectRatioMode(Qt.AspectRatioMode.IgnoreAspectRatio)
            ratios = {"4:3": 4.0 / 3.0, "16:9": 16.0 / 9.0, "21:9": 21.0 / 9.0}
            r = ratios[mode]
            if (w / h) > r:
                box_h = h
                box_w = int(h * r)
                box_x = (w - box_w) // 2
                box_y = 0
            else:
                box_w = w
                box_h = int(w / r)
                box_x = 0
                box_y = (h - box_h) // 2
        else:  # "Auto"
            self.video_widget.setAspectRatioMode(Qt.AspectRatioMode.KeepAspectRatio)
            box_x, box_y, box_w, box_h = 0, 0, w, h

        self._target_box = (box_x, box_y, box_w, box_h)
        self.video_widget.setPos(box_x, box_y)
        self.video_widget.setSize(QSizeF(box_w, box_h))

        if self._has_active_filters() and self._last_raw_image is not None:
            self._render_filtered_image(self._last_raw_image)

        # La capa OSD y de subtítulos siempre cubre todo el visor por encima del vídeo
        self.overlay.setGeometry(0, 0, w, h)
        self.overlay.raise_()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update_geometry()

    def set_aspect_ratio(self, mode: str):
        self.current_aspect_mode = mode
        self.update_geometry()
        self.show_osd(f"Relación de Aspecto: {mode}")

    def show_osd(self, text: str):
        self.overlay.show_osd(text)

    def set_subtitle(self, text: str, font_size: int = 24):
        self.overlay.set_subtitle(text, font_size)

    def capture_frame(self, target_folder: str) -> Optional[str]:
        """Captura el fotograma actual mostrado en pantalla."""
        try:
            pixmap = self.graphics_view.grab()
            if pixmap.isNull():
                pixmap = self.grab()

            os.makedirs(target_folder, exist_ok=True)
            import datetime
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"Captura_SquirrelMedia_{ts}.png"
            full_path = os.path.join(target_folder, filename)
            pixmap.save(full_path, "PNG")
            self.show_osd(f"Captura guardada: {filename}")
            return full_path
        except Exception as e:
            self.show_osd(f"Error captura: {e}")
            return None

    def _handle_wheel(self, delta: int):
        step = 5 if delta > 0 else -5
        self.volume_delta_requested.emit(step)

    def _show_context_menu(self, global_pos: QPoint):
        menu = QMenu(self)

        act_playpause = menu.addAction("Reproducir / Pausa (Espacio)")
        act_playpause.triggered.connect(self.play_pause_toggle_requested.emit)

        act_stop = menu.addAction("Detener")
        act_stop.triggered.connect(lambda: self.action_triggered.emit("stop"))

        menu.addSeparator()

        act_step_fwd = menu.addAction("Avanzar 1 Fotograma (.)")
        act_step_fwd.triggered.connect(lambda: self.action_triggered.emit("step_fwd"))

        act_step_back = menu.addAction("Retroceder 1 Fotograma (,)")
        act_step_back.triggered.connect(lambda: self.action_triggered.emit("step_back"))

        menu.addSeparator()

        menu_aspect = menu.addMenu("Relación de Aspecto")
        menu_aspect.addAction("Automático (1)").triggered.connect(lambda: self.action_triggered.emit("aspect_Auto"))
        menu_aspect.addAction("16:9 Panorámico (2)").triggered.connect(lambda: self.action_triggered.emit("aspect_16:9"))
        menu_aspect.addAction("4:3 Clásico (3)").triggered.connect(lambda: self.action_triggered.emit("aspect_4:3"))
        menu_aspect.addAction("21:9 Ultra-Panorámico (4)").triggered.connect(lambda: self.action_triggered.emit("aspect_21:9"))
        menu_aspect.addAction("Expandir / Rellenar (5)").triggered.connect(lambda: self.action_triggered.emit("aspect_Expandir"))

        menu.addSeparator()

        act_fs = menu.addAction("Pantalla Completa (Enter / F)")
        act_fs.triggered.connect(self.fullscreen_toggle_requested.emit)

        act_snap = menu.addAction("Capturar Fotograma (Ctrl+E)")
        act_snap.triggered.connect(lambda: self.action_triggered.emit("snapshot"))

        menu.addSeparator()

        act_f7 = menu.addAction("Centro de Control / Ecualizador (F7)")
        act_f7.triggered.connect(lambda: self.action_triggered.emit("control_center"))

        act_comp = menu.addAction("Estudio de Compresión Multimedia...")
        act_comp.triggered.connect(lambda: self.action_triggered.emit("compression"))

        act_f8 = menu.addAction("Panel Lateral (F8)")
        act_f8.triggered.connect(lambda: self.action_triggered.emit("toggle_playlist"))

        menu.addSeparator()
        act_shortcuts = menu.addAction("Atajos de Teclado (F1)")
        act_shortcuts.triggered.connect(lambda: self.action_triggered.emit("shortcuts_help"))

        menu.exec(global_pos)
