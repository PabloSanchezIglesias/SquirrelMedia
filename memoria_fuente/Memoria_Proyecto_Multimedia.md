# Memoria de Prácticas de Multimedia - ESI Ciudad Real (UCLM)

**Asignatura:** Multimedia (4º Curso - Grado en Ingeniería Informática)  
**Profesor Responsable:** José Ramón Sánchez Palomares (`JoseRamon.Sanchez@uclm.es`)  
**Tema Seleccionado:** Reproductor de Contenido Audiovisual (Tema 2 del enunciado)  
**Software Desarrollado:** SquirrelMedia (ESI UCLM)  
**Grupo de Prácticas:** Grupo 01  
**Fecha de Entrega:** 4 de Diciembre de 2026  

---

## I. Descripción General

### 1.1 Introducción y Motivación
Hoy en día consumimos vídeo y audio en todo tipo de formatos y resoluciones. Para que un reproductor funcione bien sin tirones ni retrasos en el sonido, necesita leer distintos formatos de archivo, mantener sincronizados el audio, la imagen y los subtítulos, y ofrecer controles cómodos para cualquier usuario.

En el marco de la asignatura *Multimedia* del Grado en Ingeniería Informática en la Escuela Superior de Informática de Ciudad Real (UCLM), hemos desarrollado **SquirrelMedia**, un **reproductor audiovisual de escritorio propio**. Su diseño combina facilidad de uso con una identidad visual reconocible inspirada en las ardillas: **fondo negro**, barras finas y detalles en **verde vivo**, líneas y bordes en **naranja y marrón cálido**, **logotipo propio de ardilla con bellota**, controles claros con iconos vectoriales y flechas visibles en todos los desplegables.

### 1.2 Objetivos del Proyecto
- **Reproducción fluida y filtros en tiempo real:** Reproducir vídeos y audios sin saltos mediante *Qt6 Multimedia*, con filtros reales de brillo, contraste, saturación y tono aplicables en vivo (incluso en pausa).
- **Compresión práctica y fácil de entender:** Incluir un estudio de compresión para reducir el tamaño de vídeos y audios (H.264, H.265, VP9, MP3, AAC) mostrando los resultados en tarjetas visuales (`%` de ahorro y ratio `X:1`) y en un informe de texto exportable a `.txt`.
- **Subtítulos inteligentes y accesibles:** Botón rápido en la barra inferior con atajo (`S` / `Alt+S`), sincronización al milisegundo, **generación automática por bloques** (elegiendo idioma y calidad, con progreso real y cancelación) y **descarga automática de subtítulos** al bajar vídeos desde YouTube u otras webs (`Ctrl+U`).
- **Análisis visual del sonido y control remoto:** Incorporar un **Analizador de Espectro FFT en tiempo real**, ecualizador de 10 bandas, bucle A-B y mando a distancia desde el móvil en red local.
- **Facilidad de uso y autonomía:** Interfaz limpia sin botones cortados ni avisos molestos superpuestos, atajos de teclado y empaquetado listo para ejecutar (`SquirrelMedia.exe`).

### 1.3 Alcance de la Solución
La aplicación reproduce archivos locales en los formatos más habituales (MP4, MKV, AVI, WebM, MOV, MP3, WAV, AAC, FLAC), soporta reproducción y descarga de vídeos web (con subtítulos cuando existen), genera subtítulos automáticos en local y se empaqueta como ejecutable independiente para Windows (`SquirrelMedia.exe`).

---

## II. Requisitos de la Aplicación

