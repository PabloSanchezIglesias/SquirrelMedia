<p align="center">
  <img src="aplicacion/assets/squirrelmedia_logo.png" alt="SquirrelMedia Logo" width="140">
</p>

<h1 align="center">SquirrelMedia</h1>

<p align="center">
  <b>Reproductor de vídeo y audio de escritorio en Python y PyQt6</b><br>
  Subtítulos automáticos · Ecualizador real de 10 bandas · Espectro FFT en vivo · Filtros de vídeo en tiempo real · Estudio de compresión · Descarga de YouTube/Web
</p>

---

## Características principales

- **Reproducción multi-formato:** MP4, MKV, AVI, MOV, WebM, MP3, WAV, AAC y FLAC con control de velocidad (`0.25x`–`4.0x`), salto fotograma a fotograma (`.`, `,`, `D`) y relaciones de aspecto (`Auto`, `16:9`, `4:3`, `21:9`, `Expandir`).
- **Subtítulos manuales y automáticos:**
  - Carga de archivos `.srt` y `.vtt` con ajuste fino de sincronización (`+/-100 ms`, `+/-500 ms`) y tamaño de letra.
  - Botón rápido en la barra inferior y atajo **`S`** / **`Alt + S`** para activar o desactivar subtítulos al instante.
  - **Generación automática de subtítulos** en local (`faster-whisper` + FFmpeg) eligiendo idioma y calidad (`small`, `base`, `tiny`, `medium`), con progreso por bloques y botón de cancelar.
- **Centro de Control (`F7`):**
  - **Filtros de vídeo reales en tiempo real:** Brillo, Contraste, Saturación y Tono (incluso con el vídeo pausado).
  - **Ecualizador gráfico real de 10 bandas** (`32 Hz` a `16 kHz`, `-12 dB` a `+12 dB`) con presets (*Rock*, *Pop*, *Clásica*, *Bass Boost*, *Voz / Diálogos*, *Jazz*, *Electrónica*).
  - **Analizador de Espectro FFT en tiempo real** (32 bandas sincronizadas con el audio y el ecualizador).
  - **Bucle de repetición A-B** (`[`, `]`, `\`).
- **Estudio de Compresión (`Ctrl + K`):** convierte vídeos y audios a H.264, H.265 (HEVC), VP9, MP3 o AAC, mostrando tarjetas visuales de tamaño original, comprimido, **porcentaje de ahorro (%)**, tasa de compresión (`X:1`) y botón **Ver Informe Texto** exportable a `.txt`.
- **Descarga de YouTube y Web (`Ctrl + U`):** descarga vídeos MP4 (priorizando H.264/AAC compatible con Windows) o audios MP3. Si la descarga de subtítulos web falla (por ejemplo HTTP 429), muestra un aviso integrado, limpia los archivos inútiles, reproduce el vídeo igualmente y ofrece **generar subtítulos automáticamente en local** si faltan.
- **Verificación e instalación automática al iniciar:** al arrancar, SquirrelMedia comprueba que todas las librerías requeridas estén instaladas (ofreciendo un botón para instalarlas automáticamente con `pip` si falta alguna) y busca actualizaciones en GitHub en segundo plano.
- **Control Remoto Web (Móvil):** servidor local en el puerto `8080` accesible desde el menú **Herramientas → Control Remoto Web (Móvil)** para controlar la reproducción desde el navegador del móvil.

---

## Requisitos previos

- **Sistema operativo:** Windows 10 / 11 (64 bits). También compatible con Linux y macOS.
- **Python:** versión **3.10 o superior** (con `pip` instalado). Puedes descargarlo en https://www.python.org/downloads/ *(marca la casilla **"Add Python to PATH"** durante la instalación)*.
- **Git** *(opcional, solo si vas a clonar el repositorio por consola)*.

---

## Cómo descargar el proyecto

### Opción A — Usando Git (recomendado)
Abre una terminal (**PowerShell** o **Símbolo del sistema**) en la carpeta donde quieras guardar el proyecto y ejecuta:

```powershell
git clone https://github.com/PabloSanchezIglesias/SquirrelMedia.git
cd SquirrelMedia
```

### Opción B — Descargar como archivo ZIP (sin Git)
1. Entra en https://github.com/PabloSanchezIglesias/SquirrelMedia.
2. Pulsa el botón verde **`<> Code`** y selecciona **`Download ZIP`**.
3. Descomprime el archivo `.zip` en tu ordenador y abre la carpeta resultante.

---

## Cómo instalar dependencias y ejecutar SquirrelMedia

### 1. Instalar las librerías necesarias (solo la primera vez)
Abre una terminal dentro de la carpeta del proyecto (`SquirrelMedia`) y ejecuta:

```powershell
pip install -r aplicacion/requirements.txt
```

> **Nota:** No hace falta instalar FFmpeg ni códecs por separado; `imageio-ffmpeg` incluye el binario necesario automáticamente.

### 2. Ejecutar la aplicación

Puedes abrir **SquirrelMedia** de cualquiera de estas dos formas:

- **Forma rápida (Windows):** haz doble clic en el archivo **`ejecutar_app.bat`** situado en la carpeta principal.
- **Desde terminal:**
  ```powershell
  cd aplicacion
  python main.py
  ```

### 3. (Opcional) Generar ejecutable independiente `.exe` para Windows
Si quieres empaquetar la aplicación en un ejecutable autónomo (`aplicacion/dist/SquirrelMedia/SquirrelMedia.exe`):

```powershell
cd aplicacion
python build_exe.py
```

Después podrás lanzarlo directamente con **`ejecutar_app_exe.bat`**.

---

## Atajos de teclado principales

| Atajo | Acción |
| :--- | :--- |
| **`Espacio`** | Reproducir / Pausar |
| **`←` / `→`** | Retroceder / Avanzar 5 segundos (`Ctrl` para 30 s) |
| **`.` / `,` / `D`** | Avanzar / Retroceder 1 fotograma |
| **`↑` / `↓`** / **`M`** | Subir / Bajar volumen (`+/-5%`) / Silenciar |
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
│   ├── main.py                      # Punto de entrada de SquirrelMedia
│   ├── requirements.txt             # Dependencias Python
│   ├── build_exe.py                 # Generador del ejecutable .exe (PyInstaller)
│   ├── assets/                      # Logo, flecha de desplegables y medios de prueba
│   └── player/                      # Módulos del reproductor (vídeo, EQ, FFT, subtítulos, compresión, red)
├── memoria_fuente/                  # Fuente en Markdown de la memoria del proyecto
├── Memoria_Proyecto_Multimedia.pdf  # Memoria oficial del proyecto (12 páginas)
├── generar_memoria.py               # Script generador del PDF de la memoria
├── CHULETILLA_ATAJOS.md             # Guía completa de atajos de teclado
├── ejecutar_app.bat                 # Lanzador rápido (Python)
└── ejecutar_app_exe.bat             # Lanzador rápido (.exe compilado)
```
