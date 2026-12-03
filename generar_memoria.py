"""
Script generador de la Memoria Oficial del Proyecto de Multimedia en formato PDF.
Cumple estrictamente con las directrices de la Escuela Superior de Informática (UCLM):
- Extensión máxima: EXACTAMENTE 12 páginas (calibración precisa página por página).
- Estructura obligatoria de 7 apartados.
- Aplicación: SquirrelMedia (Paleta Ardilla: naranjas vivos, marrones cálidos y verdes bosque).
- Redacción clara y accesible combinada con el rigor técnico de la asignatura.
"""

import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable
)
from reportlab.pdfgen import canvas


class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        if self._pageNumber == 1:
            return

        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#5c3d28"))

        # Encabezado superior
        self.drawString(2.0 * cm, 28.2 * cm, "UCLM · Escuela Superior de Informática de Ciudad Real | Multimedia 2026-27")
        self.drawRightString(19.0 * cm, 28.2 * cm, "SquirrelMedia · Reproductor Multimedia")
        self.setStrokeColor(colors.HexColor("#d6b89c"))
        self.setLineWidth(0.5)
        self.line(2.0 * cm, 28.0 * cm, 19.0 * cm, 28.0 * cm)

        # Pie de página inferior
        self.line(2.0 * cm, 1.6 * cm, 19.0 * cm, 1.6 * cm)
        self.drawString(2.0 * cm, 1.2 * cm, "Memoria de Proyecto de Prácticas: SquirrelMedia (Reproductor de Contenido Audiovisual)")
        self.drawRightString(19.0 * cm, 1.2 * cm, f"Página {self._pageNumber} de {page_count}")

        self.restoreState()