### 2.1 Cobertura de Aspectos Clave del Enunciado Oficial
1. **Descarga y Actualización (`stream_manager.py`, `updater.py`):** Descarga de vídeos, audios y subtítulos desde páginas web mediante `yt-dlp`. Ventana de diagnóstico que comprueba las librerías y versiones instaladas.
2. **Comunicación (`web_remote_server.py`, `stream_manager.py`):** Servidor local en el puerto 8080 para controlar SquirrelMedia desde el móvil o navegador, además de reproducción directa de enlaces en streaming (HTTP, HLS, RTSP).
3. **Visualización y Reproducción (`video_widget.py`, `controls_bar.py`):** Reproducción apoyada en la tarjeta gráfica (`Qt6 Multimedia`). Formatos de pantalla (Auto, 16:9, 4:3, 21:9, Expandir), subtítulos con contorno de alto contraste y captura de fotogramas a PNG.
4. **Interacción Usuario / Hw/Sw (`control_center_dialog.py`, `spectrum_widget.py`, `main_window.py`):** Centro de Control `F7` con filtros de imagen, ecualizador gráfico de 10 bandas, **analizador de espectro FFT en tiempo real** y bucle A-B. Avisos en pantalla (OSD), arrastrar y soltar y atajos de teclado.
5. **Compresión (`compression_dialog.py`, `imageio_ffmpeg`):** Estudio de Compresión que reduce el peso de archivos a H.264, H.265, VP9, MP3 o AAC, presentando el porcentaje de ahorro (`%`) y el ratio de compresión en tarjetas claras y legibles.
6. **Empaquetado Mínimo (`build_exe.py`, `requirements.txt`):** Generación de ejecutable autónomo `SquirrelMedia.exe` con `PyInstaller`, sin obligar al usuario a instalar códecs externos.

### 2.2 Requisitos Funcionales (RF)
- **RF-01:** Reproducción de vídeo y audio en los formatos principales (MP4, MKV, AVI, MOV, WebM, MP3, WAV, AAC, FLAC).
- **RF-02:** Controles completos de reproducción (Play/Pausa, Stop, saltos de +/-5s y +/-30s, avance fotograma a fotograma y barra de tiempo con vista previa y arrastre continuo *scrubbing*).
- **RF-03:** Control de volumen (0-100%, silencio) y velocidad de reproducción (0.25x a 4.0x).
- **RF-04:** Panel Lateral `F8` con cola de reproducción, repetición/aleatorio e inspector de metadatos y códecs.
- **RF-05:** Gestión avanzada de subtítulos (`.srt`/`.vtt`), sincronización fina (`+/-100ms`, `+/-500ms`), tamaño de texto y **generación automática de subtítulos a partir del audio**.
- **RF-06:** Centro de Control `F7` con filtros de vídeo, ecualizador de 10 bandas, **analizador de espectro FFT en tiempo real** y bucle de repetición A-B.
- **RF-07:** Estudio de Compresión y Transcodificación con tarjetas legibles de resultados (tamaño original, final, `%` ahorrado y ratio).
- **RF-08:** Streaming y descarga desde páginas web con descarga automática de subtítulos disponibles.
- **RF-09:** Interfaz propia **SquirrelMedia** (naranja, marrón y verde), iconos vectoriales, botones bien dimensionados y flechas en desplegables.
- **RF-10:** Captura instantánea de fotogramas en formato PNG.

### 2.3 Requisitos No Funcionales (RNF)
- **RNF-01 (Fluidez):** La interfaz nunca se congela al comprimir, descargar o generar subtítulos porque esas tareas corren en segundo plano (`QThread`).
- **RNF-02 (Usabilidad):** Diseño limpio, controles accesibles, desplegables con flecha indicadora y texto legible en todas las ventanas.
- **RNF-03 (Compatibilidad):** Python 3.10+, PyQt6, Windows 10/11 (portable a Linux y macOS).
- **RNF-04 (Autonomía):** Incluye FFmpeg portable y no requiere instalar paquetes de códecs aparte.

---

## III. Decisiones y Justificación de Diseño e Implementación

### 3.1 Arquitectura Modular
El código se divide en módulos independientes que se comunican mediante eventos (*Señales y Ranuras* de Qt), evitando que cambiar una parte rompa el resto:
- **Interfaz y Vídeo:** `MainWindow`, `VideoDisplayWidget`, `ControlsBar`, `styles.py`, `icon_factory.py`.
- **Paneles y Herramientas:** `PlaylistPanel`, `ControlCenterDialog`, `SpectrumAnalyzerWidget`, `CompressionDialog`.
- **Subtítulos y Red:** `SubtitleManager`, `AutoSubtitleWorker`, `StreamResolver`, `DownloadWorker`, `WebRemoteServer`.

