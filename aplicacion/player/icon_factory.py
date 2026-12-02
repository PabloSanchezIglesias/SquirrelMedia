"""
Generador de iconos vectoriales dinámicos de alta definición para SquirrelMedia.
Sustituye completamente los emojis por gráficos vectoriales limpios y nítidos.
Paleta Ardilla: Crema (#fff7ed), Naranja Ardilla (#f97316), Verde Bosque (#22c55e) y Marrón Cálido (#d6b89c).
"""
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor, QPen, QBrush, QPainterPath, QPolygonF
from PyQt6.QtCore import Qt, QPointF, QRectF

def _create_base_pixmap(size: int = 24) -> tuple[QPixmap, QPainter]:
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    return pixmap, painter

def get_play_icon(color: str = "#ffffff", size: int = 24) -> QIcon:
    pixmap, painter = _create_base_pixmap(size)
    c = QColor(color)
    painter.setBrush(QBrush(c))
    painter.setPen(Qt.PenStyle.NoPen)

    # Triángulo de reproducción
    poly = QPolygonF([
        QPointF(size * 0.30, size * 0.22),
        QPointF(size * 0.78, size * 0.50),
        QPointF(size * 0.30, size * 0.78)
    ])
    painter.drawPolygon(poly)
    painter.end()
    return QIcon(pixmap)

def get_pause_icon(color: str = "#ffffff", size: int = 24) -> QIcon:
    pixmap, painter = _create_base_pixmap(size)
    c = QColor(color)
    painter.setBrush(QBrush(c))
    painter.setPen(Qt.PenStyle.NoPen)

    w = size * 0.16
    h = size * 0.55
    y = size * 0.225
    painter.drawRoundedRect(QRectF(size * 0.28, y, w, h), 1, 1)
    painter.drawRoundedRect(QRectF(size * 0.56, y, w, h), 1, 1)
    painter.end()
    return QIcon(pixmap)

def get_stop_icon(color: str = "#ffffff", size: int = 24) -> QIcon:
    pixmap, painter = _create_base_pixmap(size)
    c = QColor(color)
    painter.setBrush(QBrush(c))
    painter.setPen(Qt.PenStyle.NoPen)

    s = size * 0.48
    offset = (size - s) / 2
    painter.drawRoundedRect(QRectF(offset, offset, s, s), 2, 2)
    painter.end()
    return QIcon(pixmap)

def get_prev_icon(color: str = "#ffffff", size: int = 24) -> QIcon:
    pixmap, painter = _create_base_pixmap(size)
    c = QColor(color)
    painter.setBrush(QBrush(c))
    painter.setPen(Qt.PenStyle.NoPen)

    # Barra izquierda
    painter.drawRoundedRect(QRectF(size * 0.22, size * 0.25, size * 0.10, size * 0.50), 1, 1)
    # Triángulo izquierdo
    poly = QPolygonF([
        QPointF(size * 0.76, size * 0.25),
        QPointF(size * 0.36, size * 0.50),
        QPointF(size * 0.76, size * 0.75)
    ])
    painter.drawPolygon(poly)
    painter.end()
    return QIcon(pixmap)

def get_next_icon(color: str = "#ffffff", size: int = 24) -> QIcon:
    pixmap, painter = _create_base_pixmap(size)
    c = QColor(color)
    painter.setBrush(QBrush(c))
    painter.setPen(Qt.PenStyle.NoPen)

    # Triángulo derecho
    poly = QPolygonF([
        QPointF(size * 0.24, size * 0.25),
        QPointF(size * 0.64, size * 0.50),
        QPointF(size * 0.24, size * 0.75)
    ])
    painter.drawPolygon(poly)
    # Barra derecha
    painter.drawRoundedRect(QRectF(size * 0.68, size * 0.25, size * 0.10, size * 0.50), 1, 1)
    painter.end()
    return QIcon(pixmap)

def get_seek_back_icon(color: str = "#ffffff", size: int = 24) -> QIcon:
    pixmap, painter = _create_base_pixmap(size)
    c = QColor(color)
    painter.setBrush(QBrush(c))
    painter.setPen(Qt.PenStyle.NoPen)

    # Dos triángulos hacia la izquierda
    p1 = QPolygonF([
        QPointF(size * 0.50, size * 0.28),
        QPointF(size * 0.18, size * 0.50),
        QPointF(size * 0.50, size * 0.72)
    ])
    p2 = QPolygonF([
        QPointF(size * 0.82, size * 0.28),
        QPointF(size * 0.50, size * 0.50),
        QPointF(size * 0.82, size * 0.72)
    ])
    painter.drawPolygon(p1)
    painter.drawPolygon(p2)
    painter.end()
    return QIcon(pixmap)