def generar_pdf(ruta_salida: str):
    doc = SimpleDocTemplate(
        ruta_salida,
        pagesize=A4,
        leftMargin=2.0 * cm,
        rightMargin=2.0 * cm,
        topMargin=2.0 * cm,
        bottomMargin=2.0 * cm
    )

    styles = getSampleStyleSheet()

    # Paleta institucional UCLM + acentos SquirrelMedia (naranja ardilla, marrón cálido y verde bosque)
    c_uclm = colors.HexColor("#7a1315")      # Granate UCLM
    c_orange = colors.HexColor("#ea580c")    # Naranja Ardilla vivo
    c_green = colors.HexColor("#15803d")     # Verde Bosque
    c_dark = colors.HexColor("#261b13")      # Marrón oscuro para subtítulos
    c_body = colors.HexColor("#332419")      # Texto cuerpo cálido y nítido
    c_light_bg = colors.HexColor("#fff7ed")  # Crema muy suave para filas alternas

    style_cover_title = ParagraphStyle(
        'CoverTitle', parent=styles['Normal'], fontName='Helvetica-Bold',
        fontSize=23, leading=28, textColor=c_uclm, alignment=1, spaceAfter=12
    )
    style_cover_subtitle = ParagraphStyle(
        'CoverSubtitle', parent=styles['Normal'], fontName='Helvetica',
        fontSize=12, leading=16, textColor=c_dark, alignment=1, spaceAfter=20
    )
    style_h1 = ParagraphStyle(
        'Heading1_Custom', parent=styles['Normal'], fontName='Helvetica-Bold',
        fontSize=13, leading=16, textColor=c_uclm, spaceBefore=10, spaceAfter=4, keepWithNext=True
    )
    style_h2 = ParagraphStyle(
        'Heading2_Custom', parent=styles['Normal'], fontName='Helvetica-Bold',
        fontSize=10.5, leading=14, textColor=c_orange, spaceBefore=7, spaceAfter=3, keepWithNext=True
    )
    style_h3 = ParagraphStyle(
        'Heading3_Custom', parent=styles['Normal'], fontName='Helvetica-Bold',
        fontSize=9, leading=12, textColor=c_green, spaceBefore=5, spaceAfter=2, keepWithNext=True
    )
    style_body = ParagraphStyle(
        'Body_Custom', parent=styles['Normal'], fontName='Helvetica',
        fontSize=8.5, leading=11.8, textColor=c_body, spaceAfter=4.5, alignment=4
    )
    style_code = ParagraphStyle(
        'Code_Custom', parent=styles['Normal'], fontName='Courier',
        fontSize=7.8, leading=10.5, textColor=c_dark, spaceAfter=2
    )
    style_table_cell = ParagraphStyle(
        'TableCell', parent=styles['Normal'], fontName='Helvetica',
        fontSize=7.8, leading=10.5, textColor=c_body
    )
    style_table_head = ParagraphStyle(
        'TableHead', parent=styles['Normal'], fontName='Helvetica-Bold',
        fontSize=8, leading=11, textColor=colors.white, alignment=1
    )

    story = []

    # ==========================================================================
    # PÁGINA 1: PORTADA INSTITUCIONAL
    # ==========================================================================
    story.append(Spacer(1, 1.2 * cm))
    story.append(Paragraph("UNIVERSIDAD DE CASTILLA-LA MANCHA", ParagraphStyle('UCLM', fontName='Helvetica-Bold', fontSize=13, leading=16, textColor=c_uclm, alignment=1)))
    story.append(Paragraph("ESCUELA SUPERIOR DE INFORMÁTICA DE CIUDAD REAL", ParagraphStyle('ESI', fontName='Helvetica', fontSize=10.5, leading=14, textColor=c_dark, alignment=1)))
    story.append(Paragraph("GRADO EN INGENIERÍA INFORMÁTICA · CURSO ACADÉMICO 2026/27", ParagraphStyle('Grado', fontName='Helvetica-Bold', fontSize=9, leading=12, textColor=c_orange, alignment=1)))
    story.append(Spacer(1, 1.0 * cm))

    story.append(HRFlowable(width="100%", thickness=2, color=c_uclm, spaceAfter=15, spaceBefore=0))
    story.append(Paragraph("MEMORIA DE PRÁCTICAS DE MULTIMEDIA", style_cover_title))
    story.append(Paragraph(
        "<b>Tema Seleccionado:</b> Reproductor de Contenido Audiovisual de Escritorio<br/>"
        "<b>Software Desarrollado:</b> SquirrelMedia",
        style_cover_subtitle
    ))
    story.append(HRFlowable(width="100%", thickness=1.5, color=c_orange, spaceAfter=20, spaceBefore=5))

    story.append(Spacer(1, 0.7 * cm))

    info_data = [
        [Paragraph("<b>Asignatura:</b>", style_table_cell), Paragraph("Multimedia (4º Curso - Grado en Ingeniería Informática)", style_table_cell)],
        [Paragraph("<b>Profesor Responsable:</b>", style_table_cell), Paragraph("José Ramón Sánchez Palomares (JoseRamon.Sanchez@uclm.es)", style_table_cell)],
        [Paragraph("<b>Grupo de Prácticas:</b>", style_table_cell), Paragraph("Grupo de Prácticas Nº 01", style_table_cell)],
        [Paragraph("<b>Alumnos:</b>", style_table_cell), Paragraph("Equipo de Prácticas de Multimedia", style_table_cell)],
        [Paragraph("<b>Fecha de Entrega:</b>", style_table_cell), Paragraph("4 de Diciembre de 2026", style_table_cell)],
        [Paragraph("<b>Modalidad:</b>", style_table_cell), Paragraph("Evaluación Continua / No Continua", style_table_cell)],
        [Paragraph("<b>Repositorio:</b>", style_table_cell), Paragraph("https://github.com/PabloSanchezIglesias/SquirrelMedia", style_table_cell)]
    ]
    t_info = Table(info_data, colWidths=[4.2 * cm, 10.8 * cm])
    t_info.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), c_light_bg),
        ('BOX', (0, 0), (-1, -1), 1, c_uclm),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#fed7aa")),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t_info)

    story.append(Spacer(1, 0.9 * cm))
    story.append(Paragraph(
        "<b>Resumen Ejecutivo:</b> Esta memoria describe el diseño, desarrollo y puesta en marcha de "
        "<b>SquirrelMedia</b>, un reproductor de vídeo y audio para ordenador pensado para ser potente y fácil de entender "
        "para cualquier usuario. Cuenta con una estética propia de <b>fondo negro, barras finas en verde vivo, líneas en "
        "naranja y marrón cálido y logotipo de ardilla con bellota</b>, con flechas visibles en todos sus desplegables. "
        "Además de reproducir los formatos más comunes con filtros de imagen reales en tiempo real (brillo, contraste, "
        "saturación y tono), incorpora un estudio de compresión con tarjetas legibles e informe exportable a `.txt`, un "
        "<b>analizador de espectro FFT en tiempo real</b>, <b>generación automática de subtítulos</b> con botón rápido y "
        "atajo (`S`/`Alt+S`), descarga directa de YouTube/web (`Ctrl+U`) con subtítulos y mando a distancia móvil.",
        style_body
    ))

    story.append(PageBreak())

    # ==========================================================================
    # PÁGINA 2: ÍNDICE Y SECCIÓN I (DESCRIPCIÓN GENERAL)
    # ==========================================================================
    story.append(Paragraph("TABLA DE CONTENIDOS DE LA MEMORIA", style_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=c_uclm, spaceAfter=6, spaceBefore=0))

    toc_data = [
        [Paragraph("<b>I. Descripción General</b> (Introducción, Objetivos y Alcance)", style_body), Paragraph("<b>Pág. 2</b>", style_body)],
        [Paragraph("<b>II. Requisitos de la Aplicación</b> (Aspectos Clave, RF y RNF)", style_body), Paragraph("<b>Pág. 3</b>", style_body)],
        [Paragraph("<b>III. Decisiones y Justificación de Diseño e Implementación</b>", style_body), Paragraph("<b>Pág. 5</b>", style_body)],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;3.1 Arquitectura y Elección Tecnológica (Python + PyQt6)", style_body), Paragraph("Pág. 5", style_body)],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;3.2 Visualización Fluida y Estudio de Compresión Multimedia", style_body), Paragraph("Pág. 6", style_body)],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;3.3 Subtítulos Automáticos, Espectro FFT, Centro F7 y Descarga Web", style_body), Paragraph("Pág. 7", style_body)],
        [Paragraph("<b>IV. Conclusiones y Trabajo Futuro</b>", style_body), Paragraph("<b>Pág. 8</b>", style_body)],
        [Paragraph("<b>V. Bibliografía y Referencias</b>", style_body), Paragraph("<b>Pág. 9</b>", style_body)],
        [Paragraph("<b>VI. Manual de Instalación y Ejecución</b> (Instalación, Ejecución y .exe)", style_body), Paragraph("<b>Pág. 9</b>", style_body)],
        [Paragraph("<b>VII. Manual de Usuario y Guía de Demostración</b>", style_body), Paragraph("<b>Pág. 10</b>", style_body)],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;7.1 Interfaz de SquirrelMedia, Panel Lateral F8 y Espectro FFT", style_body), Paragraph("Pág. 10", style_body)],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;7.2 Guía de Demostración para Presentación en Clase (15 min)", style_body), Paragraph("Pág. 11", style_body)],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;7.3 Atajos de Teclado y Lista de Comprobación de Entrega", style_body), Paragraph("Pág. 12", style_body)],
    ]
    t_toc = Table(toc_data, colWidths=[12.8 * cm, 2.2 * cm])
    t_toc.setStyle(TableStyle([
        ('LINEBELOW', (0, 0), (-1, -1), 0.3, colors.HexColor("#fed7aa")),
        ('TOPPADDING', (0, 0), (-1, -1), 1.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 1.5),
    ]))
    story.append(t_toc)
    story.append(Spacer(1, 0.25 * cm))

    story.append(Paragraph("I. DESCRIPCIÓN GENERAL", style_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=c_uclm, spaceAfter=6, spaceBefore=0))

    story.append(Paragraph("1.1 Introducción y Motivación", style_h2))
    story.append(Paragraph(
        "Hoy en día reproducimos vídeo y audio en multitud de formatos distintos. Un buen reproductor de escritorio debe "
        "abrir esos archivos sin dar problemas, mantener la imagen y el sonido perfectamente sincronizados y ofrecer "
        "herramientas útiles sin abrumar al usuario con menús confusos.",
        style_body
    ))
    story.append(Paragraph(
        "Dentro de la asignatura <i>Multimedia</i> del Grado en Ingeniería Informática (ESI Ciudad Real, UCLM), hemos "
        "construido <b>SquirrelMedia</b>: una aplicación de escritorio nativa con identidad visual propia inspirada en las "
        "ardillas (<b>fondo negro, barras finas verdes, líneas naranja/marrón y logotipo de ardilla con bellota</b>), "
        "controles claros, flechas visibles en desplegables y utilidades prácticas como subtítulos automáticos y espectro FFT.",
        style_body
    ))

    story.append(Paragraph("1.2 Objetivos del Proyecto", style_h2))
    story.append(Paragraph("• <b>Reproducción fluida y filtros reales:</b> Reproducir vídeos sin tirones mediante <i>Qt6 Multimedia</i> con filtros reales en vivo de brillo, contraste, saturación y tono (incluso en pausa).", style_body))
    story.append(Paragraph("• <b>Compresión comprensible:</b> Reducir el tamaño de vídeos y audios (H.264, H.265, VP9, MP3, AAC) mostrando tarjetas claras con el ahorro (%) y el ratio, más un botón para abrir el informe en texto (.txt).", style_body))
    story.append(Paragraph("• <b>Subtítulos inteligentes:</b> Botón rápido y atajo (<code>S</code> / <code>Alt+S</code>), generación automática por bloques eligiendo idioma y calidad, y descarga automática de subtítulos al bajar vídeos de YouTube/web (<code>Ctrl+U</code>).", style_body))
    story.append(Paragraph("• <b>Visualización musical y control total:</b> Integrar un <b>analizador de espectro FFT en tiempo real</b>, ecualizador de 10 bandas, bucle A-B y mando remoto web desde el móvil.", style_body))
    story.append(Paragraph("• <b>Autonomía:</b> Distribuir la aplicación lista para usar (<code>SquirrelMedia.exe</code>) sin obligar a instalar códecs externos.", style_body))

    story.append(Paragraph("1.3 Alcance de la Solución", style_h2))
    story.append(Paragraph(
        "SquirrelMedia reproduce archivos locales (MP4, MKV, AVI, WebM, MOV, MP3, WAV, AAC, FLAC), inspecciona sus datos "
        "técnicos con FFmpeg, comprime medios a menor tamaño, transcribe audio a subtítulos `.srt` en local y descarga contenido web.",
        style_body
    ))

    story.append(PageBreak())

    # ==========================================================================
    # PÁGINA 3: SECCIÓN II (REQUISITOS - COBERTURA CLAVE)
    # ==========================================================================
    story.append(Paragraph("II. REQUISITOS DE LA APLICACIÓN", style_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=c_uclm, spaceAfter=6, spaceBefore=0))

    story.append(Paragraph("2.1 Cobertura de Aspectos Clave del Enunciado Oficial", style_h2))
    story.append(Paragraph(
        "El enunciado de la asignatura exige cubrir cinco grandes bloques prácticos más el empaquetado mínimo. "
        "La siguiente tabla resume qué módulo de SquirrelMedia resuelve cada apartado y qué aporta al usuario:",
        style_body
    ))

    aspectos_data = [
        [Paragraph("<b>Aspecto del Enunciado</b>", style_table_head), Paragraph("<b>Módulo</b>", style_table_head), Paragraph("<b>Qué hace en SquirrelMedia</b>", style_table_head)],
        [
            Paragraph("<b>Descarga y Actualización</b>", style_table_cell),
            Paragraph("stream_manager.py<br/>updater.py", style_table_cell),
            Paragraph("Ventana <b>Descargar / Abrir URL (Ctrl+U)</b> con <b>yt-dlp</b> para bajar vídeos MP4, audios MP3 y <b>subtítulos web</b>. Al iniciar la app comprueba automáticamente las librerías requeridas y busca actualizaciones en GitHub.", style_table_cell)
        ],
        [
            Paragraph("<b>Comunicación</b>", style_table_cell),
            Paragraph("web_remote_server.py<br/>stream_manager.py", style_table_cell),
            Paragraph("Reproducción directa de streams (HTTP/HTTPS/HLS/RTSP) y <b>Control Remoto Web (Móvil)</b> desde el menú Herramientas (puerto 8080) para manejar la app desde el navegador.", style_table_cell)
        ],
        [
            Paragraph("<b>Visualización y Reproducción</b>", style_table_cell),
            Paragraph("video_widget.py<br/>controls_bar.py<br/>subtitle_manager.py", style_table_cell),
            Paragraph("Escena <b>Qt6 Multimedia</b> (<code>QGraphicsVideoItem</code> + <code>QVideoSink</code>) con <b>filtros reales de imagen en vivo</b>, formatos de pantalla, botón y atajo <code>S</code> de subtítulos, <b>subtítulos automáticos</b> y captura a PNG.", style_table_cell)
        ],
        [
            Paragraph("<b>Interacción Usuario / Hw/Sw</b>", style_table_cell),
            Paragraph("control_center_dialog.py<br/>spectrum_widget.py<br/>main_window.py", style_table_cell),
            Paragraph("<b>Centro de Control F7</b> con filtros reales de vídeo, ecualizador de 10 bandas, <b>analizador de espectro FFT en tiempo real</b> y bucle A-B. Arrastrar y soltar, botón de subtítulos y atajos de teclado.", style_table_cell)
        ],
        [
            Paragraph("<b>Compresión</b>", style_table_cell),
            Paragraph("compression_dialog.py<br/>imageio_ffmpeg", style_table_cell),
            Paragraph("<b>Estudio de Compresión</b> (H.264, H.265, VP9, MP3, AAC) con tarjetas muy legibles de peso, <b>ahorro en %</b> y ratio, además del botón <b>Ver Informe Texto</b> con guardado en <code>.txt</code>.", style_table_cell)
        ],
        [
            Paragraph("<b>Empaquetado Mínimo</b>", style_table_cell),
            Paragraph("build_exe.py<br/>requirements.txt", style_table_cell),
            Paragraph("Script automatizado con <b>PyInstaller</b> que genera el ejecutable independiente <code>SquirrelMedia.exe</code> sin necesidad de instalar códecs adicionales.", style_table_cell)
        ]
    ]
    t_aspectos = Table(aspectos_data, colWidths=[3.1 * cm, 3.3 * cm, 8.6 * cm])
    t_aspectos.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_uclm),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#fed7aa")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_light_bg]),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(t_aspectos)
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph(
        "Todos los módulos funcionan de forma coordinada sobre una misma estética coherente en colores ardilla, "
        "cuidando que los botones, textos y desplegables se lean sin recortes en cualquier ventana.",
        style_body
    ))

    story.append(PageBreak())

    # ==========================================================================
    # PÁGINA 4: REQUISITOS FUNCIONALES (RF) Y NO FUNCIONALES (RNF)
    # ==========================================================================
    story.append(Paragraph("2.2 Requisitos Funcionales (RF)", style_h2))
    story.append(Paragraph("Las funciones principales que ofrece SquirrelMedia al usuario se agrupan en:", style_body))

    rf_data = [
        [Paragraph("<b>Código</b>", style_table_head), Paragraph("<b>Descripción Funcional</b>", style_table_head), Paragraph("<b>Prioridad</b>", style_table_head)],
        [Paragraph("<b>RF-01</b>", style_table_cell), Paragraph("<b>Reproducción Multi-formato:</b> Abrir y reproducir vídeo y audio en MP4, MKV, AVI, MOV, WebM, MP3, WAV, AAC y FLAC.", style_table_cell), Paragraph("Alta", style_table_cell)],
        [Paragraph("<b>RF-02</b>", style_table_cell), Paragraph("<b>Control de Tiempo:</b> Play/Pausa, detener, saltos (+/-5s y +/-30s), paso fotograma a fotograma y barra de progreso con vista previa y <b>arrastre continuo (scrubbing)</b>.", style_table_cell), Paragraph("Alta", style_table_cell)],
        [Paragraph("<b>RF-03</b>", style_table_cell), Paragraph("<b>Volumen y Velocidad:</b> Control de volumen (0-100%), silencio y velocidad regulable entre 0.25x y 4.0x.", style_table_cell), Paragraph("Media", style_table_cell)],
        [Paragraph("<b>RF-04</b>", style_table_cell), Paragraph("<b>Panel Lateral F8:</b> Cola de reproducción (añadir archivos/carpetas, repetir, aleatorio) e inspector de detalles y códecs del archivo.", style_table_cell), Paragraph("Alta", style_table_cell)],
        [Paragraph("<b>RF-05</b>", style_table_cell), Paragraph("<b>Subtítulos Manuales y Automáticos:</b> Botón rápido y atajo <code>S</code>/<code>Alt+S</code>, sincronización (+/-100ms, +/-500ms) y <b>generación automática por bloques</b> eligiendo idioma y calidad.", style_table_cell), Paragraph("Alta", style_table_cell)],
        [Paragraph("<b>RF-06</b>", style_table_cell), Paragraph("<b>Centro de Control F7 y Espectro FFT:</b> Filtros reales de vídeo en vivo (brillo, contraste, saturación, tono), ecualizador de 10 bandas, <b>espectro FFT</b> y bucle A-B.", style_table_cell), Paragraph("Alta", style_table_cell)],
        [Paragraph("<b>RF-07</b>", style_table_cell), Paragraph("<b>Estudio de Compresión:</b> Reducir el peso de archivos a H.264, H.265, VP9, MP3 o AAC mostrando tarjetas legibles de ahorro (%) y ratio, más informe en texto (.txt).", style_table_cell), Paragraph("Alta", style_table_cell)],
        [Paragraph("<b>RF-08</b>", style_table_cell), Paragraph("<b>Descarga de YouTube / Web (Ctrl+U):</b> Ventana para descargar vídeos MP4, audios MP3 y subtítulos automáticos de la web o reproducir streams directos.", style_table_cell), Paragraph("Media", style_table_cell)],
        [Paragraph("<b>RF-09</b>", style_table_cell), Paragraph("<b>Diseño SquirrelMedia:</b> Fondo negro, barras finas verdes, líneas naranja/marrón, logotipo de ardilla con bellota, botones sin cortes y flechas visibles en desplegables.", style_table_cell), Paragraph("Media", style_table_cell)],
        [Paragraph("<b>RF-10</b>", style_table_cell), Paragraph("<b>Captura de Fotogramas:</b> Guardar la imagen actual del vídeo en un archivo PNG dentro de la carpeta <code>capturas/</code>.", style_table_cell), Paragraph("Baja", style_table_cell)]
    ]
    t_rf = Table(rf_data, colWidths=[1.8 * cm, 11.4 * cm, 1.8 * cm])
    t_rf.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_uclm),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#fed7aa")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_light_bg]),
        ('TOPPADDING', (0, 0), (-1, -1), 2.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5),
        ('ALIGN', (0, 0), (0, -1), 'CENTER'),
        ('ALIGN', (2, 0), (2, -1), 'CENTER'),
    ]))
    story.append(t_rf)
    story.append(Spacer(1, 0.3 * cm))

    story.append(Paragraph("2.3 Requisitos No Funcionales (RNF)", style_h2))
    story.append(Paragraph("• <b>RNF-01 (Fluidez sin bloqueos):</b> Las tareas pesadas (comprimir vídeo, descargar de Internet, analizar audio FFT o generar subtítulos automáticos) se ejecutan en segundo plano (<i>QThread</i>) para que la ventana nunca se quede colgada.", style_body))
    story.append(Paragraph("• <b>RNF-02 (Claridad y Usabilidad):</b> Todos los botones muestran su texto completo, los desplegables llevan una flecha indicadora clara y los controles responden a gestos habituales (clic para pausar, doble clic para pantalla completa, rueda para volumen).", style_body))
    story.append(Paragraph("• <b>RNF-03 (Compatibilidad):</b> Desarrollado con Python 3.10+ y PyQt6, pensado para Windows 10/11 y fácil de llevar a Linux o macOS.", style_body))
    story.append(Paragraph("• <b>RNF-04 (Instalación sencilla):</b> No exige instalar códecs del sistema aparte porque incluye su propio motor FFmpeg.", style_body))

    story.append(PageBreak())

    # ==========================================================================
    # PÁGINA 5: SECCIÓN III (ARQUITECTURA Y STACK TECNOLÓGICO)
    # ==========================================================================
    story.append(Paragraph("III. DECISIONES Y JUSTIFICACIÓN DE DISEÑO E IMPLEMENTACIÓN", style_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=c_uclm, spaceAfter=6, spaceBefore=0))

    story.append(Paragraph("3.1 Arquitectura Modular del Sistema", style_h2))
    story.append(Paragraph(
        "Hemos organizado el código en módulos separados para que cada parte tenga una responsabilidad clara. "
        "Cuando el usuario pulsa un botón o mueve un deslizador, ese componente avisa al resto mediante el sistema de "
        "<b>Señales y Ranuras (Signals &amp; Slots)</b> de Qt, manteniendo el programa ordenado y fácil de mantener:",
        style_body
    ))

    arch_data = [
        [Paragraph("<b>Bloque</b>", style_table_head), Paragraph("<b>Archivos</b>", style_table_head), Paragraph("<b>Función en lenguaje sencillo</b>", style_table_head)],
        [
            Paragraph("<b>Interfaz y Vídeo</b>", style_table_cell),
            Paragraph("main_window.py<br/>video_widget.py<br/>controls_bar.py<br/>styles.py / icon_factory.py", style_table_cell),
            Paragraph("Dibuja la ventana principal con la paleta SquirrelMedia, la barra inferior con iconos vectoriales, los desplegables con flecha y la capa transparente donde se pintan subtítulos y avisos.", style_table_cell)
        ],
        [
            Paragraph("<b>Paneles y Audio</b>", style_table_cell),
            Paragraph("playlist_panel.py<br/>control_center_dialog.py<br/>spectrum_widget.py", style_table_cell),
            Paragraph("Gestiona la cola de vídeos, la información técnica de códecs, los filtros de imagen, el ecualizador de 10 bandas, el bucle A-B y las barras animadas del analizador FFT.", style_table_cell)
        ],
        [
            Paragraph("<b>Subtítulos</b>", style_table_cell),
            Paragraph("subtitle_manager.py", style_table_cell),
            Paragraph("Lee ficheros .srt/.vtt, sincroniza cada frase con el segundo exacto del vídeo e incluye el motor de transcripción automática de voz a texto (<code>AutoSubtitleWorker</code>).", style_table_cell)
        ],
        [
            Paragraph("<b>Compresión</b>", style_table_cell),
            Paragraph("compression_dialog.py<br/>imageio_ffmpeg", style_table_cell),
            Paragraph("Ejecuta FFmpeg en segundo plano para reducir el peso del vídeo o audio y muestra el ahorro conseguido en tarjetas visuales muy legibles.", style_table_cell)
        ],
        [
            Paragraph("<b>Red y Control</b>", style_table_cell),
            Paragraph("stream_manager.py<br/>web_remote_server.py<br/>updater.py", style_table_cell),
            Paragraph("Descarga vídeos y subtítulos de Internet, reproduce streams en red, ofrece el mando a distancia móvil y comprueba los componentes instalados.", style_table_cell)
        ]
    ]
    t_arch = Table(arch_data, colWidths=[2.9 * cm, 3.8 * cm, 8.3 * cm])
    t_arch.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_uclm),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#fed7aa")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_light_bg]),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(t_arch)
    story.append(Spacer(1, 0.3 * cm))

    story.append(Paragraph("3.2 Por qué elegimos Python y PyQt6", style_h2))
    story.append(Paragraph("Antes de programar comparamos tres opciones habituales para crear programas de escritorio:", style_body))
    story.append(Paragraph("1. <b>C++ con Qt:</b> Es muy rápido, pero requiere mucho más tiempo de compilación y es más complicado de empaquetar para entregar.", style_body))
    story.append(Paragraph("2. <b>Electron (tecnología web):</b> Consume mucha memoria RAM (más de 300 MB incluso sin reproducir nada) y suele tener límites con formatos de vídeo avanzados como H.265 o MKV.", style_body))
    story.append(Paragraph("3. <b>Python 3 + PyQt6 (Nuestra elección):</b> Combina la rapidez y claridad de Python con la potencia interna de Qt en C++. Gracias a <i>QtMultimedia</i>, el trabajo pesado de mostrar el vídeo recae en la tarjeta gráfica, dejando el procesador casi libre y permitiendo integrar fácilmente FFmpeg, NumPy y el generador automático de subtítulos.", style_body))

    story.append(PageBreak())

    # ==========================================================================
    # PÁGINA 6: VISUALIZACIÓN FLUIDA Y COMPRESIÓN EXPLICADA DE FORMA CLARA
    # ==========================================================================
    story.append(Paragraph("3.3 Subtítulos sobre Vídeo y Filtros de Imagen en Tiempo Real", style_h2))
    story.append(Paragraph(
        "En Windows, un reproductor clásico puede tapar los subtítulos al dibujar el vídeo en una superficie aparte. "
        "En <code>video_widget.py</code> lo resolvimos usando <code>QGraphicsView</code> + <code>QGraphicsVideoItem</code> "
        "junto a un <code>QVideoSink</code> intermedio y la capa transparente <code>OverlayWidget</code> encima: así los "
        "subtítulos (con salto automático de línea) siempre se ven por encima del vídeo, y los deslizadores de <b>Brillo, "
        "Contraste, Saturación y Tono</b> de F7 procesan cada fotograma en tiempo real con NumPy (tabla LUT y matriz 3x3), "
        "actualizando la imagen al instante incluso con el vídeo en pausa.",
        style_body
    ))

    story.append(Paragraph("3.4 Estudio de Compresión Multimedia (Explicado de Forma Sencilla)", style_h2))
    story.append(Paragraph(
        "Un vídeo sin comprimir ocuparía gigabytes en pocos segundos porque almacena decenas de fotos completas por segundo. "
        "Nuestro estudio de compresión usa FFmpeg para aplicar cuatro técnicas que reducen drásticamente el tamaño manteniendo una buena calidad visual:",
        style_body
    ))

    story.append(Paragraph("<b>Las cuatro ideas clave detrás de la compresión:</b>", style_h3))
    story.append(Paragraph("• <b>No repetir zonas iguales en una misma imagen (Redundancia Espacial / DCT):</b> Si en una foto hay una pared o un cielo del mismo color, el códec agrupa bloques de píxeles y descarta microdetalles que el ojo humano apenas distingue.", style_body))
    story.append(Paragraph("• <b>Guardar solo lo que se mueve (Redundancia Temporal):</b> Entre un fotograma y el siguiente casi todo el fondo permanece igual. En vez de guardar la imagen entera otra vez, el códec solo anota hacia dónde se movieron los objetos.", style_body))
    story.append(Paragraph("• <b>Empaquetado inteligente de datos (Codificación Entrópica CABAC):</b> Funciona de forma parecida a un compresor ZIP especializado: asigna códigos más cortos a los datos que más se repiten, ahorrando un ~15% extra sin perder calidad.", style_body))
    story.append(Paragraph("• <b>Eliminar sonidos imperceptibles (Compresión Psicoacústica MP3 / AAC):</b> Aprovecha cómo escucha el oído humano para descartar frecuencias muy débiles que quedan tapadas por otros sonidos más fuertes.", style_body))

    codecs_data = [
        [Paragraph("<b>Códec</b>", style_table_head), Paragraph("<b>Estándar</b>", style_table_head), Paragraph("<b>Qué ventaja ofrece</b>", style_table_head), Paragraph("<b>Cuándo conviene usarlo</b>", style_table_head)],
        [
            Paragraph("<b>H.264 / AVC</b>", style_table_cell),
            Paragraph("MPEG-4 Part 10", style_table_cell),
            Paragraph("El más compatible del mundo: buen equilibrio entre tamaño reducido y facilidad para reproducirse en cualquier dispositivo.", style_table_cell),
            Paragraph("Vídeos generales para compartir en móviles, navegadores y ordenadores.", style_table_cell)
        ],
        [
            Paragraph("<b>H.265 / HEVC</b>", style_table_cell),
            Paragraph("MPEG-H / H.265", style_table_cell),
            Paragraph("Comprime entre un 40% y un 50% más que H.264 manteniendo una calidad visual equivalente.", style_table_cell),
            Paragraph("Vídeos en alta definición (1080p / 4K) cuando buscamos el máximo ahorro de espacio.", style_table_cell)
        ],
        [
            Paragraph("<b>VP9</b>", style_table_cell),
            Paragraph("Formato abierto WebM", style_table_cell),
            Paragraph("Compresión muy alta similar a H.265, libre de patentes comerciales y optimizada para Internet.", style_table_cell),
            Paragraph("Publicación en páginas web y plataformas de vídeo online.", style_table_cell)
        ],
        [
            Paragraph("<b>MP3 / AAC</b>", style_table_cell),
            Paragraph("Audio perceptual", style_table_cell),
            Paragraph("Reduce el tamaño del sonido sin comprimir unas 10 veces manteniendo gran claridad.", style_table_cell),
            Paragraph("Extracción de música, podcasts o pistas de voz desde un vídeo.", style_table_cell)
        ]
    ]
    t_codecs = Table(codecs_data, colWidths=[2.7 * cm, 3.1 * cm, 5.1 * cm, 4.1 * cm])
    t_codecs.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_uclm),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#fed7aa")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_light_bg]),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(t_codecs)

    story.append(PageBreak())

    # ==========================================================================
    # PÁGINA 7: SUBTÍTULOS AUTOMÁTICOS, ESPECTRO FFT, CENTRO F7 Y DESCARGA WEB
    # ==========================================================================
    story.append(Paragraph("3.5 Subtítulos Automáticos y Sincronización Fina", style_h2))
    story.append(Paragraph(
        "El módulo <code>subtitle_manager.py</code> permite tanto cargar archivos externos (<code>.srt</code> y <code>.vtt</code>) "
        "como <b>generar subtítulos automáticamente</b> cuando el usuario pulsa el botón correspondiente en el panel lateral o en el menú:",
        style_body
    ))
    story.append(Paragraph(
        "• <b>Transcripción automática por bloques:</b> Al activar la opción en el panel lateral (eligiendo idioma y calidad "
        "<code>small</code>, <code>base</code>, <code>tiny</code> o <code>medium</code>), un hilo en segundo plano "
        "(<code>AutoSubtitleWorker</code>) extrae el audio con FFmpeg, lo divide en bloques de ~45 s buscando pausas naturales "
        "para no cortar palabras y transcribe con <b>faster-whisper</b> mostrando progreso fluido y opción de cancelar.",
        style_body
    ))
    story.append(Paragraph(
        "• <b>Activación rápida y sincronización:</b> Los subtítulos se encienden o apagan al instante desde el <b>botón "
        "de subtítulos de la barra inferior</b> o con las teclas <code>S</code> / <code>Alt+S</code>, y pueden ajustarse en "
        "pasos de <code>+/-100 ms</code> y <code>+/-500 ms</code> (cuadrícula 2x2 sin cortes).",
        style_body
    ))

    story.append(Paragraph("3.6 Analizador de Espectro FFT y Centro de Control (F7)", style_h2))
    story.append(Paragraph(
        "Al pulsar <b>F7</b> se abre el Centro de Control con cuatro pestañas: (1) <b>Filtros de Vídeo</b> reales en vivo "
        "(brillo, contraste, saturación y tono); (2) <b>Ecualizador gráfico real de 10 bandas</b> (<code>audio_equalizer.py</code>) "
        "que procesa el audio en tiempo real con filtros Biquad de SciPy y <code>QAudioSink</code> sincronizado con el vídeo "
        "(perfiles Rock, Pop, Clásica, Bass Boost, Voz, etc.); (3) <b>Espectro FFT</b>; y (4) <b>Bucle de Estudio A-B</b>.",
        style_body
    ))
    story.append(Paragraph(
        "• <b>¿Qué es el Analizador de Espectro FFT (60 FPS)?</b> Es un gráfico muy fluido (interpolación a 60 FPS) de 32 barras "
        "verdes y naranjas con carriles de lectura, escala en decibelios (<code>0 dB</code> a <code>-60 dB</code>) y zonas etiquetadas "
        "para distinguir de un vistazo los <b>GRAVES</b> (40-250 Hz), <b>MEDIOS/VOZ</b> (250 Hz-3 kHz) y <b>AGUDOS</b> (3-10 kHz), "
        "reflejando además en directo los ajustes del ecualizador de 10 bandas.",
        style_body
    ))

    story.append(Paragraph("3.7 Descarga de YouTube/Web (Ctrl+U), Dependencias y Control Remoto", style_h2))
    story.append(Paragraph(
        "Desde <b>Archivo / Herramientas → Descargar / Abrir URL (Ctrl+U)</b> se abre <code>StreamDownloadDialog</code> "
        "(<code>stream_manager.py</code>) para bajar vídeo MP4 (H.264/AAC compatible) o audio MP3 con <code>yt-dlp</code> sin "
        "cerrar la ventana al terminar. Si los subtítulos web fallan (ej. HTTP 429), muestra un aviso integrado, limpia archivos "
        "inútiles, reproduce el vídeo y puede <b>generar subtítulos automáticamente</b>. Al iniciar, comprueba librerías (con "
        "instalación en 1 clic), evita errores <code>av1_mf</code>, busca actualizaciones en GitHub y ofrece Control Remoto Web (8080).",
        style_body
    ))

    api_data = [
        [Paragraph("<b>Componente</b>", style_table_head), Paragraph("<b>Tecnología</b>", style_table_head), Paragraph("<b>Utilidad práctica</b>", style_table_head)],
        [Paragraph("<b>AutoSubtitleWorker</b>", style_table_cell), Paragraph("FFmpeg + faster-whisper", style_table_cell), Paragraph("Transcribe la voz del vídeo actual y genera un archivo .srt sincronizado.", style_table_cell)],
        [Paragraph("<b>SpectrumAnalyzer</b>", style_table_cell), Paragraph("FFmpeg + NumPy FFT", style_table_cell), Paragraph("Muestra 32 barras de frecuencia animadas al ritmo real del audio.", style_table_cell)],
        [Paragraph("<b>DownloadWorker</b>", style_table_cell), Paragraph("yt-dlp + FFmpeg", style_table_cell), Paragraph("Descarga vídeos/audios web junto con sus subtítulos disponibles.", style_table_cell)],
        [Paragraph("<b>WebRemoteServer</b>", style_table_cell), Paragraph("HTTP / REST local", style_table_cell), Paragraph("Mando a distancia en red local desde cualquier navegador o móvil.", style_table_cell)]
    ]
    t_api = Table(api_data, colWidths=[3.6 * cm, 3.6 * cm, 7.8 * cm])
    t_api.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_uclm),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#fed7aa")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_light_bg]),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(t_api)

    story.append(PageBreak())

    # ==========================================================================
    # PÁGINA 8: SECCIÓN IV (CONCLUSIONES Y TRABAJO FUTURO)
    # ==========================================================================
    story.append(Paragraph("IV. CONCLUSIONES Y TRABAJO FUTURO", style_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=c_uclm, spaceAfter=6, spaceBefore=0))

    story.append(Paragraph("4.1 Conclusiones del Desarrollo Realizado", style_h2))
    story.append(Paragraph(
        "El desarrollo de <b>SquirrelMedia</b> ha permitido aplicar de forma práctica todos los conocimientos de la asignatura "
        "de <i>Multimedia</i> construyendo una herramienta real, cuidada y fácil de manejar:",
        style_body
    ))
    story.append(Paragraph("1. <b>Identidad propia y gran legibilidad:</b> Fondo negro, barras finas verdes, líneas naranja/marrón, logotipo de ardilla con bellota, casillas verdes con tick (✓), flechas en desplegables, botones sin cortes y tarjetas claras de compresión.", style_body))
    story.append(Paragraph("2. <b>Cumplimiento completo del temario:</b> Cubre todos los requisitos evaluables: reproducción fluida sin errores <code>av1_mf</code>, filtros de vídeo y ecualizador de 10 bandas reales, espectro FFT a 60 FPS, compresión con métricas y descarga web.", style_body))
    story.append(Paragraph("3. <b>Resiliencia y facilidad de uso:</b> Comprobación e instalación automática de librerías al arrancar, búsqueda de actualizaciones en GitHub, volumen de 5 en 5 con la rueda y descarga web inmune a fallos de subtítulos.", style_body))
    story.append(Paragraph("4. <b>Estabilidad y rendimiento:</b> Al separar las operaciones pesadas en hilos secundarios, el reproductor responde siempre con rapidez sin congelar la pantalla.", style_body))

    story.append(Paragraph("4.2 Líneas de Trabajo Futuro", style_h2))
    story.append(Paragraph("Para futuras versiones de SquirrelMedia se plantean las siguientes mejoras:", style_body))
    story.append(Paragraph("• <b>Traducción automática de subtítulos:</b> Permitir traducir automáticamente el archivo <code>.srt</code> generado a otros idiomas con un solo botón.", style_body))
    story.append(Paragraph("• <b>Reproducción sincronizada en grupo (SyncPlay):</b> Conectar varias instancias de SquirrelMedia por Internet para ver un vídeo a la vez con amigos.", style_body))
    story.append(Paragraph("• <b>Mejora de imagen por tarjeta gráfica:</b> Aplicar filtros de nitidez y reescalado inteligente en tiempo real para mejorar vídeos antiguos de baja resolución.", style_body))
    story.append(Paragraph("• <b>Biblioteca multimedia inteligente:</b> Guardar historial de reproducción, marcadores favoritos y carátulas automáticas de películas o series.", style_body))

    story.append(PageBreak())

    # ==========================================================================
    # PÁGINA 9: SECCIÓN V (BIBLIOGRAFÍA) Y SECCIÓN VI (MANUAL INSTALACIÓN)
    # ==========================================================================
    story.append(Paragraph("V. BIBLIOGRAFÍA Y REFERENCIAS", style_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=c_uclm, spaceAfter=6, spaceBefore=0))

    story.append(Paragraph("[1] Sánchez Palomares, J. R. (2026). <i>Material Docente y Guías de Prácticas de Multimedia</i>. Escuela Superior de Informática de Ciudad Real, Universidad de Castilla-La Mancha.", style_body))
    story.append(Paragraph("[2] Richardson, I. E. (2010). <i>The H.264 Advanced Video Compression Standard</i> (2nd ed.). John Wiley &amp; Sons.", style_body))
    story.append(Paragraph("[3] Sze, V., Budagavi, M., &amp; Sullivan, G. J. (2014). <i>High Efficiency Video Coding (HEVC): Algorithms and Architectures</i>. Springer.", style_body))
    story.append(Paragraph("[4] The Qt Company. (2026). <i>Qt 6 Multimedia Documentation</i>. https://doc.qt.io/qt-6/qtmultimedia-index.html", style_body))
    story.append(Paragraph("[5] FFmpeg Project. (2026). <i>FFmpeg Documentation and Codec Architecture Manual</i>. https://ffmpeg.org/documentation.html", style_body))
    story.append(Paragraph("[6] SYSTRAN / OpenAI. (2026). <i>Faster-Whisper Speech Recognition Documentation</i>. https://github.com/SYSTRAN/faster-whisper", style_body))
    story.append(Paragraph("[7] W3C. (2024). <i>WebVTT: The Web Video Text Tracks Format</i>. https://www.w3.org/TR/webvtt1/", style_body))

    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph("VI. MANUAL DE INSTALACIÓN Y EJECUCIÓN", style_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=c_uclm, spaceAfter=6, spaceBefore=0))

    story.append(Paragraph("6.1 Requisitos del Equipo", style_h2))
    story.append(Paragraph("SquirrelMedia está diseñado para instalarse en pocos pasos sin configuraciones complicadas:", style_body))
    story.append(Paragraph("• <b>Sistema Operativo:</b> Windows 10 u 11 (64 bits). Compatible también con Linux y macOS.", style_body))
    story.append(Paragraph("• <b>Python:</b> Versión 3.10 o superior con <code>pip</code>.", style_body))
    story.append(Paragraph("• <b>Equipo mínimo:</b> Procesador de doble núcleo, 2 GB de memoria RAM libre y tarjeta gráfica estándar.", style_body))

    story.append(Paragraph("6.2 Instalación de Dependencias", style_h2))
    story.append(Paragraph("Abre una terminal (PowerShell) dentro de la carpeta <code>aplicacion/</code> y ejecuta:", style_body))

    code_box_1 = [
        [Paragraph(
            "<code># 1. Entrar en la carpeta de la aplicación<br/>"
            "cd Proyecto_Multimedia/aplicacion<br/><br/>"
            "# 2. Instalar los paquetes necesarios<br/>"
            "pip install -r requirements.txt</code>",
            style_code
        )]
    ]
    t_code_1 = Table(code_box_1, colWidths=[15.0 * cm])
    t_code_1.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), c_light_bg),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#fed7aa")),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(t_code_1)
    story.append(Spacer(1, 0.2 * cm))

    story.append(Paragraph("6.3 Ejecución Directa", style_h2))
    story.append(Paragraph("Puedes iniciar SquirrelMedia haciendo doble clic en <code>ejecutar_app.bat</code> o escribiendo:", style_body))

    code_box_2 = [[Paragraph("<code>python main.py</code>", style_code)]]
    t_code_2 = Table(code_box_2, colWidths=[15.0 * cm])
    t_code_2.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), c_light_bg),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#fed7aa")),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(t_code_2)

    story.append(PageBreak())

    # ==========================================================================
    # PÁGINA 10: EMPAQUETADO (.EXE) Y SECCIÓN VII (MANUAL DE USUARIO)
    # ==========================================================================
    story.append(Paragraph("6.4 Empaquetado a Ejecutable Independiente (.exe)", style_h2))
    story.append(Paragraph(
        "Para crear una carpeta lista para usar en cualquier ordenador con Windows sin necesidad de instalar Python ni códecs:",
        style_body
    ))

    code_box_3 = [
        [Paragraph(
            "<code>python build_exe.py<br/>"
            "# El ejecutable se genera en: aplicacion/dist/SquirrelMedia/SquirrelMedia.exe</code>",
            style_code
        )]
    ]
    t_code_3 = Table(code_box_3, colWidths=[15.0 * cm])
    t_code_3.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), c_light_bg),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#fed7aa")),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(t_code_3)
    story.append(Spacer(1, 0.3 * cm))

    story.append(Paragraph("VII. MANUAL DE USUARIO Y GUÍA DE DEMOSTRACIÓN", style_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=c_uclm, spaceAfter=6, spaceBefore=0))

    story.append(Paragraph("7.1 Interfaz Principal y Controles de SquirrelMedia", style_h2))
    story.append(Paragraph("Al abrir SquirrelMedia encontrarás el visor central de vídeo y la barra inferior de controles con un vídeo y un audio de prueba ya cargados:", style_body))
    story.append(Paragraph("1. <b>Reproducir / Pausar:</b> Pulsa el botón verde principal, la tecla <code>Espacio</code> o haz clic directamente sobre el vídeo.", style_body))
    story.append(Paragraph("2. <b>Barra de Tiempo y Volumen:</b> Barras finas en verde vivo; haz clic o mantén pulsado y arrastra sobre la barra de tiempo (<i>scrubbing</i> fluido) para desplazarte al instante, y usa la rueda del ratón para subir/bajar el volumen de 5 en 5.", style_body))
    story.append(Paragraph("3. <b>Desplegables y Botón de Subtítulos:</b> Los desplegables de <b>Velocidad</b> y <b>Aspecto</b> muestran una flecha clara, y el botón de <b>Subtítulos</b> (o tecla <code>S</code> / <code>Alt+S</code>) los activa/desactiva al instante.", style_body))
    story.append(Paragraph("4. <b>Centro de Control y Espectro FFT (F7):</b> Pulsa el botón de ecualizador o <code>F7</code> para aplicar filtros reales de vídeo en vivo, usar el ecualizador, ver el <b>Analizador FFT</b> o fijar un bucle A-B.", style_body))
    story.append(Paragraph("5. <b>Compresión (Ctrl+K) y YouTube/Web (Ctrl+U):</b> Comprime archivos con tarjetas legibles e informe <code>.txt</code>, o descarga vídeos y subtítulos directamente desde páginas web.", style_body))

    story.append(Paragraph("7.2 Panel Lateral F8 (Cola, Códecs y Subtítulos Automáticos)", style_h2))
    story.append(Paragraph("Con el botón lateral o la tecla <b>F8</b> se despliegan tres pestañas:", style_body))
    story.append(Paragraph("• <b>Cola:</b> Lista de vídeos y audios cargados, con botones para añadir archivos/carpetas, repetir o reproducir en aleatorio.", style_body))
    story.append(Paragraph("• <b>Códecs:</b> Muestra los datos técnicos del archivo actual (resolución, formato, tasa de bits y audio).", style_body))
    story.append(Paragraph("• <b>Subtítulos:</b> Permite cargar archivos `.srt`/`.vtt`, pulsar <b>Generar Subtítulos Automáticos</b> eligiendo el idioma, corregir el desfase en milisegundos y ajustar el tamaño de la letra.", style_body))

    story.append(PageBreak())

    # ==========================================================================
    # PÁGINA 11: GUÍA DE DEMOSTRACIÓN PARA LA DEFENSA EN CLASE (15 MINUTOS)
    # ==========================================================================
    story.append(Paragraph("7.3 Guía de Demostración Práctica para la Presentación en Clase (15 Minutos)", style_h2))
    story.append(Paragraph(
        "Para aprovechar al máximo los 15 minutos de exposición en clase y enseñar todas las funciones en directo, "
        "proponemos el siguiente guion:",
        style_body
    ))

    demo_data = [
        [Paragraph("<b>Minutos</b>", style_table_head), Paragraph("<b>Fase</b>", style_table_head), Paragraph("<b>Qué enseñar en directo</b>", style_table_head)],
        [
            Paragraph("<b>00 - 02</b>", style_table_cell),
            Paragraph("<b>Presentación y Diseño</b>", style_table_cell),
            Paragraph("Presentar al equipo y mostrar <b>SquirrelMedia</b>: su nueva paleta viva en naranjas, marrones y verdes, los iconos vectoriales y la arquitectura modular.", style_table_cell)
        ],
        [
            Paragraph("<b>02 - 05</b>", style_table_cell),
            Paragraph("<b>Reproducción e Interfaz</b>", style_table_cell),
            Paragraph("Reproducir el vídeo demo. Enseñar los avisos OSD, pantalla completa (Enter), cambio de velocidad y relación de aspecto con los desplegables con flecha y captura PNG (Ctrl+E).", style_table_cell)
        ],
        [
            Paragraph("<b>05 - 08</b>", style_table_cell),
            Paragraph("<b>Centro F7 y Espectro FFT</b>", style_table_cell),
            Paragraph("Pulsar <b>F7</b>: mostrar los filtros de color, cambiar presets del ecualizador, abrir la pestaña <b>Espectro FFT</b> para ver las barras moverse con el sonido y probar un bucle A-B.", style_table_cell)
        ],
        [
            Paragraph("<b>08 - 10</b>", style_table_cell),
            Paragraph("<b>Subtítulos Automáticos</b>", style_table_cell),
            Paragraph("Abrir el panel <b>F8 → Subtítulos</b>: enseñar el ajuste fino de sincronización (+/-100ms) y pulsar <b>Generar Subtítulos Automáticos</b> para mostrar cómo transcribe el audio y carga el .srt.", style_table_cell)
        ],
        [
            Paragraph("<b>10 - 13</b>", style_table_cell),
            Paragraph("<b>Estudio de Compresión</b>", style_table_cell),
            Paragraph("Pulsar <b>Transcodificar (Ctrl+K)</b>: comprimir el vídeo demo a H.265 o 720p y enseñar las tarjetas de resultados con el <b>% de espacio ahorrado</b> y la tasa de compresión.", style_table_cell)
        ],
        [
            Paragraph("<b>13 - 15</b>", style_table_cell),
            Paragraph("<b>Conclusiones y Preguntas</b>", style_table_cell),
            Paragraph("Resumir lo aprendido sobre formatos, compresión y procesamiento de audio/vídeo, y responder preguntas.", style_table_cell)
        ]
    ]
    t_demo = Table(demo_data, colWidths=[2.2 * cm, 3.8 * cm, 9.0 * cm])
    t_demo.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_uclm),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#fed7aa")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_light_bg]),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
    ]))
    story.append(t_demo)

    story.append(PageBreak())

    # ==========================================================================
    # PÁGINA 12: MAPEO DE ATAJOS DE TECLADO Y CHECKLIST DE ENTREGA
    # ==========================================================================
    story.append(Paragraph("7.4 Mapeo Completo de Atajos de Teclado", style_h2))
    story.append(Paragraph("Combinaciones rápidas disponibles en SquirrelMedia para controlar la reproducción sin soltar el teclado:", style_body))

    shortcuts_data = [
        [Paragraph("<b>Tecla / Atajo</b>", style_table_head), Paragraph("<b>Acción</b>", style_table_head), Paragraph("<b>Categoría</b>", style_table_head)],
        [Paragraph("<b>Espacio</b>", style_table_cell), Paragraph("Reproducir / Pausar", style_table_cell), Paragraph("Transporte", style_table_cell)],
        [Paragraph("<b>. (Punto) / , (Coma) / D</b>", style_table_cell), Paragraph("Avanzar o retroceder 1 fotograma", style_table_cell), Paragraph("Cuadro a cuadro", style_table_cell)],
        [Paragraph("<b>Enter / F / Esc</b>", style_table_cell), Paragraph("Entrar o salir de Pantalla Completa", style_table_cell), Paragraph("Pantalla", style_table_cell)],
        [Paragraph("<b>1, 2, 3, 4, 5</b>", style_table_cell), Paragraph("Aspecto (Auto, 16:9, 4:3, 21:9, Expandir)", style_table_cell), Paragraph("Encuadre", style_table_cell)],
        [Paragraph("<b>Flechas Izq / Der</b>", style_table_cell), Paragraph("Retroceder o avanzar 5 segundos", style_table_cell), Paragraph("Navegación", style_table_cell)],
        [Paragraph("<b>Ctrl + Flechas Izq / Der</b>", style_table_cell), Paragraph("Retroceder o avanzar 30 segundos", style_table_cell), Paragraph("Navegación", style_table_cell)],
        [Paragraph("<b>Flechas Arriba / Abajo</b>", style_table_cell), Paragraph("Subir o bajar volumen (+/- 5%)", style_table_cell), Paragraph("Audio", style_table_cell)],
        [Paragraph("<b>M</b>", style_table_cell), Paragraph("Silenciar / Activar sonido", style_table_cell), Paragraph("Audio", style_table_cell)],
        [Paragraph("<b>C / X / Z</b>", style_table_cell), Paragraph("Acelerar (+0.1x), Frenar (-0.1x), Normal (1.0x)", style_table_cell), Paragraph("Velocidad", style_table_cell)],
        [Paragraph("<b>F7</b>", style_table_cell), Paragraph("Centro de Control (Filtros, Ecualizador y Espectro FFT)", style_table_cell), Paragraph("Herramientas", style_table_cell)],
        [Paragraph("<b>F8</b>", style_table_cell), Paragraph("Panel Lateral (Cola, Códecs y Subtítulos Automáticos)", style_table_cell), Paragraph("Interfaz", style_table_cell)],
        [Paragraph("<b>Ctrl + K</b>", style_table_cell), Paragraph("Abrir Estudio de Compresión y Transcodificación", style_table_cell), Paragraph("Compresión", style_table_cell)],
        [Paragraph("<b>Ctrl + E</b>", style_table_cell), Paragraph("Capturar fotograma actual a imagen PNG", style_table_cell), Paragraph("Captura", style_table_cell)],
        [Paragraph("<b>[ / ] / \\</b>", style_table_cell), Paragraph("Fijar inicio A, fin B y borrar bucle de repetición", style_table_cell), Paragraph("Bucle A-B", style_table_cell)],
        [Paragraph("<b>S / Alt + S</b>", style_table_cell), Paragraph("Activar o desactivar subtítulos (también en barra inferior)", style_table_cell), Paragraph("Subtítulos", style_table_cell)],
        [Paragraph("<b>Ctrl + U / Ctrl + O / F1</b>", style_table_cell), Paragraph("Descargar URL YouTube · Abrir archivo · Ver atajos", style_table_cell), Paragraph("Sistema y Ayuda", style_table_cell)]
    ]
    t_shortcuts = Table(shortcuts_data, colWidths=[3.5 * cm, 8.0 * cm, 3.5 * cm])
    t_shortcuts.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_uclm),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#fed7aa")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_light_bg]),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
    ]))
    story.append(t_shortcuts)
    story.append(Spacer(1, 0.3 * cm))

    story.append(Paragraph("7.5 Lista de Comprobación para la Entrega en Campus Virtual", style_h2))
    check_box = [
        [Paragraph(
            "<b>Verificación de Entrega (Fecha Límite: 4 de Diciembre de 2026):</b><br/>"
            "✓ <b>Archivo ZIP:</b> <code>Proyecto_multimedia_grupo_practicas_01.zip</code>.<br/>"
            "✓ <b>alumnos_grupo.txt:</b> Datos de los integrantes y grupo de prácticas.<br/>"
            "✓ <b>repositorio.txt:</b> Enlace al repositorio de <b>SquirrelMedia</b>.<br/>"
            "✓ <b>Memoria_Proyecto_Multimedia.pdf:</b> Memoria completa con los 7 apartados y exactamente 12 páginas.<br/>"
            "✓ <b>Aplicación lista para demo:</b> Muestras incluidas, subtítulos automáticos, espectro FFT y compresión operativos.",
            style_body
        )]
    ]
    t_check = Table(check_box, colWidths=[15.0 * cm])
    t_check.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#f0fdf4")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#22c55e")),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(t_check)

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"[OK] Memoria PDF de SquirrelMedia generada con éxito en: {ruta_salida}")


if __name__ == "__main__":
    salida = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Memoria_Proyecto_Multimedia.pdf")
    generar_pdf(salida)
