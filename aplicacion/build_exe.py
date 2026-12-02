"""
Script automatizado para empaquetar la aplicación en un ejecutable autónomo (.exe) para Windows con PyInstaller.
Cumple con la directriz: 'La aplicación deberá estar convenientemente empaquetada y ser completamente funcional.'
"""
import os
import sys
import subprocess
import shutil

def build():
    print("=== Iniciando proceso de empaquetado con PyInstaller ===")
    base_dir = os.path.dirname(os.path.abspath(__file__))
    main_py = os.path.join(base_dir, "main.py")
    assets_dir = os.path.join(base_dir, "assets")

    add_data_arg = f"{assets_dir};assets"

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",
        "--onedir",
        "--windowed",
        "--name=SquirrelMedia",
        f"--icon={os.path.join(assets_dir, 'squirrelmedia_logo.ico')}",
        f"--add-data={add_data_arg}",
        main_py
    ]

    print(f"Ejecutando comando: {' '.join(cmd)}")
    ret = subprocess.run(cmd, cwd=base_dir)
    if ret.returncode == 0:
        print("\n[ÉXITO] Ejecutable generado correctamente en:")
        print(os.path.join(base_dir, "dist", "SquirrelMedia"))
    else:
        print("\n[ERROR] El empaquetado falló con código:", ret.returncode)

if __name__ == "__main__":
    build()