def get_seek_fwd_icon(color: str = "#ffffff", size: int = 24) -> QIcon:
    pixmap, painter = _create_base_pixmap(size)
    c = QColor(color)
    painter.setBrush(QBrush(c))
    painter.setPen(Qt.PenStyle.NoPen)

    # Dos triángulos hacia la derecha
    p1 = QPolygonF([
        QPointF(size * 0.18, size * 0.28),
        QPointF(size * 0.50, size * 0.50),
        QPointF(size * 0.18, size * 0.72)
    ])
    p2 = QPolygonF([
        QPointF(size * 0.50, size * 0.28),
        QPointF(size * 0.82, size * 0.50),
        QPointF(size * 0.50, size * 0.72)
    ])
    painter.drawPolygon(p1)
    painter.drawPolygon(p2)
    painter.end()
    return QIcon(pixmap)

def get_volume_icon(is_muted: bool = False, color: str = "#ffffff", size: int = 24) -> QIcon:
    pixmap, painter = _create_base_pixmap(size)
    c = QColor(color)
    painter.setBrush(QBrush(c))
    painter.setPen(Qt.PenStyle.NoPen)

    # Cuerpo del altavoz
    poly = QPolygonF([
        QPointF(size * 0.18, size * 0.38),
        QPointF(size * 0.34, size * 0.38),
        QPointF(size * 0.52, size * 0.22),
        QPointF(size * 0.52, size * 0.78),
        QPointF(size * 0.34, size * 0.62),
        QPointF(size * 0.18, size * 0.62)
    ])
    painter.drawPolygon(poly)

    if is_muted:
        # Dibujar una 'X' roja o del color de acento
        pen = QPen(QColor("#f43f5e" if is_muted else color), 2.2)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawLine(int(size * 0.64), int(size * 0.36), int(size * 0.86), int(size * 0.64))
        painter.drawLine(int(size * 0.86), int(size * 0.36), int(size * 0.64), int(size * 0.64))
    else:
        # Ondas de sonido arqueadas
        pen = QPen(c, 1.8)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawArc(int(size * 0.44), int(size * 0.32), int(size * 0.28), int(size * 0.36), -55 * 16, 110 * 16)
        painter.drawArc(int(size * 0.46), int(size * 0.20), int(size * 0.42), int(size * 0.60), -55 * 16, 110 * 16)

    painter.end()
    return QIcon(pixmap)

def get_fullscreen_icon(color: str = "#ffffff", size: int = 24) -> QIcon:
    pixmap, painter = _create_base_pixmap(size)
    pen = QPen(QColor(color), 2.0)
    pen.setCapStyle(Qt.PenCapStyle.SquareCap)
    painter.setPen(pen)

    m = size * 0.22
    l = size * 0.20
    w = size - m

    # Esquina superior izquierda
    painter.drawLine(int(m), int(m), int(m + l), int(m))
    painter.drawLine(int(m), int(m), int(m), int(m + l))

    # Esquina superior derecha
    painter.drawLine(int(w), int(m), int(w - l), int(m))
    painter.drawLine(int(w), int(m), int(w), int(m + l))

    # Esquina inferior izquierda
    painter.drawLine(int(m), int(w), int(m + l), int(w))
    painter.drawLine(int(m), int(w), int(m), int(w - l))

    # Esquina inferior derecha
    painter.drawLine(int(w), int(w), int(w - l), int(w))
    painter.drawLine(int(w), int(w), int(w), int(w - l))

    painter.end()
    return QIcon(pixmap)

def get_camera_icon(color: str = "#ffffff", size: int = 24) -> QIcon:
    pixmap, painter = _create_base_pixmap(size)
    pen = QPen(QColor(color), 1.8)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    painter.setPen(pen)
    painter.setBrush(Qt.BrushStyle.NoBrush)

    # Cuerpo cámara
    painter.drawRoundedRect(QRectF(size * 0.16, size * 0.32, size * 0.68, size * 0.48), 3, 3)
    # Lente central
    painter.drawEllipse(QPointF(size * 0.50, size * 0.56), size * 0.14, size * 0.14)
    # Visor superior
    painter.drawRoundedRect(QRectF(size * 0.34, size * 0.22, size * 0.32, size * 0.12), 1, 1)

    painter.end()
    return QIcon(pixmap)

def get_equalizer_icon(color: str = "#ffffff", size: int = 24) -> QIcon:
    pixmap, painter = _create_base_pixmap(size)
    pen = QPen(QColor(color), 1.8)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    painter.setPen(pen)

    # 3 líneas verticales de ecualizador con puntos de control
    for idx, (x_ratio, y_ratio) in enumerate([(0.28, 0.40), (0.50, 0.65), (0.72, 0.35)]):
        x = size * x_ratio
        painter.drawLine(int(x), int(size * 0.22), int(x), int(size * 0.78))
        painter.setBrush(QBrush(QColor(color)))
        painter.drawRect(QRectF(x - size * 0.08, size * y_ratio - size * 0.06, size * 0.16, size * 0.12))

    painter.end()
    return QIcon(pixmap)