### 3.2 Elección de Python + PyQt6
Elegimos Python con PyQt6 porque permite construir una aplicación de escritorio rápida y ligera (mucho menor consumo de memoria que aplicaciones basadas en navegador como Electron) y delegar la decodificación de vídeo a la tarjeta gráfica del ordenador.

### 3.3 Vídeo Fluido, Filtros en Vivo y Capa de Subtítulos
Para que los subtítulos nunca queden tapados por el vídeo en Windows y además poder aplicar filtros de imagen en directo, `video_widget.py` utiliza una escena Qt (`QGraphicsView` + `QGraphicsVideoItem`) junto a un `QVideoSink` intermedio:
- Cuando los filtros están a `0`, los fotogramas pasan directamente sin coste extra de CPU.
- Cuando el usuario mueve **Brillo, Contraste, Saturación o Tono** en `F7`, el fotograma se procesa en tiempo real con NumPy (tabla rápida LUT para brillo/contraste y una única matriz 3x3 para saturación y tono) actualizando la imagen al instante incluso en pausa.
- Encima del visor se sitúa la capa transparente `OverlayWidget`, donde se pintan los subtítulos con contorno oscuro y salto automático de línea, activables al momento con el botón de la barra inferior o la tecla **`S` / `Alt+S`**.

### 3.4 Cómo Funciona la Compresión Multimedia (Explicación Sencilla)
Un vídeo sin comprimir ocupa muchísimo espacio porque guarda cada imagen completa decenas de veces por segundo. Los códecs modernos (H.264, H.265 y VP9) reducen ese peso aplicando cuatro ideas clave:
- **Aprovechar zonas parecidas dentro de la misma imagen (Redundancia Espacial / DCT):** Si el cielo es azul, no hace falta guardar píxel a píxel; se agrupan bloques y se eliminan detalles imperceptibles al ojo humano.
- **Guardar solo lo que se mueve entre imágenes (Redundancia Temporal):** Si el fondo no cambia de un segundo a otro, el códec solo guarda el movimiento de los objetos en lugar de repetir toda la escena.
- **Empaquetar los datos de forma compacta (Codificación Entrópica CABAC):** Similar a un archivo ZIP especializado que guarda los patrones más repetidos ocupando menos espacio.
- **Recortar sonidos que el oído no percibe (Compresión Psicoacústica MP3/AAC):** Elimina frecuencias muy bajas o muy altas que quedan tapadas por otros sonidos más fuertes.

### 3.5 Subtítulos Automáticos y Descarga Resiliente de YouTube / Web
- **Limpieza por vídeo y botón rápido (`S` / `Alt+S`):** Al cambiar de vídeo se limpian automáticamente los subtítulos anteriores para no mostrar subtítulos que no corresponden. Desde la barra inferior o pulsando `S` / `Alt+S` se activan o desactivan al instante.
- **Generación automática por bloques (`AutoSubtitleWorker`):** Al pulsar *"Generar Subtítulos Automáticos"*, el programa extrae el audio con FFmpeg, lo divide en bloques de ~45 segundos buscando pausas naturales para no cortar palabras, y transcribe la voz en local con `faster-whisper` (eligiendo idioma y calidad `small`, `base`, `tiny` o `medium`, con barra de progreso y botón Cancelar).
- **Descarga desde YouTube y páginas web (`Ctrl+U`, `StreamDownloadDialog`):** Prioriza vídeo **MP4 H.264/AAC** para asegurar compatibilidad total en Windows y descarga los subtítulos web en una fase separada: si la web falla (por ejemplo `HTTP 429`), muestra el aviso integrado dentro de la ventana sin cerrarla, elimina archivos temporales o vacíos, reproduce el vídeo igualmente y permite **generar subtítulos automáticamente en local** como respaldo.
- **Comprobación de librerías y actualizaciones al iniciar (`updater.py`, `main.py`):** Al arrancar se verifica que todas las librerías requeridas estén instaladas (ofreciendo instalar las que falten con un clic mediante `DependencyInstallerDialog`), se activa el backend nativo Windows Media Foundation para evitar errores `av1_mf` y se buscan actualizaciones en GitHub en segundo plano.
- **Informes de Compresión:** Escalado seguro siempre divisible por 2 (`force_divisible_by=2`), 4 tarjetas visuales legibles de ahorro (`%`) y ratio (`X:1`) y botón **"Ver Informe Texto"** exportable a `.txt`.

