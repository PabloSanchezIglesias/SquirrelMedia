"""
Script automatizado para empaquetar SquirrelMedia en una distribución Windows (.exe)
totalmente autocontenida mediante PyInstaller.
Incluye FFmpeg, PyQt6, NumPy, SciPy, yt-dlp, faster-whisper, recursos gráficos y guías.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile


def _safe_rmtree(path: str, retries: int = 8, delay: float = 0.8):
    """Elimina una carpeta tolerando bloqueos breves de antivirus o sincronización en la nube."""
    if not os.path.exists(path):
        return

    def _handle_err(func, p, _exc):
        try:
            os.chmod(p, 0o777)
            func(p)
        except OSError:
            pass

    for attempt in range(retries):
        try:
            shutil.rmtree(path, onexc=_handle_err)
            if not os.path.exists(path):
                return
        except OSError:
            pass
        if attempt < retries - 1:
            time.sleep(delay)
    if os.path.exists(path):
        shutil.rmtree(path, ignore_errors=True)


def _create_zip_from_folder(source_folder: str, zip_path: str):
    """Empaqueta la carpeta completa preservando el directorio raíz SquirrelMedia/."""
    parent_dir = os.path.dirname(source_folder)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for root, _dirs, files in os.walk(source_folder):
            for filename in files:
                abs_path = os.path.join(root, filename)
                rel_path = os.path.relpath(abs_path, parent_dir)
                zf.write(abs_path, rel_path)


def build():
    print("=== Iniciando empaquetado distribuible de SquirrelMedia ===")
    base_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(base_dir)
    spec_file = os.path.join(base_dir, "SquirrelMedia.spec")
    old_build_dir = os.path.join(base_dir, "build")
    final_dist_dir = os.path.join(base_dir, "dist")
    final_app_dir = os.path.join(final_dist_dir, "SquirrelMedia")
    final_zip_path = os.path.join(final_dist_dir, "SquirrelMedia_Windows.zip")

    # Limpiar restos antiguos locales si existen
    _safe_rmtree(old_build_dir)
    _safe_rmtree(final_app_dir)
    if os.path.exists(final_zip_path):
        try:
            os.remove(final_zip_path)
        except OSError:
            pass

    # Compilar en un directorio temporal local evita bloqueos (WinError 5) de OneDrive/antivirus
    temp_root = tempfile.mkdtemp(prefix="squirrelmedia_build_")
    temp_work = os.path.join(temp_root, "build")
    temp_dist = os.path.join(temp_root, "dist")

    try:
        cmd = [
            sys.executable, "-m", "PyInstaller",
            "--noconfirm",
            "--clean",
            "--workpath", temp_work,
            "--distpath", temp_dist,
            spec_file,
        ]

        print(f"Ejecutando: {' '.join(cmd)}")
        ret = subprocess.run(cmd, cwd=base_dir)
        if ret.returncode != 0:
            print(f"\n[ERROR] El empaquetado falló con código: {ret.returncode}")
            sys.exit(ret.returncode)

        built_app_dir = os.path.join(temp_dist, "SquirrelMedia")
        built_exe = os.path.join(built_app_dir, "SquirrelMedia.exe")
        if not os.path.isfile(built_exe):
            print("\n[ERROR] No se generó SquirrelMedia.exe en la salida de PyInstaller.")
            sys.exit(1)

        # Copiar la guía de instalación y usuario junto al .exe
        guide_src = os.path.join(project_root, "GUIA_INSTALACION_Y_USUARIO.txt")
        if os.path.exists(guide_src):
            shutil.copy2(guide_src, os.path.join(built_app_dir, "GUIA_INSTALACION_Y_USUARIO.txt"))

        # Generar archivo ZIP portable listo para compartir/distribuir
        temp_zip = os.path.join(temp_root, "SquirrelMedia_Windows.zip")
        print("\nCreando paquete ZIP distribuible...")
        _create_zip_from_folder(built_app_dir, temp_zip)

        # Copiar distribución final y ZIP a aplicacion/dist/
        os.makedirs(final_dist_dir, exist_ok=True)
        print("Copiando distribución final a aplicacion/dist/SquirrelMedia ...")
        shutil.copytree(built_app_dir, final_app_dir, dirs_exist_ok=True)
        shutil.copy2(temp_zip, final_zip_path)

        zip_mb = os.path.getsize(final_zip_path) / (1024 * 1024)
        print("\n[ÉXITO] Distribución de SquirrelMedia generada correctamente:")
        print(f"  Carpeta portable : {final_app_dir}")
        print(f"  Ejecutable (.exe): {os.path.join(final_app_dir, 'SquirrelMedia.exe')}")
        print(f"  Paquete ZIP      : {final_zip_path} ({zip_mb:.1f} MB)")
    finally:
        _safe_rmtree(temp_root)


if __name__ == "__main__":
    build()
