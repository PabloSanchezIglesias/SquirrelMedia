# -*- mode: python ; coding: utf-8 -*-
import os
from PyInstaller.utils.hooks import collect_all

spec_dir = os.path.abspath(SPECPATH)
root_dir = os.path.dirname(spec_dir)

datas = [
    (os.path.join(spec_dir, 'assets'), 'assets'),
]
chuletilla = os.path.join(root_dir, 'CHULETILLA_ATAJOS.md')
if os.path.exists(chuletilla):
    datas.append((chuletilla, '.'))

binaries = []
hiddenimports = [
    'scipy.signal',
    'scipy.special._ufuncs_cxx',
    'yt_dlp',
]

# Recolectar FFmpeg portable (imageio_ffmpeg) y motor local de subtítulos automáticos
for pkg in ('imageio_ffmpeg', 'faster_whisper', 'ctranslate2', 'onnxruntime', 'tokenizers'):
    try:
        pkg_datas, pkg_bins, pkg_hidden = collect_all(pkg)
        datas += pkg_datas
        binaries += pkg_bins
        hiddenimports += pkg_hidden
    except Exception:
        pass

icon_path = os.path.join(spec_dir, 'assets', 'squirrelmedia_logo.ico')

a = Analysis(
    [os.path.join(spec_dir, 'main.py')],
    pathex=[spec_dir],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'PIL',
        'matplotlib',
        'pandas',
        'seaborn',
        'tkinter',
        'playwright',
        'reportlab',
        'IPython',
        'jupyter',
        'pytest',
    ],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='SquirrelMedia',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=icon_path if os.path.exists(icon_path) else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='SquirrelMedia',
)
