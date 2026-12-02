"""
Servidor de control remoto web embebido.
Permite controlar el reproductor desde un navegador web o smartphone en la red local.
Implementa el aspecto de 'Comunicación' e 'Interacción con otros sistemas Hw/Sw'.
"""
import http.server
import json
import socket
import threading
import urllib.parse
from typing import Dict, Any, Callable
from PyQt6.QtCore import QObject, pyqtSignal

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no">
    <title>SquirrelMedia Remote</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
        body { background-color: #0a0a0a; color: #f5f5f5; display: flex; flex-direction: column; align-items: center; min-height: 100vh; padding: 20px; }
        .card { background: #111111; border-radius: 16px; border: 1px solid #7c4a26; width: 100%; max-width: 400px; padding: 24px; box-shadow: 0 10px 25px rgba(0,0,0,0.6); text-align: center; }
        .logo { font-size: 13px; text-transform: uppercase; letter-spacing: 2px; color: #fb923c; font-weight: bold; margin-bottom: 12px; }
        .title { font-size: 18px; font-weight: 700; color: #ffffff; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; margin-bottom: 8px; }
        .status { font-size: 13px; color: #d6b89c; margin-bottom: 16px; }
        .time-box { display: flex; justify-content: space-between; font-size: 13px; color: #4ade80; font-family: monospace; margin-bottom: 6px; }
        .progress-bar-bg { width: 100%; height: 6px; background: #1a1a1a; border: 1px solid #5c3a21; border-radius: 3px; overflow: hidden; margin-bottom: 24px; }
        .progress-bar-fill { height: 100%; width: 0%; background: linear-gradient(90deg, #16a34a, #4ade80); border-radius: 3px; transition: width 0.3s; }
        .controls-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-bottom: 24px; }
        .btn { background: #161616; border: 1px solid #7c4a26; color: #f5f5f5; font-size: 18px; border-radius: 12px; padding: 16px; cursor: pointer; transition: all 0.15s; outline: none; }
        .btn:active { background: #1f1610; transform: scale(0.96); border-color: #f97316; }
        .btn-main { background: #16a34a; color: #ffffff; border-color: #4ade80; font-size: 24px; font-weight: bold; }
        .btn-main:active { background: #15803d; }
        .volume-box { display: flex; align-items: center; gap: 12px; margin-bottom: 20px; background: #141414; border: 1px solid #5c3a21; padding: 10px 16px; border-radius: 10px; }
        .volume-box span { font-size: 14px; color: #4ade80; }
        .volume-slider { flex: 1; accent-color: #22c55e; cursor: pointer; }
        .actions { display: flex; gap: 10px; justify-content: center; }
        .btn-secondary { background: #161616; border: 1px solid #7c4a26; color: #f5f5f5; font-size: 13px; padding: 10px 16px; border-radius: 8px; cursor: pointer; flex: 1; }
        .badge { display: inline-block; padding: 2px 8px; border-radius: 4px; font-size: 11px; background: #16a34a; color: #ffffff; margin-top: 10px; }
    </style>
</head>
<body>
    <div class="card">
        <div class="logo">SquirrelMedia Remote</div>
        <div class="title" id="track-title">Sin reproducción activa</div>
        <div class="status" id="track-status">Detenido</div>
        
        <div class="time-box">
            <span id="time-cur">00:00</span>
            <span id="time-dur">00:00</span>
        </div>
        <div class="progress-bar-bg">
            <div class="progress-bar-fill" id="progress-fill"></div>
        </div>

        <div class="controls-grid">
            <button class="btn" onclick="sendCommand('prev')" title="Anterior">⏮</button>
            <button class="btn btn-main" id="btn-playpause" onclick="sendCommand('playpause')" title="Play / Pausa">▶</button>
            <button class="btn" onclick="sendCommand('next')" title="Siguiente">⏭</button>

            <button class="btn" onclick="sendCommand('seek_back')" title="Retroceder 10s">⏪ 10s</button>
            <button class="btn" onclick="sendCommand('stop')" title="Detener">⏹</button>
            <button class="btn" onclick="sendCommand('seek_fwd')" title="Avanzar 10s">⏩ 10s</button>
        </div>

        <div class="volume-box">
            <button class="btn" style="padding: 6px 12px; font-size: 14px;" onclick="sendCommand('mute')">🔇</button>
            <input type="range" min="0" max="100" value="80" class="volume-slider" id="vol-slider" onchange="sendVolume(this.value)">
            <span id="vol-val">80%</span>
        </div>

        <div class="actions">
            <button class="btn-secondary" onclick="sendCommand('fullscreen')">⛶ Pantalla Completa</button>
            <button class="btn-secondary" onclick="sendCommand('snapshot')">📷 Captura</button>
        </div>

        <div class="badge">Conexión activa vía WebSockets/HTTP</div>
    </div>

    <script>
        function sendCommand(cmd) {
            fetch('/api/command?action=' + cmd, { method: 'POST' }).then(() => pollStatus());
        }
        function sendVolume(val) {
            document.getElementById('vol-val').innerText = val + '%';
            fetch('/api/volume?val=' + val, { method: 'POST' });
        }
        function formatTime(ms) {
            if (!ms || ms < 0) return "00:00";
            let s = Math.floor(ms / 1000);
            let m = Math.floor(s / 60);
            s = s % 60;
            let h = Math.floor(m / 60);
            m = m % 60;
            if (h > 0) return `${h}:${m<10?'0':''}${m}:${s<10?'0':''}${s}`;
            return `${m<10?'0':''}${m}:${s<10?'0':''}${s}`;
        }
        function pollStatus() {
            fetch('/api/status')
                .then(r => r.json())
                .then(data => {
                    document.getElementById('track-title').innerText = data.title || 'Sin reproducción';
                    document.getElementById('track-status').innerText = data.state;
                    document.getElementById('btn-playpause').innerText = data.is_playing ? '⏸' : '▶';
                    document.getElementById('time-cur').innerText = formatTime(data.position_ms);
                    document.getElementById('time-dur').innerText = formatTime(data.duration_ms);
                    let pct = data.duration_ms > 0 ? (data.position_ms / data.duration_ms * 100) : 0;
                    document.getElementById('progress-fill').style.width = pct + '%';
                    document.getElementById('vol-slider').value = data.volume;
                    document.getElementById('vol-val').innerText = data.volume + '%';
                })
                .catch(() => {});
        }
        setInterval(pollStatus, 1000);
        pollStatus();
    </script>
</body>
</html>
"""

class RemoteControlSignals(QObject):
    command_received = pyqtSignal(str)
    volume_received = pyqtSignal(int)


class WebRemoteHandler(http.server.BaseHTTPRequestHandler):
    status_provider: Callable[[], Dict[str, Any]] = None
    signals: RemoteControlSignals = None

    def log_message(self, format, *args):
        # Suprimir logs en consola para mantenerla limpia
        pass

    def do_GET(self):
        url_parts = urllib.parse.urlparse(self.path)
        if url_parts.path == "/" or url_parts.path == "/index.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_TEMPLATE.encode("utf-8"))
        elif url_parts.path == "/api/status":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            status_data = {"title": "", "state": "Inactivo", "is_playing": False, "position_ms": 0, "duration_ms": 0, "volume": 80}
            if WebRemoteHandler.status_provider:
                try:
                    status_data = WebRemoteHandler.status_provider()
                except Exception:
                    pass
            self.wfile.write(json.dumps(status_data).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        url_parts = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(url_parts.query)

        if url_parts.path == "/api/command":
            action = params.get("action", [""])[0]
            if WebRemoteHandler.signals and action:
                WebRemoteHandler.signals.command_received.emit(action)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"status":"ok"}')
        elif url_parts.path == "/api/volume":
            val_str = params.get("val", ["80"])[0]
            try:
                val = int(val_str)
                if WebRemoteHandler.signals:
                    WebRemoteHandler.signals.volume_received.emit(val)
            except ValueError:
                pass
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"status":"ok"}')
        else:
            self.send_response(404)
            self.end_headers()


class WebRemoteServer:
    def __init__(self, port: int = 8080):
        self.port = port
        self.server: Optional[http.server.ThreadingHTTPServer] = None
        self.thread: Optional[threading.Thread] = None
        self.signals = RemoteControlSignals()
        WebRemoteHandler.signals = self.signals

    def set_status_provider(self, provider: Callable[[], Dict[str, Any]]):
        WebRemoteHandler.status_provider = provider

    def get_local_ip(self) -> str:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except Exception:
            return "127.0.0.1"

    def start(self) -> bool:
        try:
            WebRemoteHandler.signals = self.signals
            self.server = http.server.ThreadingHTTPServer(("0.0.0.0", self.port), WebRemoteHandler)
            self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
            self.thread.start()
            print(f"[WebRemote] Servidor iniciado en http://{self.get_local_ip()}:{self.port}")
            return True
        except Exception as e:
            print(f"[WebRemote] Error al iniciar servidor en puerto {self.port}: {e}")
            return False

    def stop(self):
        if self.server:
            try:
                self.server.shutdown()
                self.server.server_close()
            except Exception:
                pass
