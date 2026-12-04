<p align="center">
  <img src="aplicacion/assets/squirrelmedia_logo.png" alt="SquirrelMedia Logo" width="140">
</p>

<h1 align="center">SquirrelMedia</h1>

<p align="center">
  <b>Reproductor de vídeo y audio de escritorio en Python y PyQt6</b><br>
  Subtítulos automáticos · Ecualizador real de 10 bandas · Espectro FFT a 60 FPS · Filtros de vídeo en vivo · Estudio de compresión · Descarga de YouTube/Web
</p>

---

## Características principales

- **Reproducción multi-formato:** MP4, MKV, AVI, MOV, WebM, MP3, WAV, AAC y FLAC con arrastre continuo en la barra de progreso (*scrubbing*), control de velocidad (`0.25x`–`4.0x`), volumen de 5 en 5 con la rueda del ratón, salto fotograma a fotograma (`.`, `,`, `D`) y relaciones de aspecto (`Auto`, `16:9`, `4:3`, `21:9`, `Expandir`).
- **Subtítulos manuales y automáticos:**
  - Carga de archivos `.srt` y `.vtt` con limpieza automática al cambiar de vídeo, ajuste fino de sincronización (`+/-100 ms`, `+/-500 ms`) y tamaño de letra.
  - Botón rápido en la barra inferior y atajo **`S`** / **`Alt + S`** para activar o desactivar subtítulos al instante.
  - **Generación automática de subtítulos** en local (`faster-whisper` + FFmpeg) eligiendo idioma y calidad (`small`, `base`, `tiny`, `medium`), con progreso por bloques y botón de cancelar.
- **Centro de Control (`F7`):**
  - **Filtros de vídeo reales en tiempo real:** Brillo, Contraste, Saturación y Tono (incluso con el vídeo pausado).
  - **Ecualizador gráfico real de 10 bandas** (`32 Hz` a `16 kHz`, `-12 dB` a `+12 dB`) con presets (*Rock*, *Pop*, *Clásica*, *Bass Boost*, *Voz / Diálogos*, *Jazz*, *Electrónica*).
  - **Analizador de Espectro FFT a 60 FPS** (32 bandas con escala en dB, frecuencias y zonas *GRAVES / MEDIOS / AGUDOS* sincronizado con el ecualizador).
  - **Bucle de repetición A-B** (`[`, `]`, `\`).
- **Estudio de Compresión (`Ctrl + K`):** convierte vídeos y audios a H.264, H.265 (HEVC), VP9, MP3 o AAC, mostrando tarjetas visuales de tamaño original, comprimido, **porcentaje de ahorro (%)**, tasa de compresión (`X:1`) y botón **Ver Informe Texto** exportable a `.txt`.
- **Descarga de YouTube y Web (`Ctrl + U`):** descarga vídeos MP4 (priorizando H.264/AAC compatible con Windows) o audios MP3 sin cerrar la ventana al terminar. Si la descarga de subtítulos web falla (ej. HTTP 429), muestra un aviso integrado, limpia los archivos inútiles, reproduce el vídeo igualmente y ofrece **generar subtítulos automáticamente en local** como respaldo.
- **Verificación e instalación automática al iniciar:** al ejecutar desde código fuente comprueba las librerías requeridas y ofrece instalarlas automáticamente en un clic.
- **Control Remoto Web (Móvil):** servidor local en el puerto `8080` accesible desde **Herramientas → Control Remoto Web (Móvil)** para manejar el reproductor desde el navegador del móvil.

---

## Requisitos previos

- **Sistema operativo:** Windows 10 / 11 (64 bits). También compatible con Linux y macOS.
- **Python:** versión **3.10 o superior** (solo si ejecutas desde código fuente; marca **"Add Python to PATH"** al instalarlo).

---

## Cómo descargar e instalar el proyecto

> Para una guía detallada paso a paso (código fuente, ejecutable `.exe` y manual completo de usuario) consulta también **[GUIA_INSTALACION_Y_USUARIO.txt](GUIA_INSTALACION_Y_USUARIO.txt)**.

### Opción A — Ejecutar desde código fuente (Python)
1. Clona el repositorio o descarga el ZIP desde GitHub y descomprímelo.
2. Abre una terminal dentro de la carpeta del proyecto e instala las dependencias:
   ```powershell
   pip install -r aplicacion/requirements.txt
   ```
3. Ejecuta **SquirrelMedia**:
   - Haz doble clic en **`ejecutar_app.bat`**, o
   - Desde terminal:
     ```powershell
     cd aplicacion
     python main.py
     ```

### Opción B — Generar y usar el ejecutable independiente (`.exe` para Windows)
1. Para compilar la carpeta distribuible autocontenida (`aplicacion/dist/SquirrelMedia/`):
   ```powershell
   cd aplicacion
   python build_exe.py
   ```
2. Ejecuta **`aplicacion/dist/SquirrelMedia/SquirrelMedia.exe`** o haz doble clic en **`ejecutar_app_exe.bat`**.
3. Para distribuir la aplicación a otros equipos Windows sin necesidad de Python ni códecs externos, comparte la carpeta completa **`aplicacion/dist/SquirrelMedia/`**.

---

## Atajos de teclado principales

| Atajo | Acción |
| :--- | :--- |
| **`Espacio`** | Reproducir / Pausar |
| **`←` / `→`** | Retroceder / Avanzar 5 segundos (`Ctrl` para 30 s) |
| **`.` / `,` / `D`** | Avanzar / Retroceder 1 fotograma |
| **`↑` / `↓` / Rueda** | Subir / Bajar volumen de 5 en 5 (`M` para silenciar) |
| **`S`** / **`Alt + S`** | Activar / Desactivar subtítulos |
| **`Enter`** / **`F`** | Pantalla completa (`Esc` para salir) |
| **`1` – `5`** | Relación de aspecto (`Auto`, `16:9`, `4:3`, `21:9`, `Expandir`) |
| **`C`** / **`X`** / **`Z`** | Velocidad `+0.1x` / `-0.1x` / Normal (`1.0x`) |
| **`F7`** | Centro de Control (Filtros, Ecualizador 10 bandas, Espectro FFT y Bucle A-B) |
| **`F8`** | Mostrar / Ocultar Panel Lateral (Cola, Códecs y Subtítulos automáticos) |
| **`Ctrl + K`** | Estudio de Compresión y Transcodificación |
| **`Ctrl + U`** | Descargar / Abrir URL de YouTube o Web |
| **`Ctrl + O`** | Abrir archivo(s) multimedia |
| **`Ctrl + E`** | Capturar fotograma actual a PNG |
| **`F1`** | Abrir guía visual de atajos de teclado |

---

## Estructura del repositorio

```text
SquirrelMedia/
├── aplicacion/
│   ├── main.py                       # Punto de entrada de SquirrelMedia
│   ├── requirements.txt              # Dependencias Python
│   ├── build_exe.py                  # Generador de distribución .exe (PyInstaller)
│   ├── SquirrelMedia.spec            # Especificación de empaquetado PyInstaller
│   ├── assets/                       # Logo, iconos de UI y medios de demostración
│   └── player/                       # Módulos del reproductor (vídeo, EQ, FFT, subtítulos, compresión, red)
├── README.md                         # Documentación principal para GitHub
├── GUIA_INSTALACION_Y_USUARIO.txt    # Guía completa de instalación (código + .exe) y manual de usuario
├── CHULETILLA_ATAJOS.md              # Referencia completa de atajos de teclado
├── ejecutar_app.bat                  # Lanzador rápido (Python)
└── ejecutar_app_exe.bat              # Lanzador rápido (.exe compilado)
```