### 3.6 Ecualizador Real de 10 Bandas y Analizador de Espectro FFT (60 FPS)
- **Ecualizador gráfico en tiempo real (`audio_equalizer.py`):** Al mover cualquiera de las 10 bandas (`32 Hz` a `16 kHz`, de `-12 dB` a `+12 dB`) o elegir un perfil en `F7`, el motor aplica un banco real de 10 filtros Biquad con `scipy.signal.sosfilt` sobre el audio estéreo y lo reproduce sincronizado mediante `QAudioSink`.
- **Analizador de espectro FFT a 60 FPS (`spectrum_widget.py`):** Usa interpolación temporal de alta precisión a 60 FPS con suavizado de ataque/caída, carriles de referencia, escala en decibelios (`0 dB` a `-60 dB`), frecuencias etiquetadas y zonas claras (**GRAVES**, **MEDIOS (VOZ)** y **AGUDOS**), reflejando además en directo los ajustes del ecualizador.

---

## IV. Conclusiones y Trabajo Futuro

### 4.1 Conclusiones
- Hemos creado **SquirrelMedia**, un reproductor audiovisual completo, visualmente distintivo y fácil de usar para cualquier persona.
- Cumple todos los requisitos de la asignatura e incorpora funciones de alto valor práctico como la generación automática de subtítulos, el analizador de espectro FFT en tiempo real y un estudio de compresión con métricas muy claras.

### 4.2 Trabajo Futuro
- Sincronización de reproducción en grupo por Internet (estilo SyncPlay).
- Traducción automática entre idiomas de los subtítulos generados.
- Filtros avanzados de mejora de imagen por tarjeta gráfica (reescalado inteligente).

---

## V. Bibliografía

1. Sánchez Palomares, J. R. (2026). *Material Docente y Guías de Prácticas de Multimedia*. ESI Ciudad Real, UCLM.
2. Richardson, I. E. (2010). *The H.264 Advanced Video Compression Standard*. John Wiley & Sons.
3. Sze, V., Budagavi, M., & Sullivan, G. J. (2014). *High Efficiency Video Coding (HEVC): Algorithms and Architectures*. Springer.
4. The Qt Company. (2026). *Qt 6 Multimedia Documentation*.
5. FFmpeg Project. (2026). *FFmpeg Documentation*.
6. SYSTRAN / OpenAI. (2026). *Faster-Whisper & Whisper Speech Recognition Documentation*.

---

## VI. Manual de Instalación y Ejecución

```bash
# 1. Acceder a la carpeta de la aplicación
cd Proyecto_Multimedia/aplicacion

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Ejecutar SquirrelMedia
python main.py

# 4. Generar ejecutable autónomo (.exe)
python build_exe.py
```

---

## VII. Manual de Usuario y Guía de Demostración

### 7.1 Guía para la Exposición en Clase (15 Minutos)
- **Minutos 00-02:** Presentación de **SquirrelMedia**, paleta Ardilla y arquitectura modular.
- **Minutos 02-05:** Reproducción fluida, avisos OSD, pantalla completa, cambio de velocidad/aspecto (desplegables con flecha) y arrastrar y soltar.
- **Minutos 05-08:** Centro de Control `F7`: filtros de imagen, ecualizador de 10 bandas, **Analizador de Espectro FFT en tiempo real** y bucle A-B.
- **Minutos 08-10:** Pestaña de Subtítulos (`F8`): sincronización fina y **generación automática de subtítulos**.
- **Minutos 10-13:** Estudio de Compresión (`Ctrl+K`): transcodificación y lectura de las tarjetas de métricas (`%` de ahorro y ratio).
- **Minutos 13-15:** Conclusiones y turno de preguntas.
