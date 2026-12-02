# SquirrelMedia - Reproductor Multimedia

Reproductor de vídeo y audio de escritorio nativo, rápido y fácil de usar.  
Diseñado con una **interfaz original inspirada en las ardillas**: fondo **negro**, barras y detalles en **verde vivo**, líneas y bordes en **naranja y marrón cálido**, flechas visibles en todos los desplegables y logotipo propio de ardilla con bellota.

---

## Características Principales

| Requisito del Programa | Implementación en SquirrelMedia |
| :--- | :--- |
| **Visualización y Reproducción** | Reproducción fluida con **Qt6 Multimedia** (`QGraphicsView` + `QGraphicsVideoItem` y `QVideoSink`). Compatible con MP4, MKV, AVI, WebM, MP3, WAV, AAC y FLAC. Cambio de formato de pantalla (Auto, 16:9, 4:3, 21:9, Expandir), **filtros reales de vídeo en tiempo real** (brillo, contraste, saturación y tono), subtítulos siempre visibles sobre el vídeo y captura a PNG. |
| **Subtítulos Automáticos y Web** | Carga de subtítulos `.srt` y `.vtt`, **botón rápido en la barra inferior y atajo `S` / `Alt+S`**, ajuste fino de sincronización (`+/-100 ms`, `+/-500 ms`), **generación automática por bloques con `faster-whisper`** (selector de idioma, calidad `small`/`base`/`tiny`/`medium` y botón cancelar) y **descarga automática de subtítulos** al bajar vídeos de páginas web. |
| **Interacción, Audio y Espectro FFT** | Estética **SquirrelMedia** (fondo negro, barras finas verdes, líneas naranja/marrón y logotipo de ardilla con bellota), flechas visibles en desplegables, arrastrar y soltar, atajos de teclado y **Centro de Control F7** con filtros de imagen en vivo, ecualizador de 10 bandas, bucle A-B y **Analizador de Espectro FFT en tiempo real**. |
| **Compresión Multimedia** | **Estudio de Compresión y Transcodificación** con códecs H.264, H.265 (HEVC), VP9 y audio MP3/AAC. Control de resolución y calidad, con **tarjetas visuales legibles** (peso original, peso final, **ahorro en %** y tasa `X:1`) y botón **"Ver Informe Texto"** con exportación directa a `.txt`. |
| **Descarga y Actualización** | Ventana **Descargar / Abrir URL (`Ctrl+U`)** para bajar vídeos MP4, audios MP3 y subtítulos desde YouTube/web con `yt-dlp` o ver streams directos. Comprobador de actualizaciones y componentes en el menú **Ayuda**. |
| **Comunicación en Red** | Streaming directo (HTTP, HTTPS, HLS, RTSP) y **Control Remoto Web Móvil** accesible desde **Herramientas → Control Remoto Web (Móvil)** (puerto 8080). |
| **Empaquetado Mínimo** | Distribuible como ejecutable autónomo para Windows (`SquirrelMedia.exe`) sin necesidad de instalar códecs externos. |

---

## Estructura del Directorio

```text
Proyecto_Multimedia/
├── aplicacion/
│   ├── assets/
│   │   ├── arrow_down.png                      <-- Flecha para menús desplegables
│   │   └── sample_media/
│   │       ├── muestra_video_esi.mp4
│   │       ├── muestra_audio.mp3
│   │       └── muestra_subtitulos.srt
│   ├── dist/
│   │   └── SquirrelMedia/
│   │       └── SquirrelMedia.exe               <-- Ejecutable Windows autónomo
│   ├── player/
│   │   ├── __init__.py
│   │   ├── icon_factory.py                     <-- Generador de iconos vectoriales HD
│   │   ├── styles.py                           <-- Tema SquirrelMedia (naranja, marrón y verde)
│   │   ├── video_widget.py                     <-- Pantalla de vídeo, OSD y subtítulos
│   │   ├── controls_bar.py                     <-- Barra inferior de controles
│   │   ├── playlist_panel.py                   <-- Panel lateral F8 (Cola, Códecs, Subtítulos)
│   │   ├── control_center_dialog.py            <-- Centro de Control F7 (Vídeo, EQ, FFT y Bucle A-B)
│   │   ├── spectrum_widget.py                  <-- Analizador de espectro de audio FFT en tiempo real
│   │   ├── compression_dialog.py               <-- Estudio de Compresión con tarjetas de métricas
│   │   ├── stream_manager.py                   <-- Streaming y descarga web con subtítulos
│   │   └── subtitle_manager.py                 <-- Lector SRT/VTT y generador automático de subtítulos
│   ├── main.py                                 <-- Script de inicio en Python
│   ├── build_exe.py                            <-- Compilador a .exe con PyInstaller
│   ├── ejecutar_reproductor.bat                <-- Lanzador directo por lotes
│   └── requirements.txt                        <-- Dependencias oficiales
├── Memoria_Proyecto_Multimedia.pdf             <-- Memoria oficial (12 páginas exactas)
├── alumnos_grupo.txt                           <-- Datos del grupo de prácticas
├── repositorio.txt                             <-- Enlace al repositorio GitHub
├── ejecutar_app.bat                            <-- Lanzador directo (Python)
└── ejecutar_app_exe.bat                        <-- Lanzador directo (.exe autónomo)
```

---

## Cómo Ejecutar la Aplicación

1. **Doble clic en el archivo `.exe` compilado:**
   - Abre la carpeta `aplicacion/dist/SquirrelMedia/` y ejecuta `SquirrelMedia.exe`, o usa `ejecutar_app_exe.bat`.

2. **Doble clic en el lanzador rápido:**
   - Haz doble clic en `ejecutar_app.bat`.

3. **Desde la consola de comandos:**
   ```powershell
   cd Proyecto_Multimedia/aplicacion
   pip install -r requirements.txt
   python main.py
   ```

---

## Atajos de Teclado Principales

- `Espacio`: Reproducir / Pausar
- `Enter` / `F`: Pantalla Completa
- `Flecha Izq` / `Der`: Salto corto (`+/- 5 segundos`)
- `Ctrl + Flecha Izq` / `Der`: Salto largo (`+/- 30 segundos`)
- `Flecha Arriba` / `Abajo`: Subir / Bajar volumen (`+/- 5%`)
- `M`: Silenciar / Activar sonido
- `C` / `X` / `Z`: Acelerar (`+0.1x`), Frenar (`-0.1x`), Velocidad normal (`1.0x`)
- `F7`: Centro de Control (Filtros de imagen, Ecualizador de 10 bandas, **Espectro FFT** y Bucle A-B)
- `F8`: Mostrar / Ocultar panel lateral (Cola, Códecs y Subtítulos automáticos)
- `Ctrl + K`: Estudio de Compresión y Transcodificación (métricas en tarjetas e informe `.txt`)
- `Ctrl + U`: Descargar vídeo/audio de YouTube o web (con subtítulos) o abrir stream
- `S` / `Alt + S`: Activar / Desactivar subtítulos (también mediante botón en la barra inferior)
- `Ctrl + E`: Capturar fotograma actual a imagen PNG
- `[` / `]` / `\`: Fijar inicio A, fin B y borrar bucle de repetición
- `Ctrl + O`: Abrir archivos multimedia
- `F1`: Abrir guía visual de atajos
