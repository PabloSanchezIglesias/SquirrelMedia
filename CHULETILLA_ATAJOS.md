# ⌨️ Chuletilla de Atajos de Teclado — SquirrelMedia

Guía rápida de referencia de control de reproducción, avance fotograma a fotograma (*frame stepping*), relaciones de aspecto y herramientas audiovisuales avanzadas.

---

## 🎬 1. Reproducción y Fotograma a Fotograma (*Frame by Frame*)

| Atajo | Acción | Descripción |
| :--- | :--- | :--- |
| **`Espacio`** | **Reproducir / Pausar** | Alterna entre reproducción activa y pausa. |
| **`.` (Punto)** | **Avanzar 1 Fotograma** | Pausa la reproducción y avanza exactamente 1 cuadro (+33 ms aprox.). |
| **`,` (Coma)** | **Retroceder 1 Fotograma** | Pausa la reproducción y retrocede exactamente 1 cuadro (-33 ms aprox.). |
| **`D`** | **Avanzar 1 Fotograma** | Atajo alternativo rápido para avanzar cuadro a cuadro. |
| **`Shift + →`** | **Fotograma +1** | Avance cuadro a cuadro con teclado de dirección. |
| **`Shift + ←`** | **Fotograma -1** | Retroceso cuadro a cuadro con teclado de dirección. |
| **`Retroceso`** | **Detener** | Detiene la reproducción y vuelve al estado inicial. |
| **`Inicio (Home)`** | **Inicio del Vídeo** | Salta directamente al milisegundo 0 (`00:00:00`). |
| **`RePág (Page Up)`** | **Pista Anterior** | Salta al archivo anterior en la cola de reproducción. |
| **`AvPág (Page Down)`** | **Pista Siguiente** | Salta al siguiente archivo en la cola de reproducción. |

---

## ⏩ 2. Navegación Temporal y Saltos de Búsqueda

| Atajo | Acción | Descripción |
| :--- | :--- | :--- |
| **`→` (Flecha Derecha)** | **Salto +5s** | Salto corto hacia adelante de 5 segundos. |
| **`←` (Flecha Izquierda)** | **Salto -5s** | Salto corto hacia atrás de 5 segundos. |
| **`Ctrl + →`** | **Salto +30s** | Salto medio hacia adelante de 30 segundos. |
| **`Ctrl + ←`** | **Salto -30s** | Salto medio hacia atrás de 30 segundos. |
| **`Rueda del Ratón`** | **Volumen +/-** | Ajusta el volumen en tramos del 5%. |
| **`Clic Izquierdo` en Vídeo** | **Play / Pause** | Control directo sobre la superficie del visor. |
| **`Doble Clic` en Vídeo** | **Pantalla Completa** | Alterna entre ventana y pantalla completa. |
| **`Clic Central` (Rueda)** | **Silenciar (Mute)** | Alterna silencio de audio al instante. |

---

## 📺 3. Relación de Aspecto (*Aspect Ratio*) y Visualización

| Atajo | Modo de Aspecto | Comportamiento |
| :---: | :--- | :--- |
| **`1`** | **Automático** | Mantiene la relación de aspecto nativa del contenedor de vídeo. |
| **`2`** | **16:9 Panorámico** | Fuerza proporción panorámica 16:9 (estándar HD / Full HD). |
| **`3`** | **4:3 Clásico** | **Fuerza relación 4:3 con bandas laterales (*pillarbox*)**, ideal para material de archivo o transmisiones SD. |
| **`4`** | **21:9 Ultra-Panorámico**| Fuerza encuadre cinematográfico 21:9 (*Cinemascope*). |
| **`5`** | **Expandir / Rellenar** | Estira el vídeo para llenar el 100% del visor sin bandas negras. |
| **`Enter` / `F`** | **Pantalla Completa** | Oculta la barra de menús y expande el visor al monitor completo. |
| **`Escape (Esc)`** | **Salir de Fullscreen** | Restaura el tamaño de ventana previo. |

---

## 🔊 4. Audio, Volumen y Filtros de Imagen

| Atajo | Función | Descripción |
| :--- | :--- | :--- |
| **`↑` (Flecha Arriba)** | **Subir Volumen** | Incrementa el volumen un +5%. |
| **`↓` (Flecha Abajo)** | **Bajar Volumen** | Reduce el volumen un -5%. |
| **`M`** | **Silenciar / Activar** | Alterna el estado de silencio (*Mute*). |
| **`C`** | **Acelerar (+0.1x)** | Aumenta la velocidad de reproducción en pasos de 0.1x (hasta 4.0x). |
| **`X`** | **Frenar (-0.1x)** | Reduce la velocidad de reproducción en pasos de 0.1x (hasta 0.25x). |
| **`Z`** | **Velocidad Normal** | Restablece la velocidad exactamente a 1.0x. |
| **`F7`** | **Centro de Control** | Abre la ventana con **Filtros de Vídeo**, **Ecualizador de 10 bandas**, **Analizador de Espectro FFT** y **Bucle A-B**. |

---

## 🔁 5. Bucle de Repetición A-B (Estudio y Análisis)

| Atajo | Función | Descripción |
| :---: | :--- | :--- |
| **`[`** | **Fijar Punto A** | Marca la posición actual como inicio del bucle de repetición. |
| **`]`** | **Fijar Punto B** | Marca la posición actual como fin del bucle de repetición. |
| **`\`** | **Cancelar Bucle** | Elimina los puntos A y B y reanuda reproducción lineal. |

---

## 🛠️ 6. Herramientas Especiales y Gestión de Archivos

| Atajo | Función | Descripción |
| :--- | :--- | :--- |
| **`Ctrl + E`** | **Capturar Fotograma** | Guarda el fotograma actual en PNG de alta resolución en la carpeta `/capturas`. |
| **`Ctrl + K`** | **Estudio de Compresión**| Abre el módulo de transcodificación y compresión con códecs H.264, H.265, VP9, MP3 y AAC. |
| **`F8`** | **Panel Lateral** | Muestra/oculta las pestañas de **Cola de Reproducción**, **Inspector de Códecs** y **Subtítulos** (incluye generación automática). |
| **`Ctrl + O`** | **Abrir Archivo(s)** | Abre el explorador para cargar uno o múltiples vídeos/audios. |
| **`Ctrl + U`** | **Descargar / Abrir URL** | Abre la ventana para descargar vídeos/audios de YouTube u otras webs (con subtítulos) o ver streams. |
| **`S` / `Alt + S`** | **Activar / Desactivar Subtítulos** | Enciende o apaga los subtítulos al instante (también desde el botón de subtítulos en la barra inferior). |
| **`F1`** | **Chuletilla en Pantalla** | Despliega la ventana visual interactiva de ayuda de atajos. |
| **`Alt + F4`** | **Salir** | Cierra ordenadamente la aplicación. |
