# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec for Lumen. Build with:  python -m PyInstaller Lumen.spec
import os
import sys

sys.path.insert(0, os.path.abspath(SPECPATH))
from src import __version__

a = Analysis(
    ["Lumen.pyw"],
    pathex=[SPECPATH],
    binaries=[],
    # ui.py looks for lumen.ico next to its own module, so keep it under "src".
    datas=[("src/lumen.ico", "src")],
    hiddenimports=[],
    hookspath=[],
    runtime_hooks=[],
    # PIL is only used by the dev-only screenshot mode (LUMEN_SHOT); leave it out.
    excludes=["PIL", "numpy", "unittest", "pydoc", "doctest", "email", "http", "xml", "test"],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="Lumen",
    icon="src/lumen.ico",
    version="version_info.txt",
    console=False,
    debug=False,
    strip=False,
    upx=False,
    bootloader_ignore_signals=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