def get_compressor_icon(color: str = "#ffffff", size: int = 24) -> QIcon:
    pixmap, painter = _create_base_pixmap(size)
    pen = QPen(QColor(color), 2.0)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    painter.setPen(pen)

    # Dos flechas apuntándose mutuamente comprimiendo el centro
    # Flecha superior apuntando abajo
    painter.drawLine(int(size * 0.50), int(size * 0.16), int(size * 0.50), int(size * 0.38))
    painter.drawLine(int(size * 0.36), int(size * 0.28), int(size * 0.50), int(size * 0.38))
    painter.drawLine(int(size * 0.64), int(size * 0.28), int(size * 0.50), int(size * 0.38))

    # Flecha inferior apuntando arriba
    painter.drawLine(int(size * 0.50), int(size * 0.84), int(size * 0.50), int(size * 0.62))
    painter.drawLine(int(size * 0.36), int(size * 0.72), int(size * 0.50), int(size * 0.62))
    painter.drawLine(int(size * 0.64), int(size * 0.72), int(size * 0.50), int(size * 0.62))

    # Barra comprimida central
    painter.setBrush(QBrush(QColor("#4ade80")))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRoundedRect(QRectF(size * 0.20, size * 0.45, size * 0.60, size * 0.10), 1, 1)

    painter.end()
    return QIcon(pixmap)

def get_step_back_icon(color: str = "#fef3c7", size: int = 24) -> QIcon:
    pixmap, painter = _create_base_pixmap(size)
    # Marco de celuloide / fotograma
    pen = QPen(QColor("#fb923c"), 1.4)
    painter.setPen(pen)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawRoundedRect(QRectF(size * 0.12, size * 0.18, size * 0.76, size * 0.64), 2, 2)

    # Flecha interior apuntando a la izquierda
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QBrush(QColor(color)))
    poly = QPolygonF([
        QPointF(size * 0.62, size * 0.33),
        QPointF(size * 0.36, size * 0.50),
        QPointF(size * 0.62, size * 0.67)
    ])
    painter.drawPolygon(poly)
    painter.end()
    return QIcon(pixmap)

def get_step_fwd_icon(color: str = "#fef3c7", size: int = 24) -> QIcon:
    pixmap, painter = _create_base_pixmap(size)
    # Marco de celuloide / fotograma
    pen = QPen(QColor("#fb923c"), 1.4)
    painter.setPen(pen)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawRoundedRect(QRectF(size * 0.12, size * 0.18, size * 0.76, size * 0.64), 2, 2)

    # Flecha interior apuntando a la derecha
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QBrush(QColor(color)))
    poly = QPolygonF([
        QPointF(size * 0.38, size * 0.33),
        QPointF(size * 0.64, size * 0.50),
        QPointF(size * 0.38, size * 0.67)
    ])
    painter.drawPolygon(poly)
    painter.end()
    return QIcon(pixmap)

def get_sidebar_icon(color: str = "#ffffff", size: int = 24) -> QIcon:
    pixmap, painter = _create_base_pixmap(size)
    pen = QPen(QColor(color), 1.8)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    painter.setPen(pen)

    # Contorno de ventana con panel derecho resaltado
    painter.drawRoundedRect(QRectF(size * 0.18, size * 0.20, size * 0.64, size * 0.60), 2, 2)
    painter.drawLine(int(size * 0.58), int(size * 0.20), int(size * 0.58), int(size * 0.80))
    painter.end()
    return QIcon(pixmap)


def get_subtitles_icon(is_enabled: bool = True, color: str = "#4ade80", size: int = 24) -> QIcon:
    pixmap, painter = _create_base_pixmap(size)
    c = QColor(color if is_enabled else "#7c634f")
    pen = QPen(c, 1.8)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    painter.setPen(pen)
    painter.setBrush(Qt.BrushStyle.NoBrush)

    # Marco de subtítulos (estilo CC)
    painter.drawRoundedRect(QRectF(size * 0.14, size * 0.24, size * 0.72, size * 0.52), 2.5, 2.5)
    # Líneas de texto internas
    painter.drawLine(int(size * 0.26), int(size * 0.44), int(size * 0.74), int(size * 0.44))
    painter.drawLine(int(size * 0.26), int(size * 0.60), int(size * 0.58), int(size * 0.60))

    if not is_enabled:
        slash_pen = QPen(QColor("#f97316"), 2.0)
        slash_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(slash_pen)
        painter.drawLine(int(size * 0.18), int(size * 0.82), int(size * 0.82), int(size * 0.18))

    painter.end()
    return QIcon(pixmap)
